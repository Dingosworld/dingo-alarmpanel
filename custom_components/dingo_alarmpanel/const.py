"""Konstanten für Dingo Alarmpanel."""

from __future__ import annotations

from typing import Any

DOMAIN = "dingo_alarmpanel"
NAME = "Dingo Alarmpanel"
VERSION = "0.1.1"

# --- Einstellungen (Optionen des Eintrags) ---------------------------------
CONF_SENSORS = "sensors"  # Liste: {entity_id, away, night}
CONF_LOCKS = "locks"  # Liste: {entity_id, away, night, must_be_locked}

# Felder je Gerät
KEY_ENTITY = "entity_id"
KEY_AWAY = "away"
KEY_NIGHT = "night"
KEY_MUST_LOCK = "must_be_locked"

# Allgemein
CONF_CODE = "code"
CONF_EXIT_DELAY = "exit_delay"
CONF_ENTRY_DELAY_AWAY = "entry_delay_away"
CONF_ENTRY_DELAY_NIGHT = "entry_delay_night"
CONF_PAUSE_MINUTES = "pause_minutes"

# Nacht
CONF_NIGHT_MANUAL_ONLY = "night_manual_only"
CONF_NIGHT_END_TIME = "night_end_time"
CONF_NIGHT_END_ENTITY = "night_end_entity"
CONF_NIGHT_END_STATE = "night_end_state"
CONF_NIGHT_WINDOW_START = "night_window_start"
CONF_NIGHT_WINDOW_END = "night_window_end"


def default_options() -> dict[str, Any]:
    """Grundwerte für alle Einstellungen."""
    return {
        CONF_SENSORS: [],
        CONF_LOCKS: [],
        CONF_CODE: "",
        CONF_EXIT_DELAY: 0,
        CONF_ENTRY_DELAY_AWAY: 0,
        CONF_ENTRY_DELAY_NIGHT: 0,
        CONF_PAUSE_MINUTES: 10,
        CONF_NIGHT_MANUAL_ONLY: False,
        CONF_NIGHT_END_TIME: None,
        CONF_NIGHT_END_ENTITY: None,
        CONF_NIGHT_END_STATE: "",
        CONF_NIGHT_WINDOW_START: None,
        CONF_NIGHT_WINDOW_END: None,
    }


# --- Zustände der Geräte ------------------------------------------------------
# Was als "offen" gilt. Alles andere (außer unbekannt) gilt als "zu".
OPEN_STATES = {"on", "unlocked", "open", "opening", "unlocking", "jammed"}
UNKNOWN_STATES = {"unavailable", "unknown", "none", ""}
LOCKED_STATE = "locked"

# --- Dienste ------------------------------------------------------------------
SERVICE_PAUSE = "pause"
SERVICE_RESUME = "resume"
SERVICE_CANCEL = "cancel"

# --- Benachrichtigungen ------------------------------------------------------
NOTIFY_ID_REJECTED = f"{DOMAIN}_rejected"

# --- Texte für Hinweise (Sprache folgt der HA-Systemsprache) ------------------
MESSAGES: dict[str, dict[str, str]] = {
    "de": {
        "away_blocked": "Abwesend nicht möglich. Bitte erst erledigen: {items}",
        "away_blocked_title": "Abwesend nicht eingeschaltet",
        "still_open": "Noch offen, wird erst nach dem Schließen überwacht: {items}",
        "pause_over": "Pause vorbei. Noch offen, wird erst nach dem Schließen überwacht: {items}",
        "triggered": "Alarm ausgelöst durch: {items}",
        "item_close": "{name} schließen",
        "item_lock": "{name} abschließen",
        "item_unavailable": "{name} nicht erreichbar",
    },
    "en": {
        "away_blocked": "Away not possible. Please first: {items}",
        "away_blocked_title": "Away not armed",
        "still_open": "Still open, monitored once closed: {items}",
        "pause_over": "Pause over. Still open, monitored once closed: {items}",
        "triggered": "Alarm triggered by: {items}",
        "item_close": "close {name}",
        "item_lock": "lock {name}",
        "item_unavailable": "{name} unavailable",
    },
}


def text(language: str | None, key: str, **kwargs: Any) -> str:
    """Text in der passenden Sprache (Deutsch, sonst Englisch)."""
    lang = "de" if (language or "").lower().startswith("de") else "en"
    return MESSAGES[lang][key].format(**kwargs)
