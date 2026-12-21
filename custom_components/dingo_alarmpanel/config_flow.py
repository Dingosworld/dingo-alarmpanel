"""Einrichtung und Backend-Menüs für Dingo Alarmpanel."""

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


class DingoAlarmpanelConfigFlow(ConfigFlow, domain=DOMAIN):
    """Erste Einrichtung: nur bestätigen, alles Weitere im Backend-Menü."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title=NAME, data={}, options=default_options())
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return DingoAlarmpanelOptionsFlow()


class DingoAlarmpanelOptionsFlow(OptionsFlow):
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
            menu_options=["sensors", "locks", "general", "night", "save"],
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
