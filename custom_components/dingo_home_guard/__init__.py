"""Dingo Home Guard: universelle Alarmanlage für Home Assistant."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, SIREN_FILE, SIREN_URL, VERSION, default_options
from .history import history_store
from .websocket import async_register as async_register_websocket

PLATFORMS: list[Platform] = [Platform.ALARM_CONTROL_PANEL]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

CARD_FILE = "dingo-home-guard-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILE}"
EDITOR_FILE = "dingo-home-guard-editor.js"
EDITOR_URL = f"/{DOMAIN}/{EDITOR_FILE}"
LOGO_URL = f"/{DOMAIN}/logo.png"


def get_options(entry: ConfigEntry) -> dict[str, Any]:
    """Optionen mit Standardwerten auffüllen."""
    return {**default_options(), **entry.options}


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Einmalig: Dashboard-Karte bereitstellen und in jede Oberfläche laden."""
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(CARD_URL, str(Path(__file__).parent / "frontend" / CARD_FILE), False),
            StaticPathConfig(EDITOR_URL, str(Path(__file__).parent / "frontend" / EDITOR_FILE), False),
            StaticPathConfig(SIREN_URL, str(Path(__file__).parent / "frontend" / SIREN_FILE), True),
            StaticPathConfig(LOGO_URL, str(Path(__file__).parent / "brand" / "icon.png"), False),
        ]
    )
    async_register_websocket(hass)
    add_extra_js_url(hass, f"{CARD_URL}?v={VERSION}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    entry.runtime_data = get_options(entry)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Integration gelöscht: Alarm-Verlauf mit entfernen."""
    await history_store(hass, entry.entry_id).async_remove()


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Neue Einstellungen: neu laden. Der Modus bleibt dank Wiederherstellung erhalten."""
    await hass.config_entries.async_reload(entry.entry_id)
