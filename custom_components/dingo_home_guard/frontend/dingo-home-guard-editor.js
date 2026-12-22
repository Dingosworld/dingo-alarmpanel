/*
 * Dingo Home Guard: Editor im Bearbeitungsmodus der Karte.
 * Wird von der Karte erst geladen, wenn jemand sie bearbeitet.
 *
 * Aussehen        -> steht in der Karte (Speichern-Knopf des Dashboards)
 * Alarm-Einstellungen -> stehen in der Integration (eigener Speichern-Knopf hier)
 */

const COLORS = {
  color_home: "#7FD1AE",
  color_away: "#7FB8E6",
  color_night: "#A99BFF",
  color_off: "#E0795B",
  color_alarm: "#E5484D",
  color_gold: "#E8B04B",
};

const T = {
  de: {
    look: "Aussehen der Karte", look_info: "Überschrift, Logo, Farben",
    entity: "Alarmanlage", name: "Überschrift (leer = Sicherheit)", show_logo: "Logo im Kopf zeigen", bar_logo: "Logo zeigen",
    show_all_sensors: "Liste aller Sensoren anzeigen", show_history: "Alarm-Verlauf anzeigen", colors: "Farben", reset: "Zurücksetzen",
    color_home: "Home", color_away: "Abwesend", color_night: "Nacht", color_off: "Aus", color_alarm: "Alarm", color_gold: "Akzent",
    alarm_head: "Alarmanlage", alarm_note: "Gilt für die ganze Anlage, egal in welcher Karte du es änderst.",
    loading: "Einstellungen werden geladen …", retry: "Erneut versuchen",
    admin_only: "Die Alarm-Einstellungen können nur Administratoren ändern.",

    devices: "Sensoren und Schlösser", n_sensors: "{n} Sensoren", n_locks: "{n} Schlösser", one_sensor: "1 Sensor", one_lock: "1 Schloss",
    sensors: "Sensoren", locks: "Schlösser", away: "Abwesend", night: "Nacht", must_be_locked: "Muss zu sein",
    devices_help: "Haken setzen, wann ein Gerät überwacht wird.",
    must_help: "„Muss zu sein“: Abwesend geht nur, wenn das Schloss abgeschlossen ist.",
    add_sensor: "Sensor hinzufügen", add_lock: "Schloss hinzufügen", none_yet: "Noch nichts eingetragen.",
    remove: "Entfernen", missing: "nicht gefunden",

    phones: "Handys", n_phones: "{n} Handys", one_phone: "1 Handy",
    phones_help: "Mit einer Person bekommt das Handy nachts nur eine Nachricht, wenn sie zu Hause ist.",
    add_phone: "Handy hinzufügen", no_person: "Keine Person",
    notify_night_home_only: "Nachts nur an Personen, die zu Hause sind",
    notify_mode_change: "Lautlose Nachricht bei jedem Moduswechsel", notify_mode_change_h: "Bei Aus, Home, Nacht und Abwesend, an alle Handys.",
    notify_away_reminder: "Erinnerung, wenn alle weg sind und die Anlage auf Home steht", notify_away_reminder_h: "Kommt 5 Minuten, nachdem die letzte eingetragene Person gegangen ist, mit einem Knopf zum Einschalten.",
    notify_sensor_issues: "Warnung bei ausgefallenen Sensoren und schwachen Batterien", notify_sensor_issues_h: "Ausfälle nach 5 Minuten, wenn die Anlage scharf ist. Batterien ab 15 %.",
    notify_tts: "Laute Sprachansage auf dem Handy (Android)", notify_tts_h: "Auch im Lautlos-Modus.",
    notify_channel: "Android-Benachrichtigungskanal", notify_channel_h: "Ton und Wichtigkeit stellst du am Handy ein.",

    alarm: "Bei Alarm", alarm_info: "Lichter, Skript, Lautsprecher",
    lights: "Lichter, die angehen", lights_h: "Nach dem Alarm lassen sie sich auf der Karte mit einem Klick ausschalten.",
    alarm_script: "Skript bei Alarm (optional)", alarm_script_h: "Zum Beispiel für Alexa-Durchsagen.",
    repeat_seconds: "Wiederholen alle", repeat_seconds_h: "0 = nur einmal.",
    max_minutes: "Höchstdauer", max_minutes_h: "0 = bis zum Ausschalten.",
    reset_speakers: "Lautsprecher nach dem Alarm zurückstellen", reset_speakers_h: "Wichtig für Alexa, weil sie ihre alte Lautstärke nicht verlässlich meldet.",
    reset_volume: "Lautstärke nach dem Alarm",
    speakers_head: "Alarmton direkt abspielen", speakers_help: "Für Lautsprecher, die Töne abspielen können. Alexa kann das meist nicht, dafür das Skript nutzen.",
    speakers: "Lautsprecher", speaker_volume: "Lautstärke", sound: "Eigene Tondatei (optional)",
    sound_h: "Leer = eingebaute Sirene. Sonst z. B. /local/alarm.mp3.",
    sound_seconds: "Länge des Tons", tts_entity: "Sprachdienst für die Ansage (optional)",

    camera: "Kameras und Moduswechsel", camera_info: "Schalten automatisch mit", camera_none: "Keine Kamera-Anlage",
    camera_panels: "Kamera-Anlagen", camera_home: "Bei Home", camera_away: "Bei Abwesend", camera_night: "Bei Nacht", camera_off: "Bei Aus",
    camera_code: "Code der Kamera-Anlage (optional)", mode_script: "Skript beim Moduswechsel (optional)",
    cam_none: "Nicht ändern", cam_disarmed: "Aus", cam_armed_home: "Zuhause", cam_armed_away: "Abwesend", cam_armed_night: "Nacht",

    night_sec: "Nachtmodus", night_manual: "Endet nur per Schalter", night_auto: "Endet automatisch", night_never: "Kein automatisches Ende",
    night_help: "Nacht startet nur von Hand. Hier legst du fest, wann sie von selbst endet. Danach geht die Anlage auf Home.",
    night_manual_only: "Nur per Schalter beenden", night_manual_only_h: "Wenn an, gelten Uhrzeit und Gerät darunter nicht.",
    night_end_time: "Endet um", night_end_entity: "Endet, wenn dieses Gerät …", night_end_entity_h: "Zum Beispiel das Türschloss.",
    night_end_state: "… diesen Zustand hat", night_end_state_h: "Zum Beispiel unlocked (aufgeschlossen) oder on.",
    night_window_start: "Nur im Zeitfenster von", night_window_end: "bis",

    general: "Verzögerungen, Pause und Code", code_on: "Code eingestellt", code_off: "Kein Code",
    exit_delay: "Einschaltverzögerung Abwesend", exit_delay_h: "Erst danach wird Abwesend scharf.",
    entry_delay_away: "Alarmverzögerung Abwesend", entry_delay_away_h: "So lange kannst du nach dem Auslösen noch abbrechen.",
    entry_delay_night: "Alarmverzögerung Nacht", pause_minutes: "Dauer der Pause",
    code: "Code zum Ausschalten",
    code_new: "Neuen Code eingeben", code_first: "Leer = kein Code", code_remove: "Code entfernen", code_keep: "Doch behalten",
    code_set: "Ein Code ist eingestellt. Aus Sicherheitsgründen wird er nicht angezeigt.",
    code_changed: "Der neue Code gilt nach dem Speichern.", code_gone: "Der Code wird beim Speichern entfernt.",

    dirty: "Alarm-Einstellungen geändert, noch nicht gespeichert.",
    dirty_hint: "Der Speichern-Knopf des Dashboards speichert nur das Aussehen.",
    save: "Alarm-Einstellungen speichern", saving: "Speichert …", discard: "Verwerfen", saved: "Alarm-Einstellungen gespeichert.",
    err_conflict: "Die Einstellungen wurden inzwischen woanders geändert. Bitte verwerfen und neu eintragen.",
    err_busy: "Gerade läuft ein Countdown, eine Pause oder ein Alarm. Bitte erst beenden, dann speichern.",
    err_invalid: "Bitte prüfen: {f}", err_window_incomplete: "Zeitfenster: Bitte beide Zeiten ausfüllen oder beide leer lassen.",
    err_state_missing: "Nachtmodus: Bitte den Zustand des Geräts eintragen.",
    err_not_found: "Die Integration Dingo Home Guard ist nicht eingerichtet.",
    err_unknown_command: "Die Integration ist noch nicht auf dem neuen Stand. Bitte Home Assistant neu starten.",
    err_unauthorized: "Die Alarm-Einstellungen können nur Administratoren ändern.",
    err_other: "Das hat nicht geklappt: {f}",
  },
  en: {
    look: "Card appearance", look_info: "Title, logo, colours",
    entity: "Alarm system", name: "Title (empty = Security)", show_logo: "Show logo in the header", bar_logo: "Show logo",
    show_all_sensors: "Show list of all sensors", show_history: "Show alarm history", colors: "Colours", reset: "Reset",
    color_home: "Home", color_away: "Away", color_night: "Night", color_off: "Off", color_alarm: "Alarm", color_gold: "Accent",
    alarm_head: "Alarm system", alarm_note: "Applies to the whole system, no matter which card you change it in.",
    loading: "Loading settings …", retry: "Try again",
    admin_only: "Only administrators can change the alarm settings.",

    devices: "Sensors and locks", n_sensors: "{n} sensors", n_locks: "{n} locks", one_sensor: "1 sensor", one_lock: "1 lock",
    sensors: "Sensors", locks: "Locks", away: "Away", night: "Night", must_be_locked: "Must be locked",
    devices_help: "Tick when a device is monitored.",
    must_help: "“Must be locked”: Away only works when the lock is locked.",
    add_sensor: "Add sensor", add_lock: "Add lock", none_yet: "Nothing added yet.",
    remove: "Remove", missing: "not found",

    phones: "Phones", n_phones: "{n} phones", one_phone: "1 phone",
    phones_help: "With a person set, the phone is only notified at night when that person is home.",
    add_phone: "Add phone", no_person: "No person",
    notify_night_home_only: "At night only notify people who are home",
    notify_mode_change: "Silent message on every mode change", notify_mode_change_h: "For Off, Home, Night and Away, to all phones.",
    notify_away_reminder: "Reminder when everyone is out and the system is set to Home", notify_away_reminder_h: "Sent 5 minutes after the last listed person has left, with a button to arm.",
    notify_sensor_issues: "Warning for failed sensors and low batteries", notify_sensor_issues_h: "Failures after 5 minutes while armed. Batteries from 15 %.",
    notify_tts: "Loud voice message on the phone (Android)", notify_tts_h: "Even in silent mode.",
    notify_channel: "Android notification channel", notify_channel_h: "Set sound and importance on the phone.",

    alarm: "On alarm", alarm_info: "Lights, script, speakers",
    lights: "Lights to turn on", lights_h: "After the alarm you can turn them off with one click on the card.",
    alarm_script: "Script on alarm (optional)", alarm_script_h: "For example for Alexa announcements.",
    repeat_seconds: "Repeat every", repeat_seconds_h: "0 = only once.",
    max_minutes: "Maximum duration", max_minutes_h: "0 = until turned off.",
    reset_speakers: "Reset speakers after the alarm", reset_speakers_h: "Important for Alexa, which does not report its previous volume reliably.",
    reset_volume: "Volume after the alarm",
    speakers_head: "Play the alarm sound directly", speakers_help: "For speakers that can play sounds. Alexa usually cannot, use the script instead.",
    speakers: "Speakers", speaker_volume: "Volume", sound: "Own sound file (optional)",
    sound_h: "Empty = built-in siren. Otherwise e.g. /local/alarm.mp3.",
    sound_seconds: "Length of the sound", tts_entity: "Speech service for the announcement (optional)",

    camera: "Cameras and mode change", camera_info: "Follow automatically", camera_none: "No camera panel",
    camera_panels: "Camera panels", camera_home: "On Home", camera_away: "On Away", camera_night: "On Night", camera_off: "On Off",
    camera_code: "Code of the camera panel (optional)", mode_script: "Script on mode change (optional)",
    cam_none: "Do not change", cam_disarmed: "Off", cam_armed_home: "Home", cam_armed_away: "Away", cam_armed_night: "Night",

    night_sec: "Night mode", night_manual: "Only ends by switch", night_auto: "Ends automatically", night_never: "No automatic end",
    night_help: "Night only starts by hand. Here you set when it ends by itself. The system then switches to Home.",
    night_manual_only: "Only end by switch", night_manual_only_h: "When on, the time and device below are ignored.",
    night_end_time: "Ends at", night_end_entity: "Ends when this device …", night_end_entity_h: "For example the door lock.",
    night_end_state: "… has this state", night_end_state_h: "For example unlocked or on.",
    night_window_start: "Only between", night_window_end: "and",

    general: "Delays, pause and code", code_on: "Code set", code_off: "No code",
    exit_delay: "Exit delay Away", exit_delay_h: "Away is only armed after this time.",
    entry_delay_away: "Alarm delay Away", entry_delay_away_h: "Time to cancel after something was triggered.",
    entry_delay_night: "Alarm delay Night", pause_minutes: "Length of the pause",
    code: "Code to disarm",
    code_new: "Enter new code", code_first: "Empty = no code", code_remove: "Remove code", code_keep: "Keep it",
    code_set: "A code is set. For security it is not shown.",
    code_changed: "The new code applies after saving.", code_gone: "The code is removed when you save.",

    dirty: "Alarm settings changed, not saved yet.",
    dirty_hint: "The dashboard's save button only saves the appearance.",
    save: "Save alarm settings", saving: "Saving …", discard: "Discard", saved: "Alarm settings saved.",
    err_conflict: "The settings were changed elsewhere in the meantime. Please discard and enter them again.",
    err_busy: "A countdown, a pause or an alarm is running. Please end it first, then save.",
    err_invalid: "Please check: {f}", err_window_incomplete: "Time window: fill in both times or leave both empty.",
    err_state_missing: "Night mode: please enter the state of the device.",
    err_not_found: "The Dingo Home Guard integration is not set up.",
    err_unknown_command: "The integration is not up to date yet. Please restart Home Assistant.",
    err_unauthorized: "Only administrators can change the alarm settings.",
    err_other: "That did not work: {f}",
  },
};

