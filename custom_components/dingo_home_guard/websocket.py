"""Einstellungen für den Karten-Editor lesen und speichern (nur für Administratoren)."""

from __future__ import annotations

import copy
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv, entity_registry as er

from .const import (
    CAM_CHOICES,
    CONF_ALARM_SCRIPT,
    CONF_CAM_AWAY,
    CONF_CAM_HOME,
    CONF_CAM_NIGHT,
    CONF_CAM_OFF,
    CONF_CAMERA_CODE,
    CONF_CAMERA_PANELS,
    CONF_CODE,
    CONF_ENTRY_DELAY_AWAY,
    CONF_ENTRY_DELAY_NIGHT,
    CONF_EXIT_DELAY,
    CONF_LIGHTS,
    CONF_LOCKS,
    CONF_MAX_MINUTES,
    CONF_MODE_SCRIPT,
    CONF_NIGHT_END_ENTITY,
    CONF_NIGHT_END_STATE,
    CONF_NIGHT_END_TIME,
    CONF_NIGHT_MANUAL_ONLY,
    CONF_NIGHT_WINDOW_END,
    CONF_NIGHT_WINDOW_START,
    CONF_NOTIFY,
    CONF_NOTIFY_CHANNEL,
    CONF_NOTIFY_ISSUES,
    CONF_NOTIFY_REMINDER,
    CONF_NOTIFY_MODE,
    CONF_NOTIFY_NIGHT_HOME_ONLY,
    CONF_NOTIFY_TTS,
    CONF_PAUSE_MINUTES,
    CONF_REPEAT_SECONDS,
    CONF_RESET_SPEAKERS,
    CONF_RESET_VOLUME,
    CONF_SENSORS,
    CONF_SOUND,
    CONF_SOUND_SECONDS,
    CONF_SPEAKER_VOLUME,
    CONF_SPEAKERS,
    CONF_TTS_ENTITY,
    DOMAIN,
    KEY_AWAY,
    KEY_ENTITY,
    KEY_MUST_LOCK,
    KEY_NIGHT,
    KEY_PERSON,
    KEY_SERVICE,
    default_options,
)

# Diese Werte verlassen die Integration nie, der Editor erfährt nur "eingestellt oder nicht".
SECRETS = (CONF_CODE, CONF_CAMERA_CODE)

# In diesen Zuständen würde Speichern (= Neuladen) einen Ablauf abbrechen.
BUSY_STATES = ("arming", "pending", "triggered")


def _optional(validator: Any) -> Any:
    """Leer (None oder "") erlauben, sonst prüfen."""

    def check(value: Any) -> Any:
        if value is None or value == "":
            return None
        return validator(value)

    return check


def _unique(key: str | None = None) -> Any:
    """Doppelte Einträge entfernen, der erste bleibt."""

    def check(items: list[Any]) -> list[Any]:
        seen: set[str] = set()
        out: list[Any] = []
        for item in items:
            ident = item[key] if key else item
            if ident not in seen:
                seen.add(ident)
                out.append(item)
        return out

    return check


def _number(low: int, high: int) -> Any:
    return vol.All(vol.Coerce(int), vol.Range(min=low, max=high))


def _text(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise vol.Invalid("text expected")
    return value.strip()


def _time_text(value: Any) -> str:
    """Uhrzeit prüfen, aber als Text behalten (so speichert es auch das Backend-Menü)."""
    cv.time(value)
    return str(value)


def _notify_service(value: Any) -> str:
    service = _text(value)
    if "." not in service:
        service = f"notify.{service}"
    return cv.service(service)


def _entities(*domains: str) -> Any:
    return vol.All([cv.entity_domain(list(domains))], _unique())


def _devices(domain: str, *flags: str) -> Any:
    item: dict[Any, Any] = {vol.Required(KEY_ENTITY): cv.entity_domain(domain)}
    item.update({vol.Optional(flag, default=False): bool for flag in flags})
    return vol.All([vol.Schema(item)], _unique(KEY_ENTITY))


SAVE_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_SENSORS): _devices("binary_sensor", KEY_AWAY, KEY_NIGHT),
        vol.Optional(CONF_LOCKS): _devices("lock", KEY_AWAY, KEY_NIGHT, KEY_MUST_LOCK),
        vol.Optional(CONF_CODE): _text,
        vol.Optional(CONF_EXIT_DELAY): _number(0, 600),
        vol.Optional(CONF_ENTRY_DELAY_AWAY): _number(0, 600),
        vol.Optional(CONF_ENTRY_DELAY_NIGHT): _number(0, 600),
        vol.Optional(CONF_PAUSE_MINUTES): _number(1, 240),
        vol.Optional(CONF_NIGHT_MANUAL_ONLY): bool,
        vol.Optional(CONF_NIGHT_END_TIME): _optional(_time_text),
        vol.Optional(CONF_NIGHT_END_ENTITY): _optional(cv.entity_id),
        vol.Optional(CONF_NIGHT_END_STATE): _text,
        vol.Optional(CONF_NIGHT_WINDOW_START): _optional(_time_text),
        vol.Optional(CONF_NIGHT_WINDOW_END): _optional(_time_text),
        vol.Optional(CONF_LIGHTS): _entities("light", "switch"),
        vol.Optional(CONF_NOTIFY): vol.All(
            [
                vol.Schema(
                    {
                        vol.Required(KEY_SERVICE): _notify_service,
                        vol.Optional(KEY_PERSON, default=None): _optional(cv.entity_domain("person")),
                    }
                )
            ],
            _unique(KEY_SERVICE),
        ),
        vol.Optional(CONF_NOTIFY_NIGHT_HOME_ONLY): bool,
        vol.Optional(CONF_NOTIFY_TTS): bool,
        vol.Optional(CONF_NOTIFY_MODE): bool,
        vol.Optional(CONF_NOTIFY_ISSUES): bool,
        vol.Optional(CONF_NOTIFY_REMINDER): bool,
        vol.Optional(CONF_NOTIFY_CHANNEL): vol.All(_text, lambda v: v or "dingo_home_guard"),
        vol.Optional(CONF_ALARM_SCRIPT): _optional(cv.entity_domain("script")),
        vol.Optional(CONF_REPEAT_SECONDS): _number(0, 3600),
        vol.Optional(CONF_MAX_MINUTES): _number(0, 240),
        vol.Optional(CONF_RESET_SPEAKERS): _entities("media_player"),
        vol.Optional(CONF_RESET_VOLUME): _number(0, 100),
        vol.Optional(CONF_SPEAKERS): _entities("media_player"),
        vol.Optional(CONF_SPEAKER_VOLUME): _number(0, 100),
        vol.Optional(CONF_SOUND): _text,
        vol.Optional(CONF_SOUND_SECONDS): _number(0, 120),
        vol.Optional(CONF_TTS_ENTITY): _optional(cv.entity_domain("tts")),
        vol.Optional(CONF_CAMERA_PANELS): _entities("alarm_control_panel"),
        vol.Optional(CONF_CAMERA_CODE): _text,
        vol.Optional(CONF_CAM_HOME): vol.In(CAM_CHOICES),
        vol.Optional(CONF_CAM_AWAY): vol.In(CAM_CHOICES),
        vol.Optional(CONF_CAM_NIGHT): vol.In(CAM_CHOICES),
        vol.Optional(CONF_CAM_OFF): vol.In(CAM_CHOICES),
        vol.Optional(CONF_MODE_SCRIPT): _optional(cv.entity_domain("script")),
    }
)


