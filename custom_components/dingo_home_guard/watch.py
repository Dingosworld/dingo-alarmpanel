"""Aufpasser: ausgefallene Sensoren, schwache Batterien und die Erinnerung, wenn alle weg sind."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.components.alarm_control_panel import AlarmControlPanelState as S
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.util import dt as dt_util

from .alerting import Alerter
from .const import (
    BATTERY_LOW,
    BATTERY_OK,
    CONF_LOCKS,
    CONF_NOTIFY,
    CONF_NOTIFY_ISSUES,
    CONF_NOTIFY_MODE,
    CONF_NOTIFY_REMINDER,
    CONF_SENSORS,
    KEY_ENTITY,
    KEY_PERSON,
    UNKNOWN_STATES,
)

if TYPE_CHECKING:
    from .alarm_control_panel import DingoHomeGuardPanel

OUTAGE_SECONDS = 300  # so lange muss ein Sensor weg sein, bevor eine Nachricht kommt
BOOT_EXTRA_SECONDS = 600  # nach einem Neustart melden sich Funksensoren erst nach und nach
BATTERY_SECONDS = 60  # mehrere schwache Batterien in einer Nachricht sammeln
REMINDER_SECONDS = 300  # alle seit so langer Zeit weg
RETRY_SECONDS = 60


class Watch:
    """Beobachtet Geräte und Personen und schickt Hinweise. Schaltet selbst nie etwas."""

    def __init__(
        self, hass: HomeAssistant, opts: dict[str, Any], alerter: Alerter, panel: DingoHomeGuardPanel
    ) -> None:
        self.hass = hass
        self._alerter = alerter
        self._panel = panel
        self._issues_on = bool(opts.get(CONF_NOTIFY_ISSUES, True))
        self._mode_push = bool(opts.get(CONF_NOTIFY_MODE, True)) and bool(opts.get(CONF_NOTIFY))
        self._devices = [
            d[KEY_ENTITY] for d in list(opts.get(CONF_SENSORS) or []) + list(opts.get(CONF_LOCKS) or [])
        ]
        self._persons = (
            sorted({i[KEY_PERSON] for i in opts.get(CONF_NOTIFY) or [] if i.get(KEY_PERSON)})
            if opts.get(CONF_NOTIFY_REMINDER, True)
            else []
        )

        self._down_since: dict[str, datetime] = {}  # ausgefallen, noch nicht gemeldet
        self._down_reported: set[str] = set()
        self._batteries: dict[str, str] = {}  # Gerät -> Batterie-Entität
        self._low: dict[str, int | None] = {}  # Gerät -> Prozent (None = nur "schwach" bekannt)
        self._low_reported: set[str] = set()
        self._reminded = False

        self._outage_unsub = None
        self._battery_unsub = None
        self._reminder_unsub = None
        self._unsubs: list[Any] = []

    # ------------------------------------------------------------ Lebenszyklus
    @callback
    def start(self, saved: Any) -> None:
        """Nach dem Wiederherstellen des Modus aufrufen. 'saved' verhindert doppelte Nachrichten."""
        saved = saved if isinstance(saved, dict) else {}
        self._down_reported = {
            e for e in saved.get("outage") or [] if e in self._devices and self._unknown(e)
        }
        self._low_reported = {e for e in saved.get("battery") or [] if e in self._devices}
        self._reminded = bool(saved.get("reminded"))

        later = dt_util.utcnow() + timedelta(seconds=BOOT_EXTRA_SECONDS)
        for entity_id in self._panel.watched_now():
            if self._unknown(entity_id) and entity_id not in self._down_reported:
                self._down_since[entity_id] = later
        self._schedule_outage()

        self._find_batteries()
        if self._batteries:
            self._unsubs.append(
                async_track_state_change_event(
                    self.hass, sorted(set(self._batteries.values())), self._on_battery
                )
            )
            self._read_batteries()
        if self._persons:
            self._unsubs.append(
                async_track_state_change_event(self.hass, self._persons, self._on_person)
            )
        self.check_reminder()

    @callback
    def close(self) -> None:
        for unsub in (*self._unsubs, self._outage_unsub, self._battery_unsub, self._reminder_unsub):
            if unsub:
                unsub()
        self._unsubs = []
        self._outage_unsub = self._battery_unsub = self._reminder_unsub = None

    @property
    def attributes(self) -> dict[str, Any]:
        return {
            "low_batteries": [
                {"entity_id": e, "name": self._panel.name_of(e), "level": level}
                for e, level in self._low.items()
            ],
            "notices": {
                "outage": sorted(self._down_reported),
                "battery": sorted(self._low_reported),
                "reminded": self._reminded,
            },
        }

    def _unknown(self, entity_id: str) -> bool:
        st = self.hass.states.get(entity_id)
        return st is None or st.state.lower() in UNKNOWN_STATES

    # ------------------------------------------------------ ausgefallene Sensoren
    @callback
    def mode_set(self, mode: str, down: list[str]) -> None:
        """Neuer Modus: Was jetzt schon fehlt, steht in der Modus-Nachricht (oder kommt hier)."""
        if self._outage_unsub:
            self._outage_unsub()
            self._outage_unsub = None
        self._down_since = {}
        self._down_reported = set(down)
        if down and self._issues_on and not self._mode_push:
            self._send_outage(mode, down)

    @callback
    def sensor_changed(self, entity_id: str) -> None:
        """Bei jeder Änderung eines Sensors aufrufen."""
        if not self._unknown(entity_id):
            self._down_since.pop(entity_id, None)
            self._down_reported.discard(entity_id)
            return
        if entity_id in self._down_since or entity_id in self._down_reported:
            return
        if entity_id in self._panel.watched_now():
            self._down_since[entity_id] = dt_util.utcnow()
            self._schedule_outage()

    @callback
    def _schedule_outage(self) -> None:
        if self._outage_unsub or not self._down_since or not self._issues_on:
            return
        due = min(self._down_since.values()) + timedelta(seconds=OUTAGE_SECONDS)
        wait = max(1.0, (due - dt_util.utcnow()).total_seconds())
        self._outage_unsub = async_call_later(self.hass, wait, self._check_outage)

    @callback
    def _check_outage(self, _now: datetime) -> None:
        self._outage_unsub = None
        if self._panel.alarm_state in (S.PENDING, S.TRIGGERED):
            # Alarm geht vor, danach noch einmal nachsehen
            self._outage_unsub = async_call_later(self.hass, RETRY_SECONDS, self._check_outage)
            return
        watched = self._panel.watched_now()
        self._down_since = {
            e: t for e, t in self._down_since.items() if e in watched and self._unknown(e)
        }
        # 30 s Spielraum: gleichzeitig ausgefallene Sensoren kommen in eine Nachricht
        limit = dt_util.utcnow() - timedelta(seconds=OUTAGE_SECONDS - 30)
        due = [e for e, t in self._down_since.items() if t <= limit]
        for entity_id in due:
            self._down_since.pop(entity_id)
            self._down_reported.add(entity_id)
        if due:
            self._send_outage(self._panel.base_mode, due)
            self._panel.async_write_ha_state()
        self._schedule_outage()

    def _send_outage(self, mode: str, entity_ids: list[str]) -> None:
        names = [self._panel.name_of(e) for e in sorted(entity_ids)]
        self.hass.async_create_task(self._alerter.async_outage(mode, names))

    # ---------------------------------------------------------------- Batterien
    def _find_batteries(self) -> None:
        """Zu jedem Gerät die passende Batterie-Entität am selben Gerät suchen."""
        registry = er.async_get(self.hass)
        for entity_id in self._devices:
            own = registry.async_get(entity_id)
            if own is None or own.device_id is None:
                continue
            found = [
                e
                for e in er.async_entries_for_device(registry, own.device_id)
                if e.entity_id != entity_id
                and e.domain in ("sensor", "binary_sensor")
                and (e.device_class or e.original_device_class) == "battery"
            ]
            if found:
                # Prozentwert der eigenen Integration bevorzugen
                best = min(
                    found, key=lambda e: (e.platform != own.platform, e.domain != "sensor", e.entity_id)
                )
                self._batteries[entity_id] = best.entity_id

    @callback
    def _read_batteries(self) -> bool:
        """Schwache Batterien neu bestimmen. True, wenn sich etwas geändert hat."""
        before = dict(self._low)
        for entity_id, battery in self._batteries.items():
            st = self.hass.states.get(battery)
            if st is None or st.state.lower() in UNKNOWN_STATES:
                continue  # letzter bekannter Stand gilt weiter
            if battery.startswith("binary_sensor."):
                if st.state == "on":
                    self._low[entity_id] = None
                else:
                    self._low.pop(entity_id, None)
                    self._low_reported.discard(entity_id)
                continue
            try:
                level = float(st.state)
            except ValueError:
                continue
            if level <= BATTERY_LOW:
                self._low[entity_id] = round(level)
            else:
                self._low.pop(entity_id, None)
                if level >= BATTERY_OK:  # erst nach dem Wechsel wieder melden, nicht beim Pendeln
                    self._low_reported.discard(entity_id)
        if self._issues_on and not self._battery_unsub and set(self._low) - self._low_reported:
            self._battery_unsub = async_call_later(self.hass, BATTERY_SECONDS, self._send_batteries)
        return self._low != before

    @callback
    def _on_battery(self, _event: Event[EventStateChangedData]) -> None:
        if self._read_batteries():
            self._panel.async_write_ha_state()

    @callback
    def _send_batteries(self, _now: datetime) -> None:
        self._battery_unsub = None
        new = [e for e in self._low if e not in self._low_reported]
        if not new:
            return
        self._low_reported.update(new)
        items = [
            self._panel.name_of(e) + (f" ({self._low[e]} %)" if self._low[e] is not None else "")
            for e in new
        ]
        self.hass.async_create_task(self._alerter.async_battery(items))
        self._panel.async_write_ha_state()

    # --------------------------------------------------------------- Erinnerung
    def _person_states(self) -> list[str]:
        out = []
        for person in self._persons:
            st = self.hass.states.get(person)
            out.append(st.state.lower() if st else "unavailable")
        return out

    def everyone_away(self) -> bool:
        """Sicher alle weg? Unbekannter Aufenthaltsort zählt nicht als weg."""
        states = self._person_states()
        return bool(states) and all(s != "home" and s not in UNKNOWN_STATES for s in states)

    @callback
    def _on_person(self, _event: Event[EventStateChangedData]) -> None:
        if self.check_reminder():
            self._panel.async_write_ha_state()

    @callback
    def check_reminder(self) -> bool:
        """Erinnerung planen oder zurücknehmen. True, wenn eine Erinnerung zurückgenommen wurde."""
        if not self._persons:
            return False
        if self._panel.alarm_state != S.ARMED_HOME or "home" in self._person_states():
            if self._reminder_unsub:
                self._reminder_unsub()
                self._reminder_unsub = None
            if not self._reminded:
                return False
            self._reminded = False
            self.hass.async_create_task(self._alerter.async_clear_reminder())
            return True
        if self.everyone_away() and not self._reminded and not self._reminder_unsub:
            self._reminder_unsub = async_call_later(self.hass, REMINDER_SECONDS, self._send_reminder)
        return False

    @callback
    def _send_reminder(self, _now: datetime) -> None:
        self._reminder_unsub = None
        if self._panel.alarm_state != S.ARMED_HOME or not self.everyone_away():
            return
        self._reminded = True
        self.hass.async_create_task(self._alerter.async_reminder())
        self._panel.async_write_ha_state()