const clone = (o) => JSON.parse(JSON.stringify(o));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// Ungespeicherte Änderungen überleben das Schließen des Dialogs (bis zum Neuladen der Seite)
let parked = null;

// Kleiner Baukasten statt innerHTML: Namen aus HA landen immer als Text im Dokument
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null) continue;
    if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else if (k === "class") node.className = v;
    else if (["checked", "value", "disabled", "open", "selected"].includes(k)) node[k] = v;
    else node.setAttribute(k, v);
  }
  node.append(...children.filter((c) => c !== null && c !== undefined && c !== ""));
  return node;
}
const icon = (name) => el("ha-icon", { icon: name });

// ha-form lädt HA erst bei Bedarf. Ein eingebauter Karten-Editor bringt es mit.
async function ensureForm() {
  if (customElements.get("ha-form")) return;
  try {
    const helpers = await window.loadCardHelpers?.();
    const card = await helpers?.createCardElement({ type: "entities", entities: [] });
    await card?.constructor?.getConfigElement?.();
  } catch (err) {
    console.warn("dingo-home-guard: ha-form", err);
  }
  await Promise.race([customElements.whenDefined("ha-form"), new Promise((r) => setTimeout(r, 5000))]);
}

const entitySel = (domain, extra = {}) => ({ entity: { ...(domain ? { filter: [{ domain }] } : {}), ...extra } });
const num = (min, max, unit, step = 1, mode = "box") => ({ number: { min, max, step, unit_of_measurement: unit, mode } });

