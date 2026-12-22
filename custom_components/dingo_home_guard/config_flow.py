"""Einrichtung und Backend-Menüs für Dingo Home Guard."""

from __future__ import annotations

import copy
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
    TimeSelector,
)

from .const import (
    CAM_CHOICES,
    CONF_CAM_AWAY,
    CONF_CAM_HOME,
    CONF_CAM_NIGHT,
    CONF_CAM_OFF,
    CONF_CAMERA_CODE,
    CONF_CAMERA_PANELS,
    CONF_MODE_SCRIPT,
    CONF_SOUND,
    CONF_SOUND_SECONDS,
    CONF_SPEAKER_VOLUME,
    CONF_SPEAKERS,
    CONF_TTS_ENTITY,
    CONF_ALARM_SCRIPT,
    CONF_RESET_SPEAKERS,
    CONF_RESET_VOLUME,
    CONF_LIGHTS,
    CONF_MAX_MINUTES,
    CONF_NOTIFY,
    CONF_NOTIFY_CHANNEL,
    CONF_NOTIFY_ISSUES,
    CONF_NOTIFY_REMINDER,
    CONF_NOTIFY_MODE,
    CONF_NOTIFY_NIGHT_HOME_ONLY,
    CONF_NOTIFY_TTS,
    CONF_REPEAT_SECONDS,
    KEY_PERSON,
    KEY_SERVICE,
    CONF_CODE,
    CONF_ENTRY_DELAY_AWAY,
    CONF_ENTRY_DELAY_NIGHT,
    CONF_EXIT_DELAY,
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
    KEY_AWAY,
    KEY_ENTITY,
    KEY_MUST_LOCK,
    KEY_NIGHT,
    NAME,
    default_options,
)

# Welche Geräte-Arten es gibt und welche Häkchen sie haben
KINDS: dict[str, dict[str, Any]] = {
    "sensors": {"conf": CONF_SENSORS, "domain": ["binary_sensor"], "flags": [KEY_AWAY, KEY_NIGHT]},
    "locks": {"conf": CONF_LOCKS, "domain": ["lock"], "flags": [KEY_AWAY, KEY_NIGHT, KEY_MUST_LOCK]},
}
DEFAULT_FLAGS = {KEY_AWAY: True, KEY_NIGHT: False, KEY_MUST_LOCK: False}


def _seconds(max_value: int) -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(min=0, max=max_value, step=1, unit_of_measurement="s", mode=NumberSelectorMode.BOX)
    )


GENERAL_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_CODE): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
        vol.Required(CONF_EXIT_DELAY): _seconds(600),
        vol.Required(CONF_ENTRY_DELAY_AWAY): _seconds(600),
        vol.Required(CONF_ENTRY_DELAY_NIGHT): _seconds(600),
        vol.Required(CONF_PAUSE_MINUTES): NumberSelector(
            NumberSelectorConfig(min=1, max=240, step=1, unit_of_measurement="min", mode=NumberSelectorMode.BOX)
        ),
    }
)

NIGHT_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_NIGHT_MANUAL_ONLY): BooleanSelector(),
        vol.Optional(CONF_NIGHT_END_TIME): TimeSelector(),
        vol.Optional(CONF_NIGHT_END_ENTITY): EntitySelector(),
        vol.Optional(CONF_NIGHT_END_STATE): TextSelector(),
        vol.Optional(CONF_NIGHT_WINDOW_START): TimeSelector(),
        vol.Optional(CONF_NIGHT_WINDOW_END): TimeSelector(),
    }
)


