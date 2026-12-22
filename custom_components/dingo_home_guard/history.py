"""Alarm-Verlauf: die letzten Alarme, dauerhaft gespeichert."""

from __future__ import annotations

from collections.abc import Callable
import logging
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

MAX_ITEMS = 20


def history_store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    return Store(hass, 1, f"{DOMAIN}.history.{entry_id}")


class AlarmHistory:
    """Neueste zuerst. Eintrag: start, end, mode, sensor, by (Name), push (per Handy-Nachricht)."""

    def __init__(self, hass: HomeAssistant, entry_id: str, updated: Callable[[], None]) -> None:
        self.hass = hass
        self._store = history_store(hass, entry_id)
        self._updated = updated
        self.items: list[dict[str, Any]] = []

    async def async_load(self) -> None:
        try:
            data = await self._store.async_load()
        except Exception as err:  # noqa: BLE001 - ein defekter Verlauf darf die Anlage nicht stoppen
            _LOGGER.warning("Alarm-Verlauf nicht lesbar: %s", err)
            return
        items = data.get("items") if isinstance(data, dict) else None
        self.items = [i for i in items if isinstance(i, dict)][:MAX_ITEMS] if items else []

    async def _async_save(self) -> None:
        await self._store.async_save({"items": self.items})

    @callback
    def started(self, sensor: str, mode: str) -> None:
        item = {
            "start": dt_util.utcnow().isoformat(),
            "end": None,
            "mode": mode,
            "sensor": sensor,
            "by": None,
            "push": False,
        }
        self.items = [item, *self.items][:MAX_ITEMS]
        self.hass.async_create_task(self._async_save())

    @callback
    def ended(self, user_id: str | None, push: bool) -> None:
        if not self.items or self.items[0].get("end"):
            return
        item = {**self.items[0], "end": dt_util.utcnow().isoformat(), "push": push}
        self.items = [item, *self.items[1:]]
        self.hass.async_create_task(self._async_finish(item, user_id))

    async def _async_finish(self, item: dict[str, Any], user_id: str | None) -> None:
        """Namen nachtragen und speichern."""
        user = await self.hass.auth.async_get_user(user_id) if user_id else None
        if user and user.name:
            self.items = [{**i, "by": user.name} if i is item else i for i in self.items]
            self._updated()
        await self._async_save()