class DingoHomeGuardCardEditor extends HTMLElement {
  // Infokarte: nur das Aussehen, keine Alarm-Einstellungen
  get _lookOnly() {
    return false;
  }

  // Felder, die es bei dieser Karte nicht gibt
  get _hidden() {
    return [];
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._forms = new Set();
    this._open = new Set();
    this._codes = {}; // nur neue Codes; undefined = unverändert, "" = entfernen
    this._status = null; // {kind, text}
  }

  setConfig(config) {
    const first = !this._config;
    this._config = config;
    if (!first && !this._ownChange) this._fillLook();
    this._ownChange = false;
  }

  set hass(hass) {
    this._hass = hass;
    for (const form of this._forms) form.hass = hass;
    if (!this._started && this._config) this._start();
  }

  _t(key, vars = {}) {
    const lang = (this._hass?.locale?.language || this._hass?.language || "en").toLowerCase().startsWith("de") ? "de" : "en";
    let txt = T[lang][key] ?? T.en[key] ?? key;
    for (const [k, v] of Object.entries(vars)) txt = txt.replace(`{${k}}`, v);
    return txt;
  }

  async _start() {
    this._started = true;
    this._look = el("div");
    this._alarm = el("div", { class: "alarm" }, el("p", { class: "help" }, this._t("loading")));
    this._bar = el("div", { class: "bar", role: "status" });
    this.shadowRoot.append(el("style", {}, CSS), this._look, this._alarm, this._bar);
    await ensureForm();
    this._fillLook();
    if (this._lookOnly) this._alarm.remove();
    else await this._load();
  }

