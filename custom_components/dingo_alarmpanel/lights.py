"""Alarmbeleuchtung: merken, welche Lampen der Alarm eingeschaltet hat, und sie geprüft ausschalten."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import datetime
import logging
from typing import Any

from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.event import async_call_later, async_track_state_change_event

_LOGGER = logging.getLogger(__name__)

ATTEMPTS = 3  # so oft wird das Ausschalten versucht
WAIT_SECONDS = 8  # so lange dürfen die Lampen je Versuch brauchen
CONFIRM_SECONDS = 2  # danach noch einmal nachsehen, ob sie wirklich aus geblieben sind
DONE_SECONDS = 15  # so lange steht "alle aus" auf der Karte
SETTLE_SECONDS = 15  # nach dem Alarm: Lampen, die nie angingen, vergessen

STATUS_SWITCHING = "switching"
STATUS_DONE = "done"
STATUS_FAILED = "failed"


class AlarmLights:
    """Merkt sich nur Lampen, die vor dem Alarm aus waren. Was schon an war, bleibt an."""

    def __init__(
        self, hass: HomeAssistant, configured: list[str], on_change: Callable[[], None]
    ) -> None:
        self.hass = hass
        self._configured = list(configured)
        self._on_change = on_change
        self._entities: list[str] = []
        self._status: str | None = None
        self._task: asyncio.Task | None = None
        self._unsub_track: Callable[[], None] | None = None
        self._unsub_done: Callable[[], None] | None = None
        self._unsub_settle: Callable[[], None] | None = None

    # ------------------------------------------------------------------ Hilfen
    def _raw(self, entity_id: str) -> str | None:
        """Zustand der Lampe, None wenn es sie in HA nicht (mehr) gibt."""
        st = self.hass.states.get(entity_id)
        return st.state.lower() if st else None

    def _any_on(self, entity_ids: list[str]) -> bool:
        return any(self._raw(e) == "on" for e in entity_ids)

    def _not_off(self, entity_ids: list[str]) -> list[str]:
        """Lampen, die an sind oder deren Zustand unbekannt ist."""
        return [e for e in entity_ids if self._raw(e) not in ("off", None)]

    def _expand(self) -> list[str]:
        """Gruppen in einzelne Lampen auflösen, damit jede für sich geprüft wird."""
        out: list[str] = []
        seen: set[str] = set()
        queue = list(self._configured)
        while queue:
            entity_id = queue.pop(0)
            if entity_id in seen:
                continue
            seen.add(entity_id)
            st = self.hass.states.get(entity_id)
            members = st.attributes.get("entity_id") if st else None
            if isinstance(members, (list, tuple, set)) and members:
                queue = list(members) + queue
            else:
                out.append(entity_id)
        return out

    @callback
    def _track(self) -> None:
        """Den gemerkten Lampen folgen, damit die Anzeige stimmt."""
        if self._unsub_track:
            self._unsub_track()
            self._unsub_track = None
        if self._entities:
            self._unsub_track = async_track_state_change_event(
                self.hass, list(self._entities), self._on_light
            )

    @callback
    def _cancel_timers(self) -> None:
        if self._unsub_done:
            self._unsub_done()
            self._unsub_done = None
        if self._unsub_settle:
            self._unsub_settle()
            self._unsub_settle = None

    @callback
    def _cancel_task(self) -> None:
        if self._task:
            self._task.cancel()
            self._task = None

    # ----------------------------------------------------------------- Anzeige
    @property
    def attributes(self) -> dict[str, Any]:
        lights = []
        for entity_id in self._not_off(self._entities):
            st = self.hass.states.get(entity_id)
            lights.append(
                {
                    "entity_id": entity_id,
                    "name": st.name if st else entity_id,
                    "unavailable": self._raw(entity_id) != "on",
                }
            )
        return {"alarm_lights": lights, "alarm_lights_status": self._status}

    # ------------------------------------------------------------------ Ablauf
    @callback
    def restore(self, saved: Any) -> None:
        """Nach einem Neustart: gemerkte Lampen übernehmen, die nicht schon aus sind."""
        for item in saved if isinstance(saved, list) else []:
            entity_id = item.get("entity_id") if isinstance(item, dict) else None
            if entity_id and entity_id not in self._entities and self._raw(entity_id) != "off":
                self._entities.append(entity_id)
        self._track()

    @callback
    def remember(self) -> None:
        """Direkt vor dem Einschalten: Lampen merken, die gerade aus sind."""
        self._cancel_task()  # neuer Alarm: nichts mehr ausschalten
        self._cancel_timers()
        self._status = None
        for entity_id in self._expand():
            if self._raw(entity_id) == "off" and entity_id not in self._entities:
                self._entities.append(entity_id)
        self._track()

    @callback
    def alarm_ended(self) -> None:
        """Lampen, die trotz Alarm nicht angingen, nach kurzer Zeit vergessen."""
        if self._unsub_settle:
            self._unsub_settle()
        self._unsub_settle = async_call_later(self.hass, SETTLE_SECONDS, self._settle)

    @callback
    def _settle(self, _now: datetime) -> None:
        self._unsub_settle = None
        if self._task:
            return  # das Ausschalten räumt am Ende selbst auf
        self._entities = [e for e in self._entities if self._raw(e) != "off"]
        self._track()
        self._on_change()

    @callback
    def _on_light(self, event: Event[EventStateChangedData]) -> None:
        new = event.data["new_state"]
        old = event.data["old_state"]
        if self._task is None and new is not None and new.state == "off":
            if old is None or old.state != "off":
                # Von Hand ausgeschaltet: gehört nicht mehr zur Alarmbeleuchtung.
                entity_id = event.data["entity_id"]
                self._entities = [e for e in self._entities if e != entity_id]
                self._track()
                if not self._entities:
                    self._status = None
        self._on_change()

    @callback
    def turn_off(self) -> None:
        """Ausschalten im Hintergrund starten. Das Ergebnis steht in den Attributen."""
        if self._task:
            return
        targets = self._not_off(self._entities)
        if not targets:
            return
        self._cancel_timers()
        self._status = STATUS_SWITCHING
        self._task = self.hass.async_create_background_task(
            self._run(targets), "dingo_alarmpanel_lights_off"
        )
        self._on_change()

    async def _call(self, service: str, entity_ids: list[str]) -> None:
        try:
            await self.hass.services.async_call(
                "homeassistant", service, {"entity_id": entity_ids}, blocking=False
            )
        except Exception as err:  # noqa: BLE001 - ein Fehler darf die Prüfung nicht abbrechen
            _LOGGER.warning("Alarmbeleuchtung: %s fehlgeschlagen: %s", service, err)

    async def _wait_until_off(self, entity_ids: list[str]) -> None:
        for _ in range(WAIT_SECONDS * 2):
            if not self._any_on(entity_ids):
                return
            await asyncio.sleep(0.5)

    async def _run(self, targets: list[str]) -> None:
        """Ausschalten, nachsehen und bei Bedarf wiederholen."""
        for _ in range(ATTEMPTS):
            await self._call("turn_off", self._not_off(targets))
            await self._wait_until_off(targets)
            if self._any_on(targets):
                continue
            # Alle melden "aus": Zustand neu abfragen und noch einmal nachsehen.
            await self._call("update_entity", targets)
            await asyncio.sleep(CONFIRM_SECONDS)
            if not self._any_on(targets):
                break
        self._task = None
        left = self._not_off(targets)
        self._entities = left
        self._track()
        if left:
            self._status = STATUS_FAILED
            _LOGGER.warning("Alarmbeleuchtung nicht vollständig aus: %s", ", ".join(left))
        else:
            self._status = STATUS_DONE
            self._unsub_done = async_call_later(self.hass, DONE_SECONDS, self._clear_done)
        self._on_change()

    @callback
    def _clear_done(self, _now: datetime) -> None:
        self._unsub_done = None
        self._status = None
        self._on_change()

    @callback
    def close(self) -> None:
        """Beim Entladen der Integration alles abmelden."""
        self._cancel_task()
        self._cancel_timers()
        if self._unsub_track:
            self._unsub_track()
            self._unsub_track = None
