"""Konstanten für Dingo Home Guard."""

from __future__ import annotations

from typing import Any

DOMAIN = "dingo_home_guard"
NAME = "Dingo Home Guard"
VERSION = "0.15.0"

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

# Alarmierung
CONF_LIGHTS = "lights"  # Liste von Entitäten (light, switch)
CONF_NOTIFY = "notify"  # Liste: {service, person}
KEY_SERVICE = "service"
KEY_PERSON = "person"
CONF_NOTIFY_NIGHT_HOME_ONLY = "notify_night_home_only"
CONF_NOTIFY_TTS = "notify_tts"
CONF_NOTIFY_CHANNEL = "notify_channel"
CONF_NOTIFY_MODE = "notify_mode_change"  # lautlose Nachricht bei jedem Moduswechsel
CONF_NOTIFY_ISSUES = "notify_sensor_issues"  # ausgefallene Sensoren, schwache Batterien
CONF_NOTIFY_REMINDER = "notify_away_reminder"  # alle weg, Anlage steht noch auf Home
CONF_ALARM_SCRIPT = "alarm_script"
CONF_REPEAT_SECONDS = "repeat_seconds"
CONF_MAX_MINUTES = "max_minutes"
CONF_RESET_SPEAKERS = "reset_speakers"  # nach Alarmende auf feste Lautstärke
CONF_RESET_VOLUME = "reset_volume"  # Prozent

# Lautsprecher
CONF_SPEAKERS = "speakers"  # media_player-Entitäten
CONF_SPEAKER_VOLUME = "speaker_volume"  # Prozent
CONF_SOUND = "sound"  # eigene Tondatei (leer = eingebauter Ton)
CONF_SOUND_SECONDS = "sound_seconds"
CONF_TTS_ENTITY = "tts_entity"  # Sprachdienst (optional)
# Kameraüberwachung und Moduswechsel
CONF_CAMERA_PANELS = "camera_panels"  # fremde alarm_control_panel (z. B. eufy HomeBase)
CONF_CAMERA_CODE = "camera_code"
CONF_CAM_HOME = "camera_home"
CONF_CAM_AWAY = "camera_away"
CONF_CAM_NIGHT = "camera_night"
CONF_CAM_OFF = "camera_off"
CAM_CHOICES = ["none", "disarmed", "armed_home", "armed_away", "armed_night"]
CAM_SERVICE = {
    "disarmed": "alarm_disarm",
    "armed_home": "alarm_arm_home",
    "armed_away": "alarm_arm_away",
    "armed_night": "alarm_arm_night",
}
CONF_MODE_SCRIPT = "mode_script"
SIREN_FILE = "dingo-home-guard-siren.wav"
SIREN_URL = f"/{DOMAIN}/{SIREN_FILE}"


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
        CONF_LIGHTS: [],
        CONF_NOTIFY: [],
        CONF_NOTIFY_NIGHT_HOME_ONLY: True,
        CONF_NOTIFY_TTS: False,
        CONF_NOTIFY_MODE: True,
        CONF_NOTIFY_ISSUES: True,
        CONF_NOTIFY_REMINDER: True,
        CONF_NOTIFY_CHANNEL: "dingo_home_guard",
        CONF_ALARM_SCRIPT: None,
        CONF_REPEAT_SECONDS: 30,
        CONF_MAX_MINUTES: 0,
        CONF_RESET_SPEAKERS: [],
        CONF_RESET_VOLUME: 30,
        CONF_SPEAKERS: [],
        CONF_SPEAKER_VOLUME: 80,
        CONF_SOUND: "",
        CONF_SOUND_SECONDS: 8,
        CONF_TTS_ENTITY: None,
        CONF_CAMERA_PANELS: [],
        CONF_CAMERA_CODE: "",
        CONF_CAM_HOME: "armed_home",
        CONF_CAM_AWAY: "armed_away",
        CONF_CAM_NIGHT: "armed_home",
        CONF_CAM_OFF: "disarmed",
        CONF_MODE_SCRIPT: None,
    }


# --- Zustände der Geräte ------------------------------------------------------
# Was als "offen" gilt. Alles andere (außer unbekannt) gilt als "zu".
OPEN_STATES = {"on", "unlocked", "open", "opening", "unlocking", "jammed"}
UNKNOWN_STATES = {"unavailable", "unknown", "none", ""}
LOCKED_STATE = "locked"
BATTERY_LOW = 15  # Prozent: ab hier gilt eine Batterie als schwach
BATTERY_OK = 25  # Prozent: ab hier gilt sie als gewechselt

