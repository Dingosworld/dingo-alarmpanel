"""Das Alarm-Panel: Modi, Verzögerungen, Pause und Nachtende."""

from __future__ import annotations

from datetime import datetime, time, timedelta
import logging
from typing import Any

import voluptuous as vol

from homeassistant.components import persistent_notification
from homeassistant.components.alarm_control_panel import (
    AlarmControlPanelEntity,
    AlarmControlPanelEntityFeature,
    AlarmControlPanelState,
    CodeFormat,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv, entity_platform
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from .alerting import Alerter
from .const import (
    ACTION_ARM_AWAY,
    ACTION_STOP,
    CONF_MAX_MINUTES,
    CONF_REPEAT_SECONDS,
    CONF_CODE,
    CONF_ENTRY_DELAY_AWAY,
    CONF_ENTRY_DELAY_NIGHT,
    CONF_EXIT_DELAY,
    CONF_LIGHTS,
    CONF_LOCKS,
    CONF_NIGHT_END_ENTITY,
    CONF_NIGHT_END_STATE,
    CONF_NIGHT_END_TIME,
    CONF_NIGHT_MANUAL_ONLY,
    CONF_NIGHT_WINDOW_END,
    CONF_NIGHT_WINDOW_START,
    CONF_PAUSE_MINUTES,
    CONF_SENSORS,
    DOMAIN,
    EVENT_PUSH_ACTION,
    KEY_AWAY,
    KEY_ENTITY,
    KEY_MUST_LOCK,
    KEY_NIGHT,
    LOCKED_STATE,
    NAME,
    NOTIFY_ID_REJECTED,
    OPEN_STATES,
    SERVICE_CANCEL,
    SERVICE_LIGHTS_OFF,
    SERVICE_PAUSE,
    SERVICE_RESUME,
    UNKNOWN_STATES,
    VERSION,
    text,
)
from .history import AlarmHistory
from .lights import AlarmLights
from .watch import Watch

_LOGGER = logging.getLogger(__name__)

S = AlarmControlPanelState
ARMED_WATCHING = {S.ARMED_AWAY, S.ARMED_NIGHT}  # Modi, in denen Sensoren überwacht werden
BASE_MODES = {S.DISARMED, S.ARMED_HOME, S.ARMED_AWAY, S.ARMED_NIGHT}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([DingoHomeGuardPanel(hass, entry)])

    platform = entity_platform.async_get_current_platform()
    code_schema = {vol.Optional("code"): cv.string}
    platform.async_register_entity_service(SERVICE_PAUSE, code_schema, "async_pause")
    platform.async_register_entity_service(SERVICE_RESUME, {}, "async_resume")
    platform.async_register_entity_service(SERVICE_CANCEL, code_schema, "async_cancel")
    platform.async_register_entity_service(SERVICE_LIGHTS_OFF, {}, "async_lights_off")


def _parse_time(value: Any) -> time | None:
    if not value:
        return None
    try:
        return time.fromisoformat(str(value))
    except ValueError:
        return None


def _in_window(now: time, start: time | None, end: time | None) -> bool:
    """Liegt 'now' im Zeitfenster? Ohne Fenster immer ja. Fenster über Mitternacht erlaubt."""
    if start is None or end is None:
        return True
    if start <= end:
        return start <= now <= end
    return now >= start or now <= end


class DingoHomeGuardPanel(AlarmControlPanelEntity, RestoreEntity):
    """Eine Alarmanlage mit den Modi Home, Abwesend, Nacht und Aus."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_should_poll = False
    _attr_supported_features = (
        AlarmControlPanelEntityFeature.ARM_HOME
        | AlarmControlPanelEntityFeature.ARM_AWAY
        | AlarmControlPanelEntityFeature.ARM_NIGHT
    )
    _attr_code_arm_required = False
    _unrecorded_attributes = frozenset({"alarm_history", "notices"})  # nicht in die Datenbank

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self._entry = entry
        self._opts: dict[str, Any] = entry.runtime_data
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=NAME,
            manufacturer="Dingosworld",
            model="Alarmanlage",
            sw_version=VERSION,
        )
        code = str(self._opts.get(CONF_CODE) or "")
        self._code = code
        self._attr_code_format = (
            None if not code else (CodeFormat.NUMBER if code.isdigit() else CodeFormat.TEXT)
        )

        self._state: S = S.DISARMED
        self._mode: S = S.DISARMED  # Grundmodus (bleibt während Countdown/Alarm erhalten)
        self._before_arming: S = S.DISARMED
        self._target: S | None = None  # Ziel während der Einschaltverzögerung
        self._countdown_until: datetime | None = None
        self._paused_until: datetime | None = None
        self._bypassed: set[str] = set()  # offen beim Scharfschalten -> erst nach dem Schließen überwacht
        self._trigger_entity: str | None = None
        self._trigger_name: str | None = None
        self._message_key: str | None = None
        self._message_items: list[str] = []

        self._timer_unsub = None
        self._pause_unsub = None
        self._alarm_unsub = None
        self._alarm_round = 0
        self._alarm_started: datetime | None = None
        self._alerter = Alerter(hass, self._opts)
        self._lights = AlarmLights(
            hass, self._opts.get(CONF_LIGHTS) or [], self.async_write_ha_state
        )
        self._history = AlarmHistory(hass, entry.entry_id, self.async_write_ha_state)
        self._watch = Watch(hass, self._opts, self._alerter, self)
        self._saved_notices: Any = None
        self._via_push = False  # Alarm wird gerade per Knopf in der Nachricht ausgeschaltet

    # ------------------------------------------------------------------ Hilfen
    @property
    def _sensors(self) -> list[dict[str, Any]]:
        return list(self._opts.get(CONF_SENSORS, [])) + list(self._opts.get(CONF_LOCKS, []))

    def _watched(self, mode: S) -> list[str]:
        """Entitäten, die im Modus überwacht werden."""
        key = KEY_AWAY if mode == S.ARMED_AWAY else KEY_NIGHT if mode == S.ARMED_NIGHT else None
        if key is None:
            return []
        return [d[KEY_ENTITY] for d in self._sensors if d.get(key)]

    def watched_now(self) -> list[str]:
        """Geräte, die im aktuellen Modus überwacht werden (auch während Alarm oder Pause)."""
        return self._watched(self._mode)

    def name_of(self, entity_id: str) -> str:
        return self._name(entity_id)

    @property
    def base_mode(self) -> str:
        return self._mode.value

    def _split_bypassed(self) -> tuple[list[str], list[str]]:
        """Nicht überwachte Geräte im aktuellen Modus: (offen, ausgefallen)."""
        down = [e for e in sorted(self._watched(self._mode)) if self._is_unknown(e)]
        return [e for e in sorted(self._bypassed) if self._is_open(e)], down

    def _refresh_message(self) -> None:
        """Hinweis auf offene oder ausgefallene Geräte an den aktuellen Stand anpassen."""
        if self._state not in ARMED_WATCHING:
            return
        if self._message_key not in (None, "still_open", "pause_over", "sensor_down"):
            return
        still_open, down = self._split_bypassed()
        if still_open:
            key = "pause_over" if self._message_key == "pause_over" else "still_open"
            self._set_message(key, [self._name(e) for e in still_open])
        elif down:
            self._set_message("sensor_down", [self._name(e) for e in down])
        else:
            self._set_message(None)

    def _name(self, entity_id: str) -> str:
        st = self.hass.states.get(entity_id)
        return st.name if st else entity_id

    def _raw(self, entity_id: str) -> str:
        st = self.hass.states.get(entity_id)
        return (st.state if st else "unavailable").lower()

    def _is_open(self, entity_id: str) -> bool:
        return self._raw(entity_id) in OPEN_STATES

    def _is_unknown(self, entity_id: str) -> bool:
        return self._raw(entity_id) in UNKNOWN_STATES

    def _open_or_unknown(self, entity_ids: list[str]) -> set[str]:
        return {e for e in entity_ids if self._is_open(e) or self._is_unknown(e)}

    def _check_code(self, code: str | None) -> None:
        if not self._code:
            return
        if str(code or "") != self._code:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="wrong_code"
            )

    def _needs_code(self) -> bool:
        """Code nötig, wenn die Anlage gerade überwacht, wartet oder alarmiert."""
        return self._state not in (S.DISARMED, S.ARMED_HOME, S.ARMING)

    def _cancel_timer(self) -> None:
        if self._timer_unsub:
            self._timer_unsub()
            self._timer_unsub = None
        self._countdown_until = None

    def _cancel_pause(self) -> None:
        if self._pause_unsub:
            self._pause_unsub()
            self._pause_unsub = None
        self._paused_until = None

    def _clear_trigger(self) -> None:
        self._trigger_entity = None
        self._trigger_name = None

    def _t(self, key: str, **kwargs: Any) -> str:
        return text(self.hass.config.language, key, **kwargs)

    def _set_message(self, key: str | None, items: list[str] | None = None) -> None:
        self._message_key = key
        self._message_items = list(items or [])

    def _message_text(self) -> str | None:
        if not self._message_key:
            return None
        return self._t(self._message_key, items=", ".join(self._message_items))

    # ---------------------------------------------------------- HA-Lebenszyklus
    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()

        watch = {d[KEY_ENTITY] for d in self._sensors}
        end_entity = self._opts.get(CONF_NIGHT_END_ENTITY)
        if end_entity:
            watch.add(end_entity)
        if watch:
            self.async_on_remove(
                async_track_state_change_event(self.hass, sorted(watch), self._on_change)
            )

        end_time = _parse_time(self._opts.get(CONF_NIGHT_END_TIME))
        if end_time:
            self.async_on_remove(
                async_track_time_change(
                    self.hass,
                    self._on_night_end_time,
                    hour=end_time.hour,
                    minute=end_time.minute,
                    second=end_time.second,
                )
            )

        self.async_on_remove(self._cancel_timer)
        self.async_on_remove(self._cancel_pause)
        self.async_on_remove(self._stop_alarm_loop)
        self.async_on_remove(self._lights.close)
        self.async_on_remove(self._watch.close)
        self.async_on_remove(self.hass.bus.async_listen(EVENT_PUSH_ACTION, self._on_push_action))

        await self._history.async_load()
        await self._restore()
        if self._state == S.TRIGGERED:
            self._start_alarm()  # Alarm lief vor dem Neustart: weiter alarmieren
        self._watch.start(self._saved_notices)

    async def _restore(self) -> None:
        """Nach Neustart den letzten Modus übernehmen, ohne Fehlalarm."""
        last = await self.async_get_last_state()
        if last is None:
            return
        attrs = last.attributes
        self._lights.restore(attrs.get("alarm_lights"))
        self._saved_notices = attrs.get("notices")
        try:
            state = S(last.state)
        except ValueError:
            return
        try:
            base = S(attrs.get("base_mode", S.DISARMED))
        except ValueError:
            base = S.DISARMED

        if state == S.TRIGGERED:
            self._mode = base if base in BASE_MODES else S.ARMED_AWAY
            self._state = S.TRIGGERED
            self._trigger_entity = attrs.get("trigger_entity")
            self._trigger_name = attrs.get("trigger_source")
            self._bypassed = self._open_or_unknown(self._watched(self._mode))
            return
        if state == S.ARMING:
            try:
                state = S(attrs.get("target_mode", S.DISARMED))
            except ValueError:
                state = S.DISARMED
        elif state == S.PENDING:
            state = base
        if state not in BASE_MODES:
            return
        # Offene oder nicht erreichbare Sensoren werden erst nach dem Schließen überwacht.
        self._mode = state
        self._state = state
        self._bypassed = self._open_or_unknown(self._watched(state))

    # ------------------------------------------------------------ Attribute
    @property
    def alarm_state(self) -> S:
        return self._state

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        configured = [d[KEY_ENTITY] for d in self._sensors]
        open_now = [e for e in configured if self._is_open(e)]
        unavailable = [e for e in configured if self._is_unknown(e)]
        return {
            "base_mode": self._mode.value,
            "target_mode": self._target.value if self._target else None,
            "countdown_until": self._countdown_until.isoformat() if self._countdown_until else None,
            "paused": self._paused_until is not None,
            "pause_until": self._paused_until.isoformat() if self._paused_until else None,
            "pause_minutes": int(self._opts.get(CONF_PAUSE_MINUTES, 10)),
            "trigger_entity": self._trigger_entity,
            "trigger_source": self._trigger_name,
            "message": self._message_text(),
            "message_key": self._message_key,
            "message_items": list(self._message_items),
            "away_blockers": self._away_blockers() if self._message_key == "away_blocked" else [],
            "open_sensors": [self._name(e) for e in open_now],
            "open_entities": open_now,
            "unavailable_sensors": [self._name(e) for e in unavailable],
            "bypassed_sensors": [self._name(e) for e in sorted(self._bypassed)],
            "bypassed_entities": sorted(self._bypassed),
            "code_required": bool(self._code),
            "sensor_list": [
                {
                    "entity_id": d[KEY_ENTITY],
                    "name": self._name(d[KEY_ENTITY]),
                    "open": self._is_open(d[KEY_ENTITY]),
                    "unavailable": self._is_unknown(d[KEY_ENTITY]),
                    "away": bool(d.get(KEY_AWAY)),
                    "night": bool(d.get(KEY_NIGHT)),
                }
                for d in self._sensors
            ],
            **self._lights.attributes,
            **self._watch.attributes,
            "alarm_history": self._history.items,
        }

    # ------------------------------------------------------- Bedienung (HA)
    async def async_alarm_disarm(self, code: str | None = None) -> None:
        if self._needs_code():
            self._check_code(code)
        self._set_mode(S.DISARMED)

    async def async_alarm_arm_home(self, code: str | None = None) -> None:
        if self._needs_code():
            self._check_code(code)
        self._set_mode(S.ARMED_HOME)

    async def async_alarm_arm_night(self, code: str | None = None) -> None:
        if self._state in (S.PENDING, S.TRIGGERED):
            self._check_code(code)
        self._set_mode(S.ARMED_NIGHT)

    async def async_alarm_arm_away(self, code: str | None = None) -> None:
        if self._state in (S.PENDING, S.TRIGGERED):
            self._check_code(code)
        self._try_arm_away(int(self._opts.get(CONF_EXIT_DELAY, 0)))

    @callback
    def _try_arm_away(self, delay: int) -> None:
        """Abwesend einschalten oder mit Begründung ablehnen."""
        problems = self._away_problems()
        if problems:
            items = ", ".join(problems)
            self._set_message("away_blocked", problems)
            persistent_notification.async_create(
                self.hass,
                self._message_text() or "",
                title=f"{NAME}: {self._t('away_blocked_title')}",
                notification_id=NOTIFY_ID_REJECTED,
            )
            self.async_write_ha_state()
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="away_blocked",
                translation_placeholders={"items": items},
            )
        persistent_notification.async_dismiss(self.hass, NOTIFY_ID_REJECTED)
        if delay > 0:
            self._start_arming(S.ARMED_AWAY, delay)
        else:
            self._set_mode(S.ARMED_AWAY)

    def _away_problems(self) -> list[str]:
        """Was muss vor 'Abwesend' noch erledigt werden?"""
        return [
            self._t(f"item_{b['action']}", name=b["name"]) for b in self._away_blockers()
        ]

    def _away_blockers(self) -> list[dict[str, str]]:
        """Geräte, die 'Abwesend' verhindern, mit der nötigen Aktion (close, lock, unavailable)."""
        blockers: dict[str, str] = {}
        for eid in self._watched(S.ARMED_AWAY):
            if self._is_open(eid):
                blockers[eid] = "lock" if eid.startswith("lock.") else "close"
        for lock in self._opts.get(CONF_LOCKS, []):
            if not lock.get(KEY_MUST_LOCK):
                continue
            eid = lock[KEY_ENTITY]
            raw = self._raw(eid)
            if raw in UNKNOWN_STATES:
                blockers[eid] = "unavailable"
            elif raw != LOCKED_STATE:
                blockers[eid] = "lock"
        return [
            {"entity_id": eid, "name": self._name(eid), "action": action}
            for eid, action in blockers.items()
        ]

    # --------------------------------------------------------- eigene Dienste
    async def async_pause(self, code: str | None = None) -> None:
        if self._state not in ARMED_WATCHING:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="pause_not_possible")
        self._check_code(code)
        minutes = int(self._opts.get(CONF_PAUSE_MINUTES, 10))
        self._cancel_pause()
        self._paused_until = dt_util.utcnow() + timedelta(minutes=minutes)
        self._pause_unsub = async_call_later(self.hass, minutes * 60, self._on_pause_end)
        self._set_message(None)
        self.async_write_ha_state()

    async def async_resume(self) -> None:
        if self._paused_until is None:
            return
        self._end_pause()

    async def async_cancel(self, code: str | None = None) -> None:
        """Countdown abbrechen: Einschalten zurücknehmen oder Fehlalarm verwerfen."""
        if self._state == S.ARMING:
            self._cancel_timer()
            self._target = None
            self._state = self._before_arming
            self._mode = self._before_arming
            self._watch.check_reminder()
            self.async_write_ha_state()
            return
        if self._state == S.PENDING:
            self._check_code(code)
            self._cancel_timer()
            if self._trigger_entity:
                self._bypassed.add(self._trigger_entity)  # wieder überwacht, sobald geschlossen
            self._clear_trigger()
            self._state = self._mode
            self.async_write_ha_state()
            return
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="nothing_to_cancel")

    async def async_lights_off(self) -> None:
        """Lampen, die der Alarm eingeschaltet hat, wieder ausschalten und prüfen."""
        if self._state == S.TRIGGERED:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="lights_alarm_active"
            )
        self._lights.turn_off()

    # ------------------------------------------------- Knöpfe in Nachrichten
    @callback
    def _on_push_action(self, event: Event) -> None:
        """Knopf in einer Handy-Nachricht gedrückt. Veraltete Nachrichten bewirken nichts."""
        action = event.data.get("action")
        if action == ACTION_STOP and self._state == S.TRIGGERED:
            if self._code and str(event.data.get("reply_text") or "").strip() != self._code:
                _LOGGER.warning("Falscher Code in der Alarm-Nachricht")
                self.hass.async_create_task(self._alerter.async_wrong_code(self._mode.value))
                return
            self.async_set_context(event.context)
            self._via_push = True
            self._set_mode(S.ARMED_HOME)
            self._via_push = False
        elif action == ACTION_ARM_AWAY and self._state == S.ARMED_HOME:
            self.async_set_context(event.context)
            # Alle weg: sofort scharf, die Einschaltverzögerung ist nur zum Hinausgehen da
            away = self._watch.everyone_away()
            try:
                self._try_arm_away(0 if away else int(self._opts.get(CONF_EXIT_DELAY, 0)))
            except HomeAssistantError:
                self.hass.async_create_task(
                    self._alerter.async_away_failed(self._message_text() or "")
                )

    # ------------------------------------------------------------- Abläufe
    @callback
    def _set_mode(self, mode: S) -> None:
        """Modus sofort setzen (räumt Countdown, Pause und Alarm auf)."""
        if self._state == S.TRIGGERED:
            self._end_alarm()
        self._cancel_timer()
        self._cancel_pause()
        self._clear_trigger()
        self._target = None
        old_mode = self._mode
        self._mode = mode
        if old_mode != mode:
            self.hass.async_create_task(self._alerter.async_mode_changed(old_mode.value, mode.value))
        self._state = mode
        self._set_message(None)
        self._bypassed = self._open_or_unknown(self._watched(mode))
        self._refresh_message()
        still_open, down = self._split_bypassed()
        self._watch.check_reminder()
        if mode != S.ARMED_AWAY:
            persistent_notification.async_dismiss(self.hass, NOTIFY_ID_REJECTED)
        if old_mode != mode:
            self._watch.mode_set(mode.value, down)
            self.hass.async_create_task(
                self._alerter.async_notify_mode(
                    mode.value, [self._name(e) for e in still_open], [self._name(e) for e in down]
                )
            )
        self.async_write_ha_state()

    @callback
    def _start_arming(self, target: S, delay: int) -> None:
        if self._state == S.TRIGGERED:
            self._end_alarm()
        self._cancel_timer()
        self._cancel_pause()
        self._clear_trigger()
        if self._state != S.ARMING:
            self._before_arming = self._mode if self._state != S.TRIGGERED else S.DISARMED
        self._target = target
        self._state = S.ARMING
        self._set_message(None)
        self._countdown_until = dt_util.utcnow() + timedelta(seconds=delay)
        self._timer_unsub = async_call_later(self.hass, delay, self._on_arming_done)
        self._watch.check_reminder()
        self.async_write_ha_state()

    @callback
    def _on_arming_done(self, _now: datetime) -> None:
        self._timer_unsub = None
        target = self._target or S.ARMED_AWAY
        self._set_mode(target)

    @callback
    def _trigger(self, entity_id: str) -> None:
        self._cancel_pause()
        self._trigger_entity = entity_id
        self._trigger_name = self._name(entity_id)
        delay_key = CONF_ENTRY_DELAY_AWAY if self._mode == S.ARMED_AWAY else CONF_ENTRY_DELAY_NIGHT
        delay = int(self._opts.get(delay_key, 0))
        if delay > 0:
            self._state = S.PENDING
            self._countdown_until = dt_util.utcnow() + timedelta(seconds=delay)
            self._timer_unsub = async_call_later(self.hass, delay, self._on_pending_done)
            self.async_write_ha_state()
        else:
            self._go_triggered()

    @callback
    def _on_pending_done(self, _now: datetime) -> None:
        self._timer_unsub = None
        self._go_triggered()

    @callback
    def _go_triggered(self) -> None:
        self._countdown_until = None
        self._state = S.TRIGGERED
        self._set_message("triggered", [self._trigger_name or ""])
        self._history.started(self._trigger_name or "", self._mode.value)
        self.async_write_ha_state()
        self.hass.bus.async_fire(
            f"{DOMAIN}_triggered",
            {
                "entity_id": self.entity_id,
                "mode": self._mode.value,
                "trigger_entity": self._trigger_entity,
                "trigger_source": self._trigger_name,
            },
        )
        self._start_alarm()

    # ------------------------------------------------------------ Alarmierung
    @callback
    def _start_alarm(self) -> None:
        """Lichter an, dann Push und Skript in Runden bis zum Ausschalten oder zur Höchstdauer."""
        self._stop_alarm_loop()
        self._alarm_round = 0
        self._alarm_started = dt_util.utcnow()
        self._lights.remember()  # vor dem Einschalten
        self.hass.async_create_task(
            self._alerter.async_start(self._mode.value, self._trigger_name or "", self._trigger_entity)
        )
        self._alarm_tick(None)

    @callback
    def _alarm_tick(self, _now: datetime | None) -> None:
        self._alarm_unsub = None
        if self._state != S.TRIGGERED:
            return
        max_minutes = int(self._opts.get(CONF_MAX_MINUTES, 0) or 0)
        if max_minutes and self._alarm_started:
            if dt_util.utcnow() - self._alarm_started >= timedelta(minutes=max_minutes):
                _LOGGER.info("Höchstdauer erreicht, Alarm-Runden gestoppt")
                return
        self._alarm_round += 1
        self.hass.async_create_task(
            self._alerter.async_round(
                self._mode.value, self._trigger_name or "", self._trigger_entity, self._alarm_round
            )
        )
        repeat = int(self._opts.get(CONF_REPEAT_SECONDS, 30) or 0)
        if repeat > 0:
            self._alarm_unsub = async_call_later(self.hass, repeat, self._alarm_tick)

    @callback
    def _stop_alarm_loop(self) -> None:
        if self._alarm_unsub:
            self._alarm_unsub()
            self._alarm_unsub = None

    @callback
    def _end_alarm(self) -> None:
        """Alarm wird ausgeschaltet: Runden stoppen, Handys informieren. Lichter bleiben an, bis jemand sie ausschaltet."""
        self._stop_alarm_loop()
        self._alarm_started = None
        self._lights.alarm_ended()
        self._history.ended(self._context.user_id if self._context else None, self._via_push)
        self.hass.async_create_task(self._alerter.async_end(self._mode.value))

    @callback
    def _on_pause_end(self, _now: datetime) -> None:
        self._pause_unsub = None
        self._end_pause()

    @callback
    def _end_pause(self) -> None:
        self._cancel_pause()
        open_now = self._open_or_unknown(self._watched(self._mode))
        self._bypassed |= open_now
        self._set_message("pause_over" if open_now else None)
        self._refresh_message()
        self.async_write_ha_state()

    # ------------------------------------------------------------ Nachtende
    def _night_auto_end_allowed(self) -> bool:
        return self._state == S.ARMED_NIGHT and not self._opts.get(CONF_NIGHT_MANUAL_ONLY)

    @callback
    def _on_night_end_time(self, _now: datetime) -> None:
        if self._night_auto_end_allowed():
            _LOGGER.debug("Nachtende per Uhrzeit")
            self._set_mode(S.ARMED_HOME)

    def _is_night_end_event(self, entity_id: str, new: State | None, old: State | None) -> bool:
        if entity_id != self._opts.get(CONF_NIGHT_END_ENTITY):
            return False
        wanted = str(self._opts.get(CONF_NIGHT_END_STATE) or "").strip().lower()
        if not wanted or new is None or new.state.lower() != wanted:
            return False
        if old is not None and old.state.lower() == wanted:
            return False
        if not self._night_auto_end_allowed():
            return False
        now = dt_util.now().time()
        return _in_window(
            now,
            _parse_time(self._opts.get(CONF_NIGHT_WINDOW_START)),
            _parse_time(self._opts.get(CONF_NIGHT_WINDOW_END)),
        )

    # ------------------------------------------------------ Sensor-Änderung
    @callback
    def _on_change(self, event: Event[EventStateChangedData]) -> None:
        entity_id = event.data["entity_id"]
        new: State | None = event.data["new_state"]
        old: State | None = event.data["old_state"]

        # 1. Nachtende hat Vorrang (z. B. Haustür im Zeitfenster aufgeschlossen).
        if self._is_night_end_event(entity_id, new, old):
            _LOGGER.debug("Nachtende durch %s", entity_id)
            self._set_mode(S.ARMED_HOME)
            return

        new_raw = (new.state if new else "unavailable").lower()
        old_raw = (old.state if old else "unavailable").lower()

        self._watch.sensor_changed(entity_id)
        if new_raw in UNKNOWN_STATES:
            self._refresh_message()
            self.async_write_ha_state()  # Anzeige (nicht erreichbar) aktualisieren
            return

        new_open = new_raw in OPEN_STATES
        if not new_open:
            # Geschlossen: ab jetzt wieder normal überwacht.
            self._bypassed.discard(entity_id)
            if self._message_key == "away_blocked":
                rest = self._away_problems()
                self._set_message("away_blocked" if rest else None, rest)
                if not rest:
                    persistent_notification.async_dismiss(self.hass, NOTIFY_ID_REJECTED)
            self._refresh_message()
            self.async_write_ha_state()
            return

        watched = entity_id in self._watched(self._mode)
        if self._state not in ARMED_WATCHING or not watched:
            self.async_write_ha_state()
            return
        if old_raw in UNKNOWN_STATES:
            # Von "nicht erreichbar" auf "offen": kein Alarm, erst nach dem Schließen überwachen.
            self._bypassed.add(entity_id)
            self._refresh_message()
            self.async_write_ha_state()
            return
        if old_raw in OPEN_STATES or entity_id in self._bypassed:
            self.async_write_ha_state()
            return
        if self._paused_until is not None:
            self.async_write_ha_state()
            return
        self._trigger(entity_id)