class SaveError(Exception):
    """Speichern abgelehnt: Schlüssel für den Text in der Karte, dazu das betroffene Feld."""

    def __init__(self, code: str, field: str = "") -> None:
        super().__init__(field or code)
        self.code = code
        self.field = field


def merge_options(current: dict[str, Any], changes: Any, own_entity: str | None) -> dict[str, Any]:
    """Änderungen prüfen und mit den bisherigen Einstellungen zusammenführen."""
    try:
        clean = SAVE_SCHEMA(changes)
    except vol.MultipleInvalid as err:
        path = err.errors[0].path
        raise SaveError("invalid", str(path[0]) if path else "") from err
    options = {**current, **clean}
    if bool(options[CONF_NIGHT_WINDOW_START]) != bool(options[CONF_NIGHT_WINDOW_END]):
        raise SaveError("window_incomplete", CONF_NIGHT_WINDOW_START)
    if options[CONF_NIGHT_END_ENTITY] and not options[CONF_NIGHT_END_STATE]:
        raise SaveError("state_missing", CONF_NIGHT_END_STATE)
    if own_entity and own_entity in options[CONF_CAMERA_PANELS]:
        raise SaveError("invalid", CONF_CAMERA_PANELS)
    return options


def _options(entry: ConfigEntry) -> dict[str, Any]:
    return {**default_options(), **copy.deepcopy(dict(entry.options))}


def _own_entity(hass: HomeAssistant, entry: ConfigEntry) -> str | None:
    for item in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id):
        if item.domain == "alarm_control_panel":
            return item.entity_id
    return None


def _payload(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    options = _options(entry)
    return {
        "revision": entry.modified_at.isoformat(),
        "entity_id": _own_entity(hass, entry),
        "config": {k: v for k, v in options.items() if k not in SECRETS},
        "secrets_set": {k: bool(options.get(k)) for k in SECRETS},
        "notify_services": sorted(
            f"notify.{name}"
            for name in hass.services.async_services_for_domain("notify")
            if name not in ("send_message", "persistent_notification")
        ),
    }


def _entry(hass: HomeAssistant) -> ConfigEntry | None:
    entries = hass.config_entries.async_entries(DOMAIN)
    return entries[0] if entries else None


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/config/get"})
@callback
def ws_get_config(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Einstellungen ohne Codes ausgeben."""
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "")
        return
    connection.send_result(msg["id"], _payload(hass, entry))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/config/save",
        vol.Required("revision"): str,
        vol.Required("config"): dict,
    }
)
@callback
def ws_save_config(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Einstellungen prüfen und speichern. Die Integration lädt sich danach selbst neu."""
    entry = _entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_found", "")
        return
    if msg["revision"] != entry.modified_at.isoformat():
        connection.send_error(msg["id"], "conflict", "")
        return
    own = _own_entity(hass, entry)
    state = hass.states.get(own) if own else None
    if state and (state.state in BUSY_STATES or state.attributes.get("paused")):
        connection.send_error(msg["id"], "busy", "")
        return
    try:
        options = merge_options(_options(entry), msg["config"], own)
    except SaveError as err:
        connection.send_error(msg["id"], err.code, err.field)
        return
    hass.config_entries.async_update_entry(entry, options=options)
    connection.send_result(msg["id"], _payload(hass, entry))


@callback
def async_register(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_get_config)
    websocket_api.async_register_command(hass, ws_save_config)
