"""Alarmierung: Lichter, Push-Nachrichten und eigenes Skript."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.core import HomeAssistant
from homeassistant.helpers.network import NoURLAvailableError, get_url

from .const import (
    ACTION_ARM_AWAY,
    ACTION_STOP,
    CONF_ALARM_SCRIPT,
    CONF_CODE,
    CONF_RESET_SPEAKERS,
    CONF_RESET_VOLUME,
    CAM_SERVICE,
    CONF_CAM_AWAY,
    CONF_CAM_HOME,
    CONF_CAM_NIGHT,
    CONF_CAM_OFF,
    CONF_CAMERA_CODE,
    CONF_CAMERA_PANELS,
    CONF_MODE_SCRIPT,
    CONF_LIGHTS,
    CONF_NOTIFY,
    CONF_NOTIFY_CHANNEL,
    CONF_NOTIFY_MODE,
    CONF_NOTIFY_NIGHT_HOME_ONLY,
    CONF_NOTIFY_TTS,
    CONF_SOUND,
    CONF_SOUND_SECONDS,
    CONF_SPEAKER_VOLUME,
    CONF_SPEAKERS,
    CONF_TTS_ENTITY,
    KEY_PERSON,
    KEY_SERVICE,
    NAME,
    NOTIFY_ID_ALARM,
    PUSH_TAG,
    PUSH_TAG_BATTERY,
    PUSH_TAG_MODE,
    PUSH_TAG_OUTAGE,
    PUSH_TAG_REMINDER,
    SIREN_URL,
    text,
)

_LOGGER = logging.getLogger(__name__)


class Alerter:
    """Führt die Alarm-Aktionen aus. Fehler einzelner Aktionen stoppen die anderen nicht."""

    def __init__(self, hass: HomeAssistant, opts: dict[str, Any]) -> None:
        self.hass = hass
        self.opts = opts
        self._volumes: dict[str, float] = {}
        self._speaker_task: asyncio.Task | None = None
        self._reset_task: asyncio.Task | None = None

    def _t(self, key: str, **kwargs: Any) -> str:
        return text(self.hass.config.language, key, **kwargs)

    async def _call(self, domain: str, service: str, data: dict[str, Any]) -> None:
        try:
            await self.hass.services.async_call(domain, service, data, blocking=False)
        except Exception as err:  # noqa: BLE001 - eine fehlerhafte Aktion darf den Alarm nicht stoppen
            _LOGGER.warning("Alarm-Aktion %s.%s fehlgeschlagen: %s", domain, service, err)

    def _targets(self, mode: str) -> list[str]:
        """Notify-Dienste, die benachrichtigt werden (nachts optional nur Anwesende)."""
        home_only = mode == "armed_night" and self.opts.get(CONF_NOTIFY_NIGHT_HOME_ONLY, True)
        out: list[str] = []
        for item in self.opts.get(CONF_NOTIFY, []):
            service = item.get(KEY_SERVICE)
            if not service:
                continue
            person = item.get(KEY_PERSON)
            if home_only and person:
                st = self.hass.states.get(person)
                if st is None or st.state != "home":
                    continue
            out.append(service)
        return out

    def _all_targets(self) -> list[str]:
        return [i[KEY_SERVICE] for i in self.opts.get(CONF_NOTIFY) or [] if i.get(KEY_SERVICE)]

    async def _push(self, targets: list[str], payload: dict[str, Any]) -> None:
        for target in targets:
            domain, _, service = target.partition(".")
            if not service:
                domain, service = "notify", target
            await self._call(domain, service, payload)

    def _stop_actions(self) -> list[dict[str, Any]]:
        """Knopf zum Ausschalten. Handy muss entsperrt sein, mit Code fragt die App danach."""
        action: dict[str, Any] = {
            "action": ACTION_STOP,
            "title": self._t("action_stop"),
            "authenticationRequired": True,
            "destructive": True,
        }
        if self.opts.get(CONF_CODE):
            action["behavior"] = "textInput"
        return [action]

    # ------------------------------------------------------------ Lautsprecher
    def _sound_url(self) -> str:
        """Eigene Tondatei oder eingebauter Ton, als Adresse, die Lautsprecher abrufen können."""
        sound = str(self.opts.get(CONF_SOUND) or "").strip() or SIREN_URL
        if sound.startswith(("http://", "https://", "media-source://")):
            return sound
        if not sound.startswith("/"):
            sound = "/" + sound
        try:
            base = get_url(self.hass, prefer_external=False, allow_cloud=False)
        except NoURLAvailableError:
            return sound
        return base.rstrip("/") + sound

    def _save_volumes(self) -> None:
        self._volumes = {}
        for ent in self.opts.get(CONF_SPEAKERS) or []:
            st = self.hass.states.get(ent)
            vol = st.attributes.get("volume_level") if st else None
            if isinstance(vol, (int, float)):
                self._volumes[ent] = float(vol)

    async def _speaker_round(self, source: str) -> None:
        speakers = list(self.opts.get(CONF_SPEAKERS) or [])
        volume = max(0, min(100, int(self.opts.get(CONF_SPEAKER_VOLUME, 80)))) / 100
        await self._call("media_player", "volume_set", {"entity_id": speakers, "volume_level": volume})
        await self._call(
            "media_player",
            "play_media",
            {"entity_id": speakers, "media_content_id": self._sound_url(), "media_content_type": "music"},
        )
        tts = self.opts.get(CONF_TTS_ENTITY)
        if tts:
            await asyncio.sleep(max(0, int(self.opts.get(CONF_SOUND_SECONDS, 8))))
            await self._call(
                "tts",
                "speak",
                {
                    "entity_id": tts,
                    "media_player_entity_id": speakers,
                    "message": self._t("push_tts", name=source),
                    "cache": True,
                },
            )

    def _start_speakers(self, source: str) -> None:
        if not self.opts.get(CONF_SPEAKERS):
            return
        if self._speaker_task and not self._speaker_task.done():
            return  # vorige Runde läuft noch
        self._speaker_task = self.hass.async_create_background_task(
            self._speaker_round(source), "dingo_home_guard_speakers"
        )

    async def _stop_speakers(self) -> None:
        if self._speaker_task and not self._speaker_task.done():
            self._speaker_task.cancel()
        self._speaker_task = None
        speakers = list(self.opts.get(CONF_SPEAKERS) or [])
        if not speakers:
            return
        await self._call("media_player", "media_stop", {"entity_id": speakers})
        for ent, vol in self._volumes.items():
            await self._call("media_player", "volume_set", {"entity_id": ent, "volume_level": vol})
        self._volumes = {}

    # ------------------------------------------------------------------ Start
    async def async_start(self, mode: str, source: str, entity: str | None) -> None:
        """Einmalig beim Auslösen: Lichter an und Dauer-Hinweis in HA."""
        if self._reset_task and not self._reset_task.done():
            self._reset_task.cancel()  # neuer Alarm: nicht leiser stellen
        self._reset_task = None
        self._save_volumes()
        lights = self.opts.get(CONF_LIGHTS) or []
        if lights:
            await self._call("homeassistant", "turn_on", {"entity_id": lights})
        persistent_notification.async_create(
            self.hass,
            self._t("push_message", name=source, mode=self._t(f"mode_{mode}")),
            title=f"{NAME}: {self._t('push_title')}",
            notification_id=NOTIFY_ID_ALARM,
        )

    # ------------------------------------------------------------------ Runde
    async def async_round(self, mode: str, source: str, entity: str | None, round_no: int) -> None:
        """Eine Runde: Push an alle Ziele und eigenes Skript."""
        mode_name = self._t(f"mode_{mode}")
        title = self._t("push_title")
        message = self._t("push_message", name=source, mode=mode_name)
        channel = str(self.opts.get(CONF_NOTIFY_CHANNEL) or "dingo_home_guard")
        tts = bool(self.opts.get(CONF_NOTIFY_TTS))

        for target in self._targets(mode):
            domain, _, service = target.partition(".")
            if not service:
                domain, service = "notify", target
            if tts:
                await self._call(
                    domain,
                    service,
                    {
                        "message": "TTS",
                        "data": {
                            "tts_text": self._t("push_tts", name=source),
                            "media_stream": "alarm_stream",
                            "priority": "high",
                            "ttl": 0,
                            "importance": "high",
                        },
                    },
                )
            await self._call(
                domain,
                service,
                {
                    "title": title,
                    "message": message,
                    "data": {
                        "tag": PUSH_TAG,
                        "priority": "high",
                        "ttl": 0,
                        "importance": "high",
                        "channel": channel,
                        "push": {"interruption-level": "critical"},
                        "actions": self._stop_actions(),
                    },
                },
            )

        self._start_speakers(source)

        script = self.opts.get(CONF_ALARM_SCRIPT)
        if script:
            await self._call(
                "script",
                "turn_on",
                {
                    "entity_id": script,
                    "variables": {
                        "mode": mode,
                        "mode_name": mode_name,
                        "trigger_source": source,
                        "trigger_entity": entity,
                        "message": message,
                        "round": round_no,
                    },
                },
            )

    # ------------------------------------------------------------------- Ende
    async def async_end(self, mode: str) -> None:
        """Alarm aus: Meldung auf den Handys ersetzen, Dauer-Hinweis entfernen. Lichter bleiben an."""
        persistent_notification.async_dismiss(self.hass, NOTIFY_ID_ALARM)
        await self._stop_speakers()
        for target in self._targets(mode):
            domain, _, service = target.partition(".")
            if not service:
                domain, service = "notify", target
            await self._call(
                domain,
                service,
                {
                    "title": self._t("push_end_title"),
                    "message": self._t("push_end_message"),
                    "data": {"tag": PUSH_TAG},
                },
            )
        if self.opts.get(CONF_RESET_SPEAKERS):
            self._reset_task = self.hass.async_create_background_task(
                self._reset_volume(), "dingo_home_guard_reset_volume"
            )

    async def _reset_volume(self) -> None:
        """Lautsprecher nach dem Alarm auf eine feste Lautstärke stellen.

        Wartet, bis das Alarm-Skript fertig ist (es kann selbst noch an der Lautstärke drehen).
        Nötig für Geräte wie Alexa, die ihre alte Lautstärke nicht verlässlich melden.
        """
        script = self.opts.get(CONF_ALARM_SCRIPT)
        if script:
            for _ in range(90):  # höchstens 3 Minuten
                st = self.hass.states.get(script)
                if not st or st.state != "on":
                    break
                await asyncio.sleep(2)
        await asyncio.sleep(5)
        volume = max(0, min(100, int(self.opts.get(CONF_RESET_VOLUME, 30)))) / 100
        await self._call(
            "media_player",
            "volume_set",
            {"entity_id": list(self.opts.get(CONF_RESET_SPEAKERS) or []), "volume_level": volume},
        )

    # ------------------------------------------------------------ Moduswechsel
    async def async_notify_mode(self, mode: str, still_open: list[str], down: list[str]) -> None:
        """Lautlose Nachricht an alle Handys: Der Modus hat gewechselt."""
        if not self.opts.get(CONF_NOTIFY_MODE, True):
            return
        message = self._t(f"mode_text_{mode}")
        if still_open:
            message += " " + self._t("mode_still_open", items=", ".join(still_open))
        if down:
            message += " " + self._t("mode_down", items=", ".join(down))
        for item in self.opts.get(CONF_NOTIFY) or []:
            target = item.get(KEY_SERVICE)
            if not target:
                continue
            domain, _, service = target.partition(".")
            if not service:
                domain, service = "notify", target
            await self._call(
                domain,
                service,
                {
                    "title": self._t("mode_title", mode=self._t(f"mode_{mode}")),
                    "message": message,
                    "data": {
                        "tag": PUSH_TAG_MODE,
                        # Android: sofort zustellen, eigener Kanal ohne Ton
                        "priority": "high",
                        "ttl": 0,
                        "channel": self._t("mode_channel"),
                        "importance": "low",
                        # iPhone: ohne Ton
                        "push": {"sound": "none"},
                    },
                },
            )

    # ---------------------------------------------------------------- Hinweise
    async def _notice(
        self, targets: list[str], key: str, tag: str, message: str, extra: dict[str, Any] | None = None
    ) -> None:
        await self._push(
            targets,
            {
                "title": self._t(f"{key}_title"),
                "message": message,
                "data": {
                    "tag": tag,
                    "priority": "high",  # ohne ttl 0: kommt auch an, wenn das Handy kurz kein Netz hat
                    "channel": self._t("notice_channel"),
                    **(extra or {}),
                },
            },
        )

    async def async_outage(self, mode: str, names: list[str]) -> None:
        """Sensor ausgefallen, während die Anlage scharf ist."""
        message = self._t("outage_message", items=", ".join(names))
        await self._notice(self._targets(mode), "outage", PUSH_TAG_OUTAGE, message)

    async def async_battery(self, items: list[str]) -> None:
        """Schwache Batterie, lautlos an alle Handys."""
        message = self._t("battery_message", items=", ".join(items))
        silent = {
            "channel": self._t("mode_channel"),
            "importance": "low",
            "push": {"sound": "none"},
        }
        await self._notice(self._all_targets(), "battery", PUSH_TAG_BATTERY, message, silent)

    async def async_reminder(self) -> None:
        """Alle weg, Anlage steht noch auf Home."""
        action = {
            "action": ACTION_ARM_AWAY,
            "title": self._t("action_arm_away"),
            "authenticationRequired": True,
        }
        await self._notice(
            self._all_targets(),
            "reminder",
            PUSH_TAG_REMINDER,
            self._t("reminder_message"),
            {"actions": [action]},
        )

    async def async_clear_reminder(self) -> None:
        """Erinnerung von den Handys nehmen, sie stimmt nicht mehr."""
        await self._push(
            self._all_targets(), {"message": "clear_notification", "data": {"tag": PUSH_TAG_REMINDER}}
        )

    async def async_away_failed(self, message: str) -> None:
        """Knopf in der Erinnerung gedrückt, aber Abwesend geht gerade nicht."""
        await self._notice(self._all_targets(), "away_blocked", PUSH_TAG_REMINDER, message)

    async def async_wrong_code(self, mode: str) -> None:
        """Falscher Code in der Alarm-Nachricht: Knopf wieder anbieten."""
        await self._push(
            self._targets(mode),
            {
                "title": self._t("push_title"),
                "message": self._t("code_wrong"),
                "data": {
                    "tag": PUSH_TAG,
                    "priority": "high",
                    "ttl": 0,
                    "importance": "high",
                    "channel": str(self.opts.get(CONF_NOTIFY_CHANNEL) or "dingo_home_guard"),
                    "actions": self._stop_actions(),
                },
            },
        )

    async def async_mode_changed(self, old_mode: str, new_mode: str) -> None:
        """Kamera-Anlagen mitschalten und optionales Skript starten."""
        target = {
            "armed_home": self.opts.get(CONF_CAM_HOME),
            "armed_away": self.opts.get(CONF_CAM_AWAY),
            "armed_night": self.opts.get(CONF_CAM_NIGHT),
            "disarmed": self.opts.get(CONF_CAM_OFF),
        }.get(new_mode)
        panels = list(self.opts.get(CONF_CAMERA_PANELS) or [])
        if panels and target in CAM_SERVICE:
            data: dict[str, Any] = {"entity_id": panels}
            code = str(self.opts.get(CONF_CAMERA_CODE) or "")
            if code:
                data["code"] = code
            await self._call("alarm_control_panel", CAM_SERVICE[target], data)

        script = self.opts.get(CONF_MODE_SCRIPT)
        if script:
            await self._call(
                "script",
                "turn_on",
                {
                    "entity_id": script,
                    "variables": {
                        "old_mode": old_mode,
                        "new_mode": new_mode,
                        "old_mode_name": self._t(f"mode_{old_mode}"),
                        "new_mode_name": self._t(f"mode_{new_mode}"),
                    },
                },
            )