  // -------------------------------------------------------------- Bausteine
  _form(schema, data, onChange) {
    const form = document.createElement("ha-form");
    form.hass = this._hass;
    form.schema = schema;
    form.data = data;
    form.computeLabel = (s) => this._t(s.name);
    form.computeHelper = (s) => (T.en[`${s.name}_h`] ? this._t(`${s.name}_h`) : undefined);
    form.addEventListener("value-changed", (ev) => {
      ev.stopPropagation();
      form.data = ev.detail.value;
      onChange(ev.detail.value, form);
    });
    this._forms.add(form);
    return form;
  }

  // Formular, das direkt am Entwurf hängt
  _draftForm(schema) {
    const names = schema.map((s) => s.name);
    const data = {};
    for (const n of names) if (this._draft[n] !== null && this._draft[n] !== "") data[n] = this._draft[n];
    return this._form(schema, data, (value) => {
      for (const n of names) this._draft[n] = value[n] === undefined || value[n] === "" ? this._emptyOf(n) : value[n];
      this._changed();
    });
  }

  _emptyOf(name) {
    const was = this._server.config[name];
    if (Array.isArray(was)) return [];
    if (["night_end_state", "sound", "notify_channel"].includes(name)) return "";
    return null; // Pflichtzahlen lehnt die Integration damit sichtbar ab
  }

  _section(id, iconName, title, info, fill) {
    const body = el("div", { class: "sbody" });
    const infoEl = el("span", { class: "sinfo" }, info());
    const box = el(
      "details",
      { class: "section", open: this._open.has(id) },
      el("summary", {}, icon(iconName), el("span", { class: "stitle" }, title), infoEl, icon("mdi:chevron-down")),
      body
    );
    const show = () => {
      if (!body.childNodes.length) body.append(...fill());
    };
    if (box.open) show();
    box.addEventListener("toggle", () => {
      if (box.open) {
        this._open.add(id);
        show();
      } else this._open.delete(id);
    });
    box.refresh = () => {
      infoEl.textContent = info();
    };
    box.refill = () => {
      body.replaceChildren(...fill());
      box.refresh();
    };
    return box;
  }

