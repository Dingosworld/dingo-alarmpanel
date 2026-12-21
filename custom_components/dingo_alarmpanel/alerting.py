"""Alarmierung: Lichter, Push-Nachrichten und eigenes Skript."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.core import HomeAssistant

from .const import (
    CONF_ALARM_SCRIPT,
    CONF_LIGHTS,
    CONF_NOTIFY,
    CONF_NOTIFY_CHANNEL,
    CONF_NOTIFY_NIGHT_HOME_ONLY,
    CONF_NOTIFY_TTS,
    KEY_PERSON,
    KEY_SERVICE,
    NAME,
    NOTIFY_ID_ALARM,
    PUSH_TAG,
    text,
)

_LOGGER = logging.getLogger(__name__)


class Alerter:
    """Führt die Alarm-Aktionen aus. Fehler einzelner Aktionen stoppen die anderen nicht."""

    def __init__(self, hass: HomeAssistant, opts: dict[str, Any]) -> None:
        self.hass = hass
        self.opts = opts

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

    # ------------------------------------------------------------------ Start
    async def async_start(self, mode: str, source: str, entity: str | None) -> None:
        """Einmalig beim Auslösen: Lichter an und Dauer-Hinweis in HA."""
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
        channel = str(self.opts.get(CONF_NOTIFY_CHANNEL) or "dingo_alarm")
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
                    },
                },
            )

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
