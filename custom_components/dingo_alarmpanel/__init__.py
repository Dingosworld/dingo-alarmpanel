"""Dingo Alarmpanel: universelle Alarmanlage für Home Assistant."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import default_options

PLATFORMS: list[Platform] = [Platform.ALARM_CONTROL_PANEL]


def get_options(entry: ConfigEntry) -> dict[str, Any]:
    """Optionen mit Standardwerten auffüllen."""
    return {**default_options(), **entry.options}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    entry.runtime_data = get_options(entry)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Neue Einstellungen: neu laden. Der Modus bleibt dank Wiederherstellung erhalten."""
    await hass.config_entries.async_reload(entry.entry_id)