  // --------------------------------------------------------------- Aussehen
  _emit(config) {
    this._config = config;
    this._ownChange = true;
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config }, bubbles: true, composed: true }));
  }

  _fillLook() {
    if (!this._look) return;
    const schema = [
      { name: "entity", required: true, selector: { entity: { filter: [{ domain: "alarm_control_panel", integration: "dingo_home_guard" }] } } },
      { name: "name", selector: { text: {} } },
      { name: "show_logo", selector: { boolean: {} } },
      { name: "show_all_sensors", selector: { boolean: {} } },
      { name: "show_history", selector: { boolean: {} } },
    ].filter((s) => !this._hidden.includes(s.name));
    const names = schema.map((s) => s.name);
    const section = this._section("look", "mdi:palette", this._t("look"), () => this._t("look_info"), () => {
      const data = { show_logo: true, show_all_sensors: false, show_history: true };
      for (const n of names) if (this._config[n] !== undefined) data[n] = this._config[n];
      const form = this._form(schema, data, (value) => {
        const next = { ...this._config };
        for (const n of names) {
          const v = value[n];
          const std = ["show_logo", "show_history"].includes(n) ? v === true : n === "show_all_sensors" ? v === false : false;
          if (v === undefined || v === "" || std) {
            if (n !== "entity") delete next[n];
          } else next[n] = v;
        }
        this._emit(next);
      });
      return [form, el("div", { class: "sub" }, this._t("colors")), this._colorRows()];
    });
    this._look.replaceChildren(section);
  }

  _colorRows() {
    const box = el("div", { class: "colors" });
    for (const [key, std] of Object.entries(COLORS)) {
      const current = /^#[0-9a-f]{6}$/i.test(this._config[key] || "") ? this._config[key] : std;
      const input = el("input", { type: "color", value: current.toLowerCase(), "aria-label": this._t(key) });
      const back = el("button", { type: "button", class: "icon", title: this._t("reset"), "aria-label": `${this._t(key)}: ${this._t("reset")}` }, icon("mdi:restore"));
      const sync = () => (back.style.visibility = this._config[key] && this._config[key].toLowerCase() !== std.toLowerCase() ? "visible" : "hidden");
      input.addEventListener("change", () => {
        this._emit({ ...this._config, [key]: input.value });
        sync();
      });
      back.addEventListener("click", () => {
        const next = { ...this._config };
        delete next[key];
        input.value = std.toLowerCase();
        this._emit(next);
        sync();
      });
      sync();
      box.append(el("div", { class: "color" }, el("label", {}, input, el("span", {}, this._t(key))), back));
    }
    return box;
  }

  // -------------------------------------------------- Laden, Speichern, Status
  async _load() {
    if (this._hass.user && !this._hass.user.is_admin) {
      this._alarm.replaceChildren(el("p", { class: "help" }, this._t("admin_only")));
      return;
    }
    try {
      this._take(await this._hass.callWS({ type: "dingo_home_guard/config/get" }));
      if (parked) {
        this._server.revision = parked.revision;
        this._draft = { ...this._draft, ...parked.draft };
        this._codes = parked.codes;
      }
      this._build();
    } catch (err) {
      this._alarm.replaceChildren(
        el("p", { class: "help" }, this._errorText(err)),
        el("button", { type: "button", class: "btn", onclick: () => this._load() }, this._t("retry"))
      );
    }
  }

  _take(answer) {
    this._server = answer;
    this._draft = clone(answer.config);
    this._codes = {};
  }

  // Nur was sich wirklich geändert hat, geht zurück an die Integration
  _changes() {
    const out = {};
    for (const [k, v] of Object.entries(this._draft)) if (!same(v, this._server.config[k])) out[k] = v;
    for (const [k, v] of Object.entries(this._codes)) if (v !== undefined) out[k] = v;
    return out;
  }

  _changed() {
    this._status = null;
    const dirty = Object.keys(this._changes()).length > 0;
    parked = dirty ? { draft: this._changedDraft(), codes: this._codes, revision: this._server.revision } : null;
    this._sections?.forEach((s) => s.refresh());
    this._drawBar();
  }

  _changedDraft() {
    const out = this._changes();
    delete out.code;
    delete out.camera_code;
    return clone(out);
  }

  _errorText(err) {
    const key = `err_${err?.code}`;
    const field = err?.message ? this._t(err.message) : "";
    if (T.en[key]) return this._t(key, { f: field });
    return this._t("err_other", { f: err?.message || String(err?.code ?? err) });
  }

  async _save() {
    if (this._saving) return;
    this._saving = true;
    this._drawBar();
    try {
      const answer = await this._hass.callWS({
        type: "dingo_home_guard/config/save",
        revision: this._server.revision,
        config: this._changes(),
      });
      this._take(answer);
      parked = null;
      this._status = { kind: "ok", text: this._t("saved") };
      this._build();
    } catch (err) {
      this._status = { kind: "err", text: this._errorText(err) };
    }
    this._saving = false;
    this._drawBar();
  }

  async _discard() {
    parked = null;
    this._status = null;
    await this._load();
    this._drawBar();
  }

  _drawBar() {
    const dirty = this._server && Object.keys(this._changes()).length > 0;
    const parts = [];
    if (this._status) parts.push(el("div", { class: `status ${this._status.kind}` }, icon(this._status.kind === "ok" ? "mdi:check-circle" : "mdi:alert-circle"), el("span", {}, this._status.text)));
    if (dirty) {
      if (!this._status) parts.push(el("div", { class: "status" }, icon("mdi:content-save-alert"), el("span", {}, el("b", {}, this._t("dirty")), el("br"), this._t("dirty_hint"))));
      parts.push(
        el(
          "div",
          { class: "btns" },
          el("button", { type: "button", class: "btn", disabled: !!this._saving, onclick: () => this._discard() }, this._t("discard")),
          el("button", { type: "button", class: "btn primary", disabled: !!this._saving, onclick: () => this._save() }, this._t(this._saving ? "saving" : "save"))
        )
      );
    }
    this._bar.replaceChildren(...parts);
    this._bar.classList.toggle("show", parts.length > 0);
  }

  // ------------------------------------------------------ Alarm-Einstellungen
  _build() {
    // Formulare alter Abschnitte nicht weiter mit hass versorgen
    for (const f of this._forms) if (this._alarm.contains(f)) this._forms.delete(f);
    const count = (n, one, many) => (n === 1 ? this._t(one) : this._t(many, { n }));
    const d = () => this._draft;
    this._devSection = this._section(
      "devices", "mdi:door-closed-lock", this._t("devices"),
      () => `${count(d().sensors.length, "one_sensor", "n_sensors")}, ${count(d().locks.length, "one_lock", "n_locks")}`,
      () => [
        el("p", { class: "help" }, this._t("devices_help")),
        ...this._devices("sensors", "binary_sensor", ["away", "night"], "add_sensor"),
        ...this._devices("locks", "lock", ["away", "night", "must_be_locked"], "add_lock"),
        d().locks.length ? el("p", { class: "help" }, this._t("must_help")) : el("span"),
      ]
    );
    this._phoneSection = this._section(
      "phones", "mdi:cellphone-message", this._t("phones"), () => count(d().notify.length, "one_phone", "n_phones"), () => this._phones()
    );
    const camOptions = ["none", "disarmed", "armed_home", "armed_away", "armed_night"].map((v) => ({ value: v, label: this._t(`cam_${v}`) }));
    const cam = (name) => ({ name, required: true, selector: { select: { mode: "dropdown", options: camOptions } } });
    const own = this._server.entity_id ? { exclude_entities: [this._server.entity_id] } : {};

    this._sections = [
      this._devSection,
      this._phoneSection,
      this._section("alarm", "mdi:alarm-light", this._t("alarm"), () => this._t("alarm_info"), () => [
        this._draftForm([
          { name: "lights", selector: entitySel(["light", "switch"], { multiple: true }) },
          { name: "alarm_script", selector: entitySel("script") },
          { name: "repeat_seconds", required: true, selector: num(0, 3600, "s") },
          { name: "max_minutes", required: true, selector: num(0, 240, "min") },
          { name: "reset_speakers", selector: entitySel("media_player", { multiple: true }) },
          { name: "reset_volume", required: true, selector: num(0, 100, "%", 5, "slider") },
        ]),
        el("div", { class: "sub" }, this._t("speakers_head")),
        el("p", { class: "help" }, this._t("speakers_help")),
        this._draftForm([
          { name: "speakers", selector: entitySel("media_player", { multiple: true }) },
          { name: "speaker_volume", required: true, selector: num(0, 100, "%", 5, "slider") },
          { name: "sound", selector: { text: {} } },
          { name: "sound_seconds", required: true, selector: num(0, 120, "s") },
          { name: "tts_entity", selector: entitySel("tts") },
        ]),
      ]),
      this._section("camera", "mdi:cctv", this._t("camera"), () => this._t(d().camera_panels.length ? "camera_info" : "camera_none"), () => [
        this._draftForm([
          { name: "camera_panels", selector: entitySel("alarm_control_panel", { multiple: true, ...own }) },
          cam("camera_home"), cam("camera_away"), cam("camera_night"), cam("camera_off"),
        ]),
        this._codeField("camera_code"),
        this._draftForm([{ name: "mode_script", selector: entitySel("script") }]),
      ]),
      this._section(
        "night", "mdi:weather-night", this._t("night_sec"),
        () => this._t(d().night_manual_only ? "night_manual" : d().night_end_time || d().night_end_entity ? "night_auto" : "night_never"),
        () => [
          el("p", { class: "help" }, this._t("night_help")),
          this._draftForm([
            { name: "night_manual_only", selector: { boolean: {} } },
            { name: "night_end_time", selector: { time: {} } },
            { name: "night_end_entity", selector: { entity: {} } },
            { name: "night_end_state", selector: { text: {} } },
            { name: "night_window_start", selector: { time: {} } },
            { name: "night_window_end", selector: { time: {} } },
          ]),
        ]
      ),
      this._section(
        "general", "mdi:timer-cog", this._t("general"),
        () => this._t((this._codes.code === undefined ? this._server.secrets_set.code : this._codes.code) ? "code_on" : "code_off"),
        () => [
          this._draftForm([
            { name: "exit_delay", required: true, selector: num(0, 600, "s") },
            { name: "entry_delay_away", required: true, selector: num(0, 600, "s") },
            { name: "entry_delay_night", required: true, selector: num(0, 600, "s") },
            { name: "pause_minutes", required: true, selector: num(1, 240, "min") },
          ]),
          this._codeField("code"),
        ]
      ),
    ];
    this._alarm.replaceChildren(
      el("div", { class: "headline" }, this._t("alarm_head")),
      el("p", { class: "help" }, this._t("alarm_note")),
      ...this._sections
    );
    this._drawBar();
  }

  _place(entityId) {
    const h = this._hass;
    const ent = h.entities?.[entityId];
    const area = ent?.area_id || h.devices?.[ent?.device_id]?.area_id;
    return h.areas?.[area]?.name || "";
  }

  _devices(kind, domain, flags, addLabel) {
    const list = this._draft[kind];
    const refill = () => {
      this._changed();
      this._devSection.refill();
    };
    const table = el("div", { class: `table f${flags.length}` });
    if (list.length) {
      table.append(el("div", { class: "row head" }, el("span", {}, this._t(kind)), ...flags.map((f) => el("span", { class: "c" }, this._t(f))), el("span")));
      const sorted = [...list].sort((a, b) => this._nameOf(a.entity_id).localeCompare(this._nameOf(b.entity_id)));
      for (const item of sorted) {
        const name = this._nameOf(item.entity_id);
        const known = !!this._hass.states[item.entity_id];
        const sub = known ? [this._place(item.entity_id), item.entity_id.split(".")[1]].filter(Boolean).join(" · ") : this._t("missing");
        table.append(
          el(
            "div",
            { class: "row" },
            el("span", { class: "n" }, name, el("small", { class: known ? "" : "bad" }, sub)),
            ...flags.map((f) =>
              el("label", { class: "c" }, el("input", {
                type: "checkbox", checked: !!item[f], "aria-label": `${name}: ${this._t(f)}`,
                onchange: (ev) => {
                  item[f] = ev.target.checked;
                  this._changed();
                },
              }))
            ),
            el("button", {
              type: "button", class: "icon", title: this._t("remove"), "aria-label": `${name}: ${this._t("remove")}`,
              onclick: () => {
                this._draft[kind] = this._draft[kind].filter((i) => i.entity_id !== item.entity_id);
                refill();
              },
            }, icon("mdi:delete-outline"))
          )
        );
      }
    } else {
      table.append(el("div", { class: "row head" }, el("span", {}, this._t(kind))), el("p", { class: "help" }, this._t("none_yet")));
    }
    const add = this._form(
      [{ name: addLabel, selector: entitySel(domain, { exclude_entities: list.map((i) => i.entity_id) }) }],
      {},
      (value) => {
        const id = value[addLabel];
        if (!id || this._draft[kind].some((i) => i.entity_id === id)) return;
        const item = { entity_id: id };
        for (const f of flags) item[f] = f === "away";
        this._draft[kind].push(item);
        refill();
      }
    );
    return [table, add];
  }

  _nameOf(entityId) {
    return this._hass.states[entityId]?.attributes?.friendly_name || entityId;
  }

  _phones() {
    const refill = () => {
      this._changed();
      this._phoneSection.refill();
    };
    const persons = Object.keys(this._hass.states).filter((e) => e.startsWith("person."));
    const table = el("div", { class: "table phones" });
    if (!this._draft.notify.length) table.append(el("p", { class: "help" }, this._t("none_yet")));
    for (const item of this._draft.notify) {
      const label = item.service.replace(/^notify\.(mobile_app_)?/, "").replace(/_/g, " ");
      const ids = item.person && !persons.includes(item.person) ? [...persons, item.person] : persons;
      const select = el(
        "select",
        { "aria-label": label, onchange: (ev) => { item.person = ev.target.value || null; this._changed(); } },
        el("option", { value: "" }, this._t("no_person")),
        ...ids.map((p) => el("option", { value: p }, this._nameOf(p)))
      );
      select.value = item.person || "";
      table.append(
        el(
          "div",
          { class: "row" },
          el("span", { class: "n" }, label, el("small", {}, item.service)),
          select,
          el("button", {
            type: "button", class: "icon", title: this._t("remove"), "aria-label": `${label}: ${this._t("remove")}`,
            onclick: () => {
              this._draft.notify = this._draft.notify.filter((i) => i !== item);
              refill();
            },
          }, icon("mdi:delete-outline"))
        )
      );
    }
    const used = this._draft.notify.map((i) => i.service);
    const options = this._server.notify_services.filter((s) => !used.includes(s));
    const add = this._form([{ name: "add_phone", selector: { select: { mode: "dropdown", options } } }], {}, (value) => {
      const service = value.add_phone;
      if (!service || used.includes(service)) return;
      this._draft.notify.push({ service, person: null });
      refill();
    });
    return [
      el("p", { class: "help" }, this._t("phones_help")),
      table,
      add,
      this._draftForm([
        { name: "notify_away_reminder", selector: { boolean: {} } },
        { name: "notify_sensor_issues", selector: { boolean: {} } },
        { name: "notify_mode_change", selector: { boolean: {} } },
        { name: "notify_night_home_only", selector: { boolean: {} } },
        { name: "notify_tts", selector: { boolean: {} } },
        { name: "notify_channel", selector: { text: {} } },
      ]),
    ];
  }

  // Codes: nie anzeigen, nur neu setzen oder entfernen
  _codeField(key) {
    const box = el("div", { class: "code" });
    const hint = el("p", { class: "help" });
    const draw = () => {
      const isSet = this._server.secrets_set[key];
      const removed = isSet && this._codes[key] === "";
      const say = () => {
        const v = this._codes[key];
        hint.textContent = v ? this._t("code_changed") : removed ? this._t("code_gone") : isSet ? this._t("code_set") : "";
      };
      const input = el("input", {
        type: "password", autocomplete: "new-password", placeholder: this._t(isSet ? "code_new" : "code_first"), value: this._codes[key] || "", "aria-label": this._t(key),
        oninput: (ev) => {
          this._codes[key] = ev.target.value.trim() || undefined;
          say();
          this._changed();
        },
      });
      const toggle = isSet
        ? el("button", { type: "button", class: "btn", onclick: () => { this._codes[key] = removed ? undefined : ""; draw(); this._changed(); } }, this._t(removed ? "code_keep" : "code_remove"))
        : null;
      say();
      box.replaceChildren(el("div", { class: "clabel" }, this._t(key)), el("div", { class: "cline" }, ...[removed ? null : input, toggle].filter(Boolean)), hint);
    };
    draw();
    return box;
  }
}