# --- Dienste ------------------------------------------------------------------
SERVICE_PAUSE = "pause"
SERVICE_RESUME = "resume"
SERVICE_CANCEL = "cancel"
SERVICE_LIGHTS_OFF = "lights_off"

# --- Benachrichtigungen ------------------------------------------------------
NOTIFY_ID_REJECTED = f"{DOMAIN}_rejected"
NOTIFY_ID_ALARM = f"{DOMAIN}_alarm"
PUSH_TAG = DOMAIN
PUSH_TAG_MODE = f"{DOMAIN}_mode"  # eigener Tag: überschreibt nie eine Alarm-Meldung
PUSH_TAG_OUTAGE = f"{DOMAIN}_outage"
PUSH_TAG_BATTERY = f"{DOMAIN}_battery"
PUSH_TAG_REMINDER = f"{DOMAIN}_reminder"
# Knöpfe in den Nachrichten: Die Handy-App meldet sie mit diesem Ereignis zurück.
EVENT_PUSH_ACTION = "mobile_app_notification_action"
ACTION_STOP = "DINGO_HOME_GUARD_STOP"
ACTION_ARM_AWAY = "DINGO_HOME_GUARD_ARM_AWAY"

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
        "push_title": "🚨 Einbruch-Alarm",
        "push_message": "{name} wurde geöffnet ({mode})",
        "push_tts": "Achtung Einbruchalarm! {name} wurde geöffnet!",
        "push_end_title": "✅ Alarm beendet",
        "push_end_message": "Der Alarm wurde ausgeschaltet.",
        "mode_title": "Alarmanlage: {mode}",
        "mode_text_armed_away": "Die Überwachung ist aktiv.",
        "mode_text_armed_night": "Die Nachtüberwachung ist aktiv.",
        "mode_text_armed_home": "Türen und Fenster werden nicht überwacht.",
        "mode_text_disarmed": "Die Alarmanlage ist ausgeschaltet.",
        "mode_still_open": "Noch offen: {items}",
        "mode_down": "⚠️ Sensor ausgefallen, wird nicht überwacht: {items}",
        "mode_channel": "Alarmanlage Status",
        "notice_channel": "Alarmanlage Hinweise",
        "sensor_down": "Sensor ausgefallen, wird nicht überwacht: {items}",
        "outage_title": "⚠️ Sensor ausgefallen",
        "outage_message": "Nicht erreichbar und nicht überwacht: {items}",
        "battery_title": "🪫 Batterie schwach",
        "battery_message": "Bitte bald wechseln: {items}",
        "reminder_title": "Alle sind unterwegs",
        "reminder_message": "Die Alarmanlage steht noch auf Home.",
        "action_stop": "Alarm ausschalten",
        "action_arm_away": "Abwesend einschalten",
        "code_wrong": "Falscher Code. Der Alarm läuft weiter.",
        "mode_armed_away": "Abwesend",
        "mode_armed_night": "Nacht",
        "mode_armed_home": "Home",
        "mode_disarmed": "Aus",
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
        "push_title": "🚨 Burglary alarm",
        "push_message": "{name} was opened ({mode})",
        "push_tts": "Attention, burglary alarm! {name} was opened!",
        "push_end_title": "✅ Alarm ended",
        "push_end_message": "The alarm was turned off.",
        "mode_title": "Alarm system: {mode}",
        "mode_text_armed_away": "Monitoring is active.",
        "mode_text_armed_night": "Night monitoring is active.",
        "mode_text_armed_home": "Doors and windows are not monitored.",
        "mode_text_disarmed": "The alarm system is off.",
        "mode_still_open": "Still open: {items}",
        "mode_down": "⚠️ Sensor failed, not monitored: {items}",
        "mode_channel": "Alarm system status",
        "notice_channel": "Alarm system notices",
        "sensor_down": "Sensor failed, not monitored: {items}",
        "outage_title": "⚠️ Sensor failed",
        "outage_message": "Unavailable and not monitored: {items}",
        "battery_title": "🪫 Battery low",
        "battery_message": "Please replace soon: {items}",
        "reminder_title": "Everyone is out",
        "reminder_message": "The alarm system is still set to Home.",
        "action_stop": "Turn off alarm",
        "action_arm_away": "Arm Away",
        "code_wrong": "Wrong code. The alarm keeps running.",
        "mode_armed_away": "Away",
        "mode_armed_night": "Night",
        "mode_armed_home": "Home",
        "mode_disarmed": "Off",
    },
}


def text(language: str | None, key: str, **kwargs: Any) -> str:
    """Text in der passenden Sprache (Deutsch, sonst Englisch)."""
    lang = "de" if (language or "").lower().startswith("de") else "en"
    return MESSAGES[lang][key].format(**kwargs)