class DingoHomeGuardConfigFlow(ConfigFlow, domain=DOMAIN):
    """Erste Einrichtung: nur bestätigen, alles Weitere im Backend-Menü."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title=NAME, data={}, options=default_options())
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return DingoHomeGuardOptionsFlow()


class DingoHomeGuardOptionsFlow(OptionsFlow):
    """Backend: Menü mit Sensoren, Schlössern, Allgemein und Nacht."""

    def __init__(self) -> None:
        self._opts: dict[str, Any] | None = None

    @property
    def opts(self) -> dict[str, Any]:
        if self._opts is None:
            self._opts = {**default_options(), **copy.deepcopy(dict(self.config_entry.options))}
        return self._opts

    # ---------------------------------------------------------------- Hauptmenü
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(
            step_id="init",
            menu_options=["sensors", "locks", "lights", "speakers", "notify", "alarm", "camera", "general", "night", "save"],
        )

    async def async_step_save(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_create_entry(data=self.opts)

    # ------------------------------------------------------- Geräte (allgemein)
    def _items(self, kind: str) -> list[dict[str, Any]]:
        return self.opts[KINDS[kind]["conf"]]

    def _choices(self, kind: str) -> list[SelectOptionDict]:
        out: list[SelectOptionDict] = []
        for item in self._items(kind):
            eid = item[KEY_ENTITY]
            st = self.hass.states.get(eid)
            label = f"{st.name} ({eid})" if st else eid
            out.append(SelectOptionDict(value=eid, label=label))
        return sorted(out, key=lambda o: o["label"].lower())

    def _menu(self, kind: str) -> ConfigFlowResult:
        options = [f"{kind}_add"]
        if self._items(kind):
            options += [f"{kind}_edit", f"{kind}_remove"]
        options.append("init")
        return self.async_show_menu(
            step_id=kind,
            menu_options=options,
            description_placeholders={"count": str(len(self._items(kind)))},
        )

    async def _add(self, kind: str, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        existing = [i[KEY_ENTITY] for i in self._items(kind)]
        if user_input is not None:
            for eid in user_input.get("entities", []):
                if eid not in existing:
                    item = {KEY_ENTITY: eid}
                    item.update({f: DEFAULT_FLAGS[f] for f in KINDS[kind]["flags"]})
                    self._items(kind).append(item)
            return await self._edit(kind, None)
        schema = vol.Schema(
            {
                vol.Required("entities"): EntitySelector(
                    EntitySelectorConfig(
                        domain=KINDS[kind]["domain"], multiple=True, exclude_entities=existing
                    )
                )
            }
        )
        return self.async_show_form(step_id=f"{kind}_add", data_schema=schema)

    async def _edit(self, kind: str, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        flags = KINDS[kind]["flags"]
        if user_input is not None:
            for item in self._items(kind):
                for flag in flags:
                    item[flag] = item[KEY_ENTITY] in user_input.get(flag, [])
            return self._menu(kind)
        choices = self._choices(kind)
        schema = vol.Schema(
            {
                vol.Optional(flag): SelectSelector(
                    SelectSelectorConfig(options=choices, multiple=True, mode=SelectSelectorMode.LIST)
                )
                for flag in flags
            }
        )
        current = {flag: [i[KEY_ENTITY] for i in self._items(kind) if i.get(flag)] for flag in flags}
        return self.async_show_form(
            step_id=f"{kind}_edit",
            data_schema=self.add_suggested_values_to_schema(schema, current),
        )

    async def _remove(self, kind: str, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        if user_input is not None:
            gone = set(user_input.get("entities", []))
            self.opts[KINDS[kind]["conf"]] = [i for i in self._items(kind) if i[KEY_ENTITY] not in gone]
            return self._menu(kind)
        schema = vol.Schema(
            {
                vol.Optional("entities"): SelectSelector(
                    SelectSelectorConfig(options=self._choices(kind), multiple=True, mode=SelectSelectorMode.LIST)
                )
            }
        )
        return self.async_show_form(step_id=f"{kind}_remove", data_schema=schema)

    # --------------------------------------------------------------- Sensoren
    async def async_step_sensors(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self._menu("sensors")

    async def async_step_sensors_add(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._add("sensors", user_input)

    async def async_step_sensors_edit(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._edit("sensors", user_input)

    async def async_step_sensors_remove(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._remove("sensors", user_input)

    # -------------------------------------------------------------- Schlösser
    async def async_step_locks(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self._menu("locks")

    async def async_step_locks_add(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._add("locks", user_input)

    async def async_step_locks_edit(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._edit("locks", user_input)

    async def async_step_locks_remove(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return await self._remove("locks", user_input)

    # --------------------------------------------------------------- Allgemein
    async def async_step_general(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self.opts[CONF_CODE] = str(user_input.get(CONF_CODE) or "").strip()
            for key in (CONF_EXIT_DELAY, CONF_ENTRY_DELAY_AWAY, CONF_ENTRY_DELAY_NIGHT, CONF_PAUSE_MINUTES):
                self.opts[key] = int(user_input[key])
            return await self.async_step_init()
        return self.async_show_form(
            step_id="general",
            data_schema=self.add_suggested_values_to_schema(GENERAL_SCHEMA, self.opts),
        )

    # ------------------------------------------------------------------- Nacht
    async def async_step_night(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            start = user_input.get(CONF_NIGHT_WINDOW_START)
            end = user_input.get(CONF_NIGHT_WINDOW_END)
            if bool(start) != bool(end):
                errors["base"] = "window_incomplete"
            if user_input.get(CONF_NIGHT_END_ENTITY) and not str(user_input.get(CONF_NIGHT_END_STATE) or "").strip():
                errors[CONF_NIGHT_END_STATE] = "state_missing"
            if not errors:
                self.opts[CONF_NIGHT_MANUAL_ONLY] = bool(user_input.get(CONF_NIGHT_MANUAL_ONLY))
                self.opts[CONF_NIGHT_END_TIME] = user_input.get(CONF_NIGHT_END_TIME) or None
                self.opts[CONF_NIGHT_END_ENTITY] = user_input.get(CONF_NIGHT_END_ENTITY) or None
                self.opts[CONF_NIGHT_END_STATE] = str(user_input.get(CONF_NIGHT_END_STATE) or "").strip()
                self.opts[CONF_NIGHT_WINDOW_START] = start or None
                self.opts[CONF_NIGHT_WINDOW_END] = end or None
                return await self.async_step_init()
        values = user_input or {k: v for k, v in self.opts.items() if v not in (None, "")}
        return self.async_show_form(
            step_id="night",
            data_schema=self.add_suggested_values_to_schema(NIGHT_SCHEMA, values),
            errors=errors,
        )

    # ----------------------------------------------------------------- Lichter
    async def async_step_lights(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self.opts[CONF_LIGHTS] = list(user_input.get(CONF_LIGHTS, []))
            return await self.async_step_init()
        schema = vol.Schema(
            {
                vol.Optional(CONF_LIGHTS): EntitySelector(
                    EntitySelectorConfig(domain=["light", "switch"], multiple=True)
                )
            }
        )
        return self.async_show_form(
            step_id="lights",
            data_schema=self.add_suggested_values_to_schema(schema, {CONF_LIGHTS: self.opts.get(CONF_LIGHTS, [])}),
        )

    # ------------------------------------------------------------------- Handys
    def _notify_choices(self) -> list[SelectOptionDict]:
        out: list[SelectOptionDict] = []
        for item in self.opts.get(CONF_NOTIFY, []):
            person = item.get(KEY_PERSON)
            pst = self.hass.states.get(person) if person else None
            label = item[KEY_SERVICE] + (f" → {pst.name if pst else person}" if person else "")
            out.append(SelectOptionDict(value=item[KEY_SERVICE], label=label))
        return out

    async def async_step_notify(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        options = ["notify_add"]
        if self.opts.get(CONF_NOTIFY):
            options.append("notify_remove")
        options.append("init")
        listing = "\n".join(f"- {c['label']}" for c in self._notify_choices()) or "-"
        return self.async_show_menu(
            step_id="notify",
            menu_options=options,
            description_placeholders={"count": str(len(self.opts.get(CONF_NOTIFY, []))), "list": listing},
        )

    async def async_step_notify_add(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            service = str(user_input[KEY_SERVICE]).strip()
            if "." not in service:
                service = f"notify.{service}"
            items = [i for i in self.opts.get(CONF_NOTIFY, []) if i[KEY_SERVICE] != service]
            items.append({KEY_SERVICE: service, KEY_PERSON: user_input.get(KEY_PERSON) or None})
            self.opts[CONF_NOTIFY] = items
            return await self.async_step_notify()
        services = sorted(
            f"notify.{name}"
            for name in self.hass.services.async_services_for_domain("notify")
            if name not in ("send_message", "persistent_notification")
        )
        schema = vol.Schema(
            {
                vol.Required(KEY_SERVICE): SelectSelector(
                    SelectSelectorConfig(options=services, custom_value=True, mode=SelectSelectorMode.DROPDOWN)
                ),
                vol.Optional(KEY_PERSON): EntitySelector(EntitySelectorConfig(domain="person")),
            }
        )
        return self.async_show_form(step_id="notify_add", data_schema=schema)

    async def async_step_notify_remove(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            gone = set(user_input.get("entities", []))
            self.opts[CONF_NOTIFY] = [i for i in self.opts.get(CONF_NOTIFY, []) if i[KEY_SERVICE] not in gone]
            return await self.async_step_notify()
        schema = vol.Schema(
            {
                vol.Optional("entities"): SelectSelector(
                    SelectSelectorConfig(options=self._notify_choices(), multiple=True, mode=SelectSelectorMode.LIST)
                )
            }
        )
        return self.async_show_form(step_id="notify_remove", data_schema=schema)

    # -------------------------------------------------------------- Alarmierung
    async def async_step_alarm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self.opts[CONF_ALARM_SCRIPT] = user_input.get(CONF_ALARM_SCRIPT) or None
            self.opts[CONF_REPEAT_SECONDS] = int(user_input[CONF_REPEAT_SECONDS])
            self.opts[CONF_MAX_MINUTES] = int(user_input[CONF_MAX_MINUTES])
            self.opts[CONF_RESET_SPEAKERS] = list(user_input.get(CONF_RESET_SPEAKERS, []))
            self.opts[CONF_RESET_VOLUME] = int(user_input[CONF_RESET_VOLUME])
            self.opts[CONF_NOTIFY_NIGHT_HOME_ONLY] = bool(user_input.get(CONF_NOTIFY_NIGHT_HOME_ONLY))
            self.opts[CONF_NOTIFY_TTS] = bool(user_input.get(CONF_NOTIFY_TTS))
            self.opts[CONF_NOTIFY_MODE] = bool(user_input.get(CONF_NOTIFY_MODE))
            self.opts[CONF_NOTIFY_ISSUES] = bool(user_input.get(CONF_NOTIFY_ISSUES))
            self.opts[CONF_NOTIFY_REMINDER] = bool(user_input.get(CONF_NOTIFY_REMINDER))
            self.opts[CONF_NOTIFY_CHANNEL] = str(user_input.get(CONF_NOTIFY_CHANNEL) or "dingo_home_guard").strip()
            return await self.async_step_init()
        schema = vol.Schema(
            {
                vol.Optional(CONF_ALARM_SCRIPT): EntitySelector(EntitySelectorConfig(domain="script")),
                vol.Required(CONF_REPEAT_SECONDS): _seconds(3600),
                vol.Required(CONF_MAX_MINUTES): NumberSelector(
                    NumberSelectorConfig(min=0, max=240, step=1, unit_of_measurement="min", mode=NumberSelectorMode.BOX)
                ),
                vol.Required(CONF_NOTIFY_NIGHT_HOME_ONLY): BooleanSelector(),
                vol.Required(CONF_NOTIFY_TTS): BooleanSelector(),
                vol.Required(CONF_NOTIFY_REMINDER): BooleanSelector(),
                vol.Required(CONF_NOTIFY_ISSUES): BooleanSelector(),
                vol.Required(CONF_NOTIFY_MODE): BooleanSelector(),
                vol.Required(CONF_NOTIFY_CHANNEL): TextSelector(),
                vol.Optional(CONF_RESET_SPEAKERS): EntitySelector(
                    EntitySelectorConfig(domain="media_player", multiple=True)
                ),
                vol.Required(CONF_RESET_VOLUME): NumberSelector(
                    NumberSelectorConfig(min=0, max=100, step=5, unit_of_measurement="%", mode=NumberSelectorMode.SLIDER)
                ),
            }
        )
        values = {k: v for k, v in self.opts.items() if v not in (None, "")}
        return self.async_show_form(
            step_id="alarm",
            data_schema=self.add_suggested_values_to_schema(schema, values),
        )

    # ------------------------------------------------------------- Lautsprecher
    async def async_step_speakers(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self.opts[CONF_SPEAKERS] = list(user_input.get(CONF_SPEAKERS, []))
            self.opts[CONF_SPEAKER_VOLUME] = int(user_input[CONF_SPEAKER_VOLUME])
            self.opts[CONF_SOUND] = str(user_input.get(CONF_SOUND) or "").strip()
            self.opts[CONF_SOUND_SECONDS] = int(user_input[CONF_SOUND_SECONDS])
            self.opts[CONF_TTS_ENTITY] = user_input.get(CONF_TTS_ENTITY) or None
            return await self.async_step_init()
        schema = vol.Schema(
            {
                vol.Optional(CONF_SPEAKERS): EntitySelector(
                    EntitySelectorConfig(domain="media_player", multiple=True)
                ),
                vol.Required(CONF_SPEAKER_VOLUME): NumberSelector(
                    NumberSelectorConfig(min=0, max=100, step=5, unit_of_measurement="%", mode=NumberSelectorMode.SLIDER)
                ),
                vol.Optional(CONF_SOUND): TextSelector(),
                vol.Required(CONF_SOUND_SECONDS): _seconds(120),
                vol.Optional(CONF_TTS_ENTITY): EntitySelector(EntitySelectorConfig(domain="tts")),
            }
        )
        values = {k: v for k, v in self.opts.items() if v not in (None, "")}
        return self.async_show_form(
            step_id="speakers",
            data_schema=self.add_suggested_values_to_schema(schema, values),
        )

    # ------------------------------------------ Kameraüberwachung / Moduswechsel
    async def async_step_camera(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self.opts[CONF_CAMERA_PANELS] = list(user_input.get(CONF_CAMERA_PANELS, []))
            for key in (CONF_CAM_HOME, CONF_CAM_AWAY, CONF_CAM_NIGHT, CONF_CAM_OFF):
                self.opts[key] = user_input.get(key) or "none"
            self.opts[CONF_CAMERA_CODE] = str(user_input.get(CONF_CAMERA_CODE) or "").strip()
            self.opts[CONF_MODE_SCRIPT] = user_input.get(CONF_MODE_SCRIPT) or None
            return await self.async_step_init()
        own = [
            st.entity_id
            for st in self.hass.states.async_all("alarm_control_panel")
            if st.entity_id.startswith("alarm_control_panel.dingo_home_guard")
        ]
        choice = SelectSelector(
            SelectSelectorConfig(options=CAM_CHOICES, mode=SelectSelectorMode.DROPDOWN, translation_key="camera_mode")
        )
        schema = vol.Schema(
            {
                vol.Optional(CONF_CAMERA_PANELS): EntitySelector(
                    EntitySelectorConfig(domain="alarm_control_panel", multiple=True, exclude_entities=own)
                ),
                vol.Required(CONF_CAM_HOME): choice,
                vol.Required(CONF_CAM_AWAY): choice,
                vol.Required(CONF_CAM_NIGHT): choice,
                vol.Required(CONF_CAM_OFF): choice,
                vol.Optional(CONF_CAMERA_CODE): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
                vol.Optional(CONF_MODE_SCRIPT): EntitySelector(EntitySelectorConfig(domain="script")),
            }
        )
        values = {k: v for k, v in self.opts.items() if v not in (None, "")}
        return self.async_show_form(
            step_id="camera",
            data_schema=self.add_suggested_values_to_schema(schema, values),
        )