const CSS = `
  :host { display:block; color: var(--primary-text-color); font-size: 14px; }
  button, input, select { font: inherit; }
  ha-form { display:block; }
  .headline { font-size: 18px; font-weight: 500; margin: 24px 0 0; }
  .help { font-size: 13px; line-height: 1.45; color: var(--secondary-text-color); margin: 4px 0 12px; }
  .help:empty { display:none; }
  .section { border: 1px solid var(--divider-color); border-radius: 12px; margin-bottom: 10px; }
  summary { list-style: none; cursor: pointer; display:flex; align-items:center; gap: 12px; padding: 13px 14px; border-radius: 12px; }
  summary::-webkit-details-marker { display:none; }
  summary:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
  summary ha-icon { color: var(--secondary-text-color); flex: none; }
  .stitle { font-weight: 500; flex: 1; min-width: 0; }
  .sinfo { font-size: 12.5px; color: var(--secondary-text-color); text-align: right; }
  summary ha-icon:last-child { transition: transform .2s; }
  details[open] > summary ha-icon:last-child { transform: rotate(180deg); }
  .sbody { padding: 4px 14px 16px; }
  .sub { font-weight: 500; margin: 20px 0 8px; }
  .table { margin-bottom: 12px; }
  .row { display:grid; align-items:center; gap: 4px; padding: 6px 0; border-bottom: 1px solid var(--divider-color); }
  .f2 .row { grid-template-columns: minmax(0,1fr) 74px 58px 40px; }
  .f3 .row { grid-template-columns: minmax(0,1fr) 74px 58px 74px 40px; }
  .phones .row { grid-template-columns: minmax(0,1fr) minmax(110px, 38%) 40px; }
  .row.head { font-size: 12.5px; color: var(--secondary-text-color); font-weight: 500; }
  .row .c { display:flex; justify-content:center; text-align:center; }
  .row label.c { padding: 8px 0; cursor: pointer; }
  .row .n { overflow-wrap: anywhere; line-height: 1.3; }
  .row small { display:block; font-size: 11.5px; color: var(--secondary-text-color); }
  .row small.bad { color: var(--error-color); }
  input[type=checkbox] { width: 20px; height: 20px; margin: 0; accent-color: var(--primary-color); cursor: pointer; }
  .icon { display:inline-flex; align-items:center; justify-content:center; width: 40px; height: 40px; border: none; border-radius: 50%; background: none; color: var(--secondary-text-color); cursor: pointer; }
  .icon:hover { background: var(--secondary-background-color); }
  select, .code input { width: 100%; box-sizing: border-box; min-width: 0; padding: 10px; border-radius: 8px; border: 1px solid var(--divider-color);
    background: var(--secondary-background-color); color: var(--primary-text-color); }
  select option { background: var(--card-background-color); color: var(--primary-text-color); }
  .code { margin: 16px 0; }
  .clabel { font-weight: 500; margin-bottom: 6px; }
  .cline { display:flex; gap: 8px; }
  .cline .btn { flex: none; }
  .code .help { margin: 6px 0 0; }
  .colors { display:grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 4px 12px; }
  .color { display:flex; align-items:center; justify-content:space-between; }
  .color label { display:flex; align-items:center; gap: 10px; cursor: pointer; }
  input[type=color] { width: 40px; height: 32px; padding: 0; border: 1px solid var(--divider-color); border-radius: 8px; background: none; cursor: pointer; }
  .btn { padding: 10px 14px; border-radius: 10px; border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); font-weight: 500; cursor: pointer; }
  .btn.primary { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); }
  .btn:disabled { opacity: .5; cursor: default; }
  .bar { display:none; }
  .bar.show { display:flex; flex-direction:column; gap: 10px; position: sticky; bottom: 0; z-index: 5; margin-top: 12px; padding: 12px 14px; border-radius: 12px;
    background: var(--card-background-color); border: 1px solid var(--primary-color); box-shadow: 0 -4px 16px rgba(0,0,0,.25); }
  .status { display:flex; gap: 10px; align-items:flex-start; line-height: 1.4; font-size: 13px; }
  .status ha-icon { flex: none; color: var(--primary-color); }
  .status.err ha-icon { color: var(--error-color); }
  .status.ok ha-icon { color: var(--success-color, #43a047); }
  .btns { display:flex; gap: 8px; justify-content:flex-end; flex-wrap: wrap; }
  @media (max-width: 480px) {
    .sinfo { display:none; }
    .f2 .row { grid-template-columns: minmax(0,1fr) 66px 46px 36px; }
    .f3 .row { grid-template-columns: minmax(0,1fr) 66px 46px 58px 36px; }
    .icon { width: 36px; }
    .btns .btn { flex: 1; }
  }
`;

class DingoHomeGuardInfoCardEditor extends DingoHomeGuardCardEditor {
  get _lookOnly() {
    return true;
  }

  get _hidden() {
    return ["show_history"];
  }
}

class DingoHomeGuardBarCardEditor extends DingoHomeGuardInfoCardEditor {
  get _hidden() {
    return ["show_all_sensors", "show_history"];
  }

  _t(key, vars) {
    return super._t({ show_logo: "bar_logo" }[key] || key, vars);
  }
}

if (!customElements.get("dingo-home-guard-card-editor")) {
  customElements.define("dingo-home-guard-bar-card-editor", DingoHomeGuardBarCardEditor);
  customElements.define("dingo-home-guard-info-card-editor", DingoHomeGuardInfoCardEditor);
  customElements.define("dingo-home-guard-card-editor", DingoHomeGuardCardEditor);
}
