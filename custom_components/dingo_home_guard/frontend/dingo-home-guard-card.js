/*
 * Dingo Home Guard Card
 * Dashboard-Karte für die Integration "Dingo Home Guard".
 * Wird von der Integration automatisch geladen (kein extra Download).
 */

const CARD_VERSION = "0.15.0";
const LOGO_URL = "/dingo_home_guard/logo.png";

const DEFAULT_COLORS = {
  color_home: "#7FD1AE",
  color_away: "#7FB8E6",
  color_night: "#A99BFF",
  color_off: "#E0795B",
  color_alarm: "#E5484D",
  color_gold: "#E8B04B",
};

const TEXTS = {
  de: {
    title: "Sicherheit",
    home: "Home", away: "Abwesend", night: "Nacht", off: "Aus",
    armed: "scharf", disarmed: "unscharf", alarm: "ALARM", pending_pill: "Eintritt", arming_pill: "schaltet scharf",
    alarm_title: "Alarm!", sensors_armed: "{n} Sensoren scharf", cams_active: "Kameras aktiv", all_off: "Überwachung aus",
    arming: "Scharf in {s} s", pending: "Alarm in {s} s", triggered_by: "{n} ausgelöst", paused: "Pause · noch {t}",
    tap_home: "Tippen: zurück auf Home", tap_ack: "Tippen zum Quittieren", tap_cancel: "Tippen zum Abbrechen", tap_stop: "Tippen: Alarm ausschalten",
    pause_for: "Pause {m} Min", pause_end: "Pause beenden",
    open: "Offen", all_closed: "Alles geschlossen", n_open: "{n} offen",
    all_sensors: "Alle Sensoren", closed: "zu", is_open: "offen", unavailable: "nicht erreichbar",
    watched_away: "Abwesend", watched_night: "Nacht",
    ok: "OK", back: "Zurück", code_needed: "Bitte Code eingeben",
    night_open: "Für die Nacht noch offen:", night_ask: "Möchtest du trotzdem auf Nacht schalten?",
    night_note: "Was offen ist, wird erst überwacht, wenn es geschlossen wurde.",
    night_closed: "Jetzt ist alles zu.", night_ask_closed: "Auf Nacht schalten?",
    yes: "Ja, einschalten", no: "Nein",
    away_title: "Abwesend geht noch nicht",
    away_close: "Bitte schließen", away_lock: "Bitte abschließen", away_unavailable: "Nicht erreichbar",
    still_open: "Noch offen", pause_over: "Pause vorbei, noch offen", after_close: "Wird erst nach dem Schließen überwacht.",
    dismiss: "Ausblenden",
    err_wrong_code: "Falscher Code.", err_pause_not_possible: "Pause geht nur bei Abwesend oder Nacht.",
    err_nothing_to_cancel: "Gerade läuft kein Countdown.",
    err_lights_alarm_active: "Bitte zuerst den Alarm ausschalten.",
    lights_off: "Alarmbeleuchtung ausschalten", lights_wait: "Lampen gehen aus … noch {n} an",
    lights_check: "Prüfe, ob alle Lampen aus sind …", lights_done: "Geprüft: Alle Alarmlampen sind aus",
    lights_failed: "Nicht alle Lampen sind aus", lights_on: "Noch an", lights_na: "Nicht erreichbar, bitte selbst nachsehen",
    lights_retry: "Nochmal versuchen",
    down: "Sensor ausgefallen", down_note: "Ein ausgefallener Sensor kann keinen Alarm auslösen. Bitte Batterie und Verbindung prüfen.",
    n_down: "{n} ausgefallen", battery: "Batterie schwach",
    history: "Alarm-Verlauf", h_none: "Bisher kein Alarm.", h_running: "läuft noch", h_open: "Ende unbekannt",
    h_end: "Ausgeschaltet {t}", h_by: "von {n}", h_push: "per Handy-Nachricht",
    no_entity: "Entität nicht gefunden",
  },
  en: {
    title: "Security",
    home: "Home", away: "Away", night: "Night", off: "Off",
    armed: "armed", disarmed: "disarmed", alarm: "ALARM", pending_pill: "entry", arming_pill: "arming",
    alarm_title: "Alarm!", sensors_armed: "{n} sensors armed", cams_active: "Cameras active", all_off: "Monitoring off",
    arming: "Armed in {s} s", pending: "Alarm in {s} s", triggered_by: "{n} triggered", paused: "Paused · {t} left",
    tap_home: "Tap: back to Home", tap_ack: "Tap to acknowledge", tap_cancel: "Tap to cancel", tap_stop: "Tap: turn off the alarm",
    pause_for: "Pause {m} min", pause_end: "End pause",
    open: "Open", all_closed: "All closed", n_open: "{n} open",
    all_sensors: "All sensors", closed: "closed", is_open: "open", unavailable: "unavailable",
    watched_away: "Away", watched_night: "Night",
    ok: "OK", back: "Back", code_needed: "Please enter code",
    night_open: "Still open for the night:", night_ask: "Switch to Night anyway?",
    night_note: "Anything open is only monitored once it has been closed.",
    night_closed: "Everything is closed now.", night_ask_closed: "Switch to Night?",
    yes: "Yes, arm", no: "No",
    away_title: "Away is not possible yet",
    away_close: "Please close", away_lock: "Please lock", away_unavailable: "Unavailable",
    still_open: "Still open", pause_over: "Pause over, still open", after_close: "Only monitored once closed.",
    dismiss: "Hide",
    err_wrong_code: "Wrong code.", err_pause_not_possible: "Pause only works in Away or Night.",
    err_nothing_to_cancel: "There is no countdown running.",
    err_lights_alarm_active: "Please turn off the alarm first.",
    lights_off: "Turn off alarm lights", lights_wait: "Turning lights off … {n} still on",
    lights_check: "Checking that all lights are off …", lights_done: "Checked: all alarm lights are off",
    lights_failed: "Not all lights are off", lights_on: "Still on", lights_na: "Unavailable, please check yourself",
    lights_retry: "Try again",
    down: "Sensor failed", down_note: "A failed sensor cannot trigger an alarm. Please check its battery and connection.",
    n_down: "{n} failed", battery: "Battery low",
    history: "Alarm history", h_none: "No alarm so far.", h_running: "still running", h_open: "end unknown",
    h_end: "Turned off {t}", h_by: "by {n}", h_push: "via phone notification",
    no_entity: "Entity not found",
  },
};

const MODE_OF_STATE = {
  armed_home: "home",
  armed_away: "away",
  armed_night: "night",
  disarmed: "off",
};

// Kleine Symbole in der Modusleiste
const ICONS = {
  home: "mdi:home-variant",
  away: "mdi:shield-lock",
  night: "mdi:moon-waning-crescent",
  off: "mdi:power",
};

// Großes Symbol im Knopf
const BIG_ICONS = {
  home: "mdi:shield-home",
  away: "mdi:shield-lock",
  night: "mdi:shield-moon",
  off: "mdi:shield-off-outline",
  alarm: "mdi:bell-ring",
};

const SERVICE_OF_MODE = {
  home: "alarm_arm_home",
  away: "alarm_arm_away",
  night: "alarm_arm_night",
  off: "alarm_disarm",
};

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function secondsUntil(iso) {
  if (!iso) return 0;
  return Math.max(0, Math.ceil((new Date(iso).getTime() - Date.now()) / 1000));
}

function mmss(total) {
  const m = Math.floor(total / 60);
  const s = total % 60;
  return `${m}:${String(s).padStart(2, "0")}`;
}

class DingoHomeGuardCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._hass = null;
    this._timer = null;
    this._pendingAction = null; // wartet auf Code
    this._codeValue = "";
    this._error = "";
    this._confirmNight = null; // offene Rückfrage: Zustand, in dem gefragt wurde
    this._hideAway = false; // Hinweis "Abwesend geht noch nicht" ausgeblendet
    this._hideLights = false; // Hinweis "Nicht alle Lampen sind aus" ausgeblendet
    this._showAll = false;
    this._showHistory = false;
    this._lastKey = "";
  }

  // Infokarte: Status, Alarm ausschalten, Pause und Alarmlampen, aber kein Moduswechsel
  get _info() {
    return false;
  }

  static getStubConfig(hass) {
    const found = Object.keys(hass?.states || {}).find((e) => e.startsWith("alarm_control_panel.dingo_home_guard"));
    return { entity: found || "alarm_control_panel.dingo_home_guard" };
  }

  // Editor erst laden, wenn jemand die Karte bearbeitet (gleiche Version wie die Karte)
  static async getConfigElement() {
    const url = new URL("dingo-home-guard-editor.js", import.meta.url);
    url.search = new URL(import.meta.url).search;
    await import(url.href);
    return document.createElement("dingo-home-guard-card-editor");
  }

  setConfig(config) {
    if (!config || !config.entity) throw new Error("entity fehlt / entity missing");
    this._config = { ...DEFAULT_COLORS, show_logo: true, ...config };
    this._lastKey = "";
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const st = hass.states[this._config.entity];
    const key = st ? `${st.state}|${st.last_updated}` : "none";
    // Modus wurde inzwischen anders geschaltet: Rückfrage ist hinfällig
    if (this._confirmNight && st?.state !== this._confirmNight) this._confirmNight = null;
    if (key !== this._lastKey) {
      this._lastKey = key;
      this._render();
    }
  }

  getCardSize() {
    return 6;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  connectedCallback() {
    this._timer = setInterval(() => this._tick(), 1000);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._timer = null;
  }

  // ------------------------------------------------------------------ Hilfen
  _t(key, vars = {}) {
    const lang = (this._hass?.locale?.language || this._hass?.language || "en").toLowerCase().startsWith("de") ? "de" : "en";
    let txt = TEXTS[lang][key] ?? TEXTS.en[key] ?? key;
    for (const [k, v] of Object.entries(vars)) txt = txt.replace(`{${k}}`, v);
    return txt;
  }

  _color(mode) {
    return this._config[`color_${mode}`] || DEFAULT_COLORS[`color_${mode}`];
  }

  _tick() {
    const st = this._hass?.states[this._config.entity];
    if (!st) return;
    const a = st.attributes;
    if (a.countdown_until || a.paused) this._render();
  }

  _needsCode(st, action) {
    if (!st.attributes.code_required) return false;
    const s = st.state;
    switch (action) {
      case "alarm_disarm":
      case "alarm_arm_home":
        return !["disarmed", "armed_home", "arming"].includes(s);
      case "alarm_arm_away":
      case "alarm_arm_night":
        return ["pending", "triggered"].includes(s);
      case "pause":
        return true;
      case "cancel":
        return s === "pending";
      default:
        return false;
    }
  }

  async _run(action, code) {
    const domain = ["pause", "resume", "cancel", "lights_off"].includes(action) ? "dingo_home_guard" : "alarm_control_panel";
    const data = { entity_id: this._config.entity };
    if (code) data.code = code;
    this._error = "";
    try {
      // letzter Wert false: HA zeigt keine zweite (englische) Meldung, das macht die Karte
      await this._hass.callService(domain, action, data, undefined, false);
      this._pendingAction = null;
      this._codeValue = "";
    } catch (err) {
      this._error = this._errorText(err, action);
    }
    this._render();
  }

  // HA liefert Fehlertexte immer auf Englisch, deshalb eigene Texte über den Schlüssel
  _errorText(err, action) {
    const key = err?.translation_domain === "dingo_home_guard" ? err.translation_key : null;
    const msgKey = this._hass.states[this._config.entity]?.attributes.message_key;
    if (key === "away_blocked" || (action === "alarm_arm_away" && msgKey === "away_blocked")) return ""; // eigene Liste
    const own = key ? this._t(`err_${key}`) : "";
    return own && own !== `err_${key}` ? own : err?.message || String(err);
  }

  // Nachts überwachte Geräte, die gerade offen oder nicht erreichbar sind
  _nightProblems(st) {
    const list = Array.isArray(st?.attributes.sensor_list) ? st.attributes.sensor_list : [];
    return list.filter((s) => s.night && (s.open || s.unavailable));
  }

  _request(action, confirmed = false) {
    const st = this._hass.states[this._config.entity];
    if (this._info && !["lights_off", "pause", "resume"].includes(action) && this._bigAction(st?.state)?.action !== action) return;
    this._confirmNight = null;
    if (action === "alarm_arm_away") this._hideAway = false;
    if (action === "lights_off") this._hideLights = false;
    if (action === "alarm_arm_night" && !confirmed && this._nightProblems(st).length) {
      this._confirmNight = st.state;
      this._pendingAction = null;
      this._error = "";
      this._render();
      return;
    }
    if (this._needsCode(st, action)) {
      this._pendingAction = action;
      this._codeValue = "";
      this._error = "";
      this._render();
      const input = this.shadowRoot.querySelector("#code");
      if (input) input.focus();
      return;
    }
    this._run(action);
  }

  // Nach dem Alarm: Lampen ausschalten, die der Alarm eingeschaltet hat (mit geprüftem Ergebnis)
  _lightsBlock(a, state) {
    if (["triggered", "pending"].includes(state)) return "";
    const lights = Array.isArray(a.alarm_lights) ? a.alarm_lights : [];
    const on = lights.filter((l) => !l.unavailable);
    const status = a.alarm_lights_status;
    if (status === "switching") {
      const txt = on.length ? this._t("lights_wait", { n: on.length }) : this._t("lights_check");
      return `<div class="lights"><span class="lstate" role="status"><ha-icon class="spin" icon="mdi:loading"></ha-icon>${esc(txt)}</span></div>`;
    }
    if (status === "done") {
      return `<div class="lights"><span class="lstate ok" role="status"><ha-icon icon="mdi:check-circle"></ha-icon>${esc(this._t("lights_done"))}</span></div>`;
    }
    if (status === "failed" && lights.length && !this._hideLights) {
      const group = (key, icon, list) =>
        list.length
          ? `<div class="grp"><div class="glabel"><ha-icon icon="${icon}"></ha-icon>${esc(this._t(key))}</div>
              <div class="open">${list.map((l) => `<span class="chip strong">${esc(l.name)}</span>`).join("")}</div></div>`
          : "";
      return `<div class="confirm blocked" role="alert">
          <div class="ctitle"><ha-icon icon="mdi:lightbulb-alert"></ha-icon><span>${esc(this._t("lights_failed"))}</span>
            <button class="close" data-hide="lights" title="${esc(this._t("dismiss"))}" aria-label="${esc(this._t("dismiss"))}"><ha-icon icon="mdi:close"></ha-icon></button></div>
          ${group("lights_on", "mdi:lightbulb-on", on)}
          ${group("lights_na", "mdi:wifi-off", lights.filter((l) => l.unavailable))}
          <div class="lights"><button class="pill-btn" data-action="lights_off"><ha-icon icon="mdi:refresh"></ha-icon>${esc(this._t("lights_retry"))}</button></div>
        </div>`;
    }
    if (!on.length) return "";
    return `<div class="lights"><button class="pill-btn" data-action="lights_off"><ha-icon icon="mdi:lightbulb-off-outline"></ha-icon>${esc(this._t("lights_off"))} (${on.length})</button></div>`;
  }

  // Ausgefallene Sensoren und schwache Batterien, in jedem Modus sichtbar
  _issuesBlock(a, down) {
    const low = Array.isArray(a.low_batteries) ? a.low_batteries : [];
    if (this._info || (!down.length && !low.length)) return "";
    const chips = (list) => `<div class="open">${list.map((n) => `<span class="chip strong">${esc(n)}</span>`).join("")}</div>`;
    const downPart = down.length
      ? `<div class="confirm blocked" role="alert"><div class="ctitle"><ha-icon icon="mdi:wifi-off"></ha-icon>${esc(this._t("down"))}</div>
          ${chips(down.map((s) => s.name))}<div class="cnote">${esc(this._t("down_note"))}</div></div>`
      : "";
    const lowPart = low.length
      ? `<div class="grp battery"><div class="glabel"><ha-icon icon="mdi:battery-alert-variant-outline"></ha-icon>${esc(this._t("battery"))}</div>
          <div class="open">${low.map((b) => `<span class="chip">${esc(b.name)}${b.level == null ? "" : ` · ${esc(b.level)} %`}</span>`).join("")}</div></div>`
      : "";
    return downPart + lowPart;
  }

  _when(iso, withDate = true) {
    const d = new Date(iso);
    if (isNaN(d)) return "–";
    const lang = this._hass?.locale?.language || this._hass?.language || "en";
    const time = { hour: "2-digit", minute: "2-digit" };
    return d.toLocaleString(lang, withDate ? { day: "2-digit", month: "2-digit", year: "numeric", ...time } : time);
  }

  // Alarm-Verlauf (aufklappbar), neueste zuerst
  _historyBlock(a, state) {
    if (this._info || this._config.show_history === false || !Array.isArray(a.alarm_history)) return "";
    const rows = a.alarm_history
      .map((h, i) => {
        let end;
        if (h.end) {
          const sameDay = new Date(h.start).toDateString() === new Date(h.end).toDateString();
          end = [this._t("h_end", { t: this._when(h.end, !sameDay) }), h.by ? this._t("h_by", { n: h.by }) : "", h.push ? this._t("h_push") : ""].filter(Boolean).join(" ");
        } else end = this._t(i === 0 && state === "triggered" ? "h_running" : "h_open");
        const mode = MODE_OF_STATE[h.mode] ? this._t(MODE_OF_STATE[h.mode]) : "";
        return `<div class="row"><span>${esc(h.sensor || "–")}<small>${esc([mode, end].filter(Boolean).join(" · "))}</small></span><span class="st na">${esc(this._when(h.start))}</span></div>`;
      })
      .join("");
    return `<div class="all">
        <button class="toggle" data-toggle="history" aria-expanded="${this._showHistory}"><ha-icon icon="${this._showHistory ? "mdi:chevron-up" : "mdi:chevron-down"}"></ha-icon>${esc(this._t("history"))} (${a.alarm_history.length})</button>
        ${this._showHistory ? `<div class="list">${rows || `<div class="cnote">${esc(this._t("h_none"))}</div>`}</div>` : ""}
      </div>`;
  }

  // Was der große Knopf gerade tut (null = nichts)
  _bigAction(state) {
    if (this._info) return ["pending", "triggered"].includes(state) ? { action: "alarm_arm_home", hint: "tap_stop" } : null;
    if (state === "arming") return { action: "cancel", hint: "tap_cancel" };
    if (state === "triggered") return { action: "alarm_arm_home", hint: "tap_ack" };
    if (["pending", "armed_away", "armed_night"].includes(state)) return { action: "alarm_arm_home", hint: "tap_home" };
    return null;
  }

  // ----------------------------------------------------------------- Anzeige
  _render() {
    if (!this._hass) return;
    const st = this._hass.states[this._config.entity];
    if (!st) {
      this.shadowRoot.innerHTML = `<ha-card><div style="padding:16px">${esc(this._t("no_entity"))}: ${esc(this._config.entity)}</div></ha-card>`;
      return;
    }
    const a = st.attributes;
    const state = st.state;
    const baseMode = MODE_OF_STATE[a.base_mode] || "off";
    const targetMode = MODE_OF_STATE[a.target_mode] || baseMode;
    const triggered = state === "triggered";
    const pending = state === "pending";
    const arming = state === "arming";
    const countdown = secondsUntil(a.countdown_until);
    const pauseLeft = a.paused ? secondsUntil(a.pause_until) : 0;
    const sensors = Array.isArray(a.sensor_list) ? a.sensor_list : [];

    const shownMode = arming ? targetMode : baseMode;
    const accent = triggered || pending ? this._color("alarm") : this._color(shownMode);
    const gold = this._color("gold");

    // Pill oben rechts
    let pill = ["away", "night"].includes(shownMode) ? this._t("armed") : this._t("disarmed");
    if (triggered) pill = this._t("alarm");
    else if (pending) pill = this._t("pending_pill");
    else if (arming) pill = this._t("arming_pill");
    else if (shownMode === "home") pill = this._t("home");

    // Modusname und goldene Zeile
    const modeName = triggered ? this._t("alarm_title") : this._t(shownMode);
    let line;
    if (triggered) line = this._t("triggered_by", { n: a.trigger_source || "–" });
    else if (pending) line = this._t("pending", { s: countdown });
    else if (arming) line = this._t("arming", { s: countdown });
    else if (a.paused) line = this._t("paused", { t: mmss(pauseLeft) });
    else if (shownMode === "away" || shownMode === "night") {
      const n = sensors.filter((s) => (shownMode === "away" ? s.away : s.night)).length;
      line = this._t("sensors_armed", { n });
    } else if (shownMode === "home") line = this._t("cams_active");
    else line = this._t("all_off");

    // Großer Knopf
    const big = this._bigAction(state);
    const bigInner =
      arming || pending
        ? `<div class="num">${countdown}</div>`
        : `<ha-icon icon="${triggered ? BIG_ICONS.alarm : BIG_ICONS[shownMode]}"></ha-icon>`;
    const bigBtn = `<button class="big ${big ? "" : "idle"}" ${big ? `data-action="${big.action}"` : "disabled"}>${bigInner}</button>`;
    const hint = big ? `<div class="hint">${esc(this._t(big.hint))}</div>` : "";

    // Modusleiste
    const segs = ["home", "away", "night", "off"]
      .map((m) => {
        const active = !triggered && !pending && (arming ? m === targetMode : m === baseMode);
        return `<button class="seg ${active ? "active" : ""}" style="--c:${this._color(m)}" data-action="${SERVICE_OF_MODE[m]}" title="${esc(this._t(m))}">
                  <ha-icon icon="${ICONS[m]}"></ha-icon><span>${esc(this._t(m))}</span>
                </button>`;
      })
      .join("");

    // Fußzeile: offen-Status und Pause
    const open = a.open_sensors || [];
    const downAll = sensors.filter((s) => s.unavailable);
    const openTxt =
      [open.length ? this._t("n_open", { n: open.length }) : "", downAll.length ? this._t("n_down", { n: downAll.length }) : ""].filter(Boolean).join(" · ") ||
      this._t("all_closed");
    const canPause = ["armed_away", "armed_night"].includes(state);
    const pauseBtn = canPause
      ? a.paused
        ? `<button class="pill-btn" data-action="resume"><ha-icon icon="mdi:play"></ha-icon>${esc(this._t("pause_end"))}</button>`
        : `<button class="pill-btn" data-action="pause"><ha-icon icon="mdi:pause"></ha-icon>${esc(this._t("pause_for", { m: a.pause_minutes ?? 10 }))}</button>`
      : "";

    // Code-Eingabe
    const codeBlock = this._pendingAction
      ? `<div class="code">
           <input id="code" type="password" inputmode="numeric" autocomplete="off" placeholder="${esc(this._t("code_needed"))}" value="${esc(this._codeValue)}">
           <button class="action" data-code="ok">${esc(this._t("ok"))}</button>
           <button class="action ghost" data-code="back">${esc(this._t("back"))}</button>
         </div>`
      : "";

    // Rückfrage vor Nacht, wenn noch etwas offen ist
    let confirmBlock = "";
    if (this._confirmNight) {
      const problems = this._nightProblems(st);
      const chips = (list) => `<div class="open">${list.map((s) => `<span class="chip strong">${esc(s.name)}</span>`).join("")}</div>`;
      const stillOpen = problems.filter((s) => !s.unavailable);
      const down = problems.filter((s) => s.unavailable);
      confirmBlock = `<div class="confirm" role="alertdialog">
          ${problems.length ? "" : `<div class="ctitle"><ha-icon icon="mdi:check-circle"></ha-icon>${esc(this._t("night_closed"))}</div>`}
          ${stillOpen.length ? `<div class="ctitle"><ha-icon icon="mdi:alert"></ha-icon>${esc(this._t("night_open"))}</div>${chips(stillOpen)}<div class="cnote">${esc(this._t("night_note"))}</div>` : ""}
          ${down.length ? `<div class="ctitle down"><ha-icon icon="mdi:wifi-off"></ha-icon>${esc(this._t("down"))}</div>${chips(down)}<div class="cnote">${esc(this._t("down_note"))}</div>` : ""}
          <div class="cask">${esc(this._t(problems.length ? "night_ask" : "night_ask_closed"))}</div>
          <div class="cbtns">
            <button class="action" data-confirm="no">${esc(this._t("no"))}</button>
            <button class="action yes" data-confirm="yes">${esc(this._t("yes"))}</button>
          </div>
        </div>`;
    }

    // Hinweise
    const chipRow = (names) => `<div class="open">${names.map((n) => `<span class="chip strong">${esc(n)}</span>`).join("")}</div>`;
    const blockers = a.message_key === "away_blocked" ? a.away_blockers || [] : [];
    let msgBlock = "";
    let listsOpen = false; // offene Sensoren stehen schon im Hinweis
    if (this._error) {
      msgBlock = `<div class="msg err">${esc(this._error)}</div>`;
    } else if (triggered) {
      msgBlock = "";
    } else if (blockers.length) {
      if (!this._hideAway && !this._info) {
        const groups = [["close", "mdi:door-open"], ["lock", "mdi:lock-open-variant"], ["unavailable", "mdi:wifi-off"]]
          .map(([act, icon]) => [act, icon, blockers.filter((b) => b.action === act).map((b) => b.name)])
          .filter(([, , names]) => names.length)
          .map(([act, icon, names]) => `<div class="grp"><div class="glabel"><ha-icon icon="${icon}"></ha-icon>${esc(this._t(`away_${act}`))}</div>${chipRow(names)}</div>`)
          .join("");
        msgBlock = `<div class="confirm blocked" role="alert">
            <div class="ctitle"><ha-icon icon="mdi:shield-alert"></ha-icon><span>${esc(this._t("away_title"))}</span>
              <button class="close" data-hide="away" title="${esc(this._t("dismiss"))}" aria-label="${esc(this._t("dismiss"))}"><ha-icon icon="mdi:close"></ha-icon></button></div>
            ${groups}
          </div>`;
        listsOpen = true;
      }
    } else if (["still_open", "pause_over"].includes(a.message_key) && a.message_items?.length) {
      msgBlock = `<div class="confirm">
          <div class="ctitle"><ha-icon icon="mdi:alert"></ha-icon>${esc(this._t(a.message_key))}</div>
          ${chipRow(a.message_items)}
          <div class="cnote">${esc(this._t("after_close"))}</div>
        </div>`;
    } else if (a.message && !["away_blocked", "sensor_down"].includes(a.message_key)) {
      msgBlock = `<div class="msg">${esc(a.message)}</div>`;
    }

    // Offene Sensoren als Chips
    const inHint = msgBlock && ["still_open", "pause_over"].includes(a.message_key) ? a.message_items || [] : [];
    const openRest = open.filter((n) => !inHint.includes(n));
    const openBlock = openRest.length
      ? `<div class="open">${openRest.map((n) => `<span class="chip">${esc(n)}</span>`).join("")}</div>`
      : "";

    // Ausfälle: nicht doppelt zeigen, wenn sie schon in der Liste für Abwesend stehen
    const listed = listsOpen ? blockers.map((b) => b.name) : [];
    const issuesBlock = triggered || confirmBlock ? "" : this._issuesBlock(a, downAll.filter((s) => !listed.includes(s.name)));

    // Alle Sensoren (optional, aufklappbar)
    let allBlock = "";
    if (this._config.show_all_sensors && sensors.length) {
      const rows = sensors
        .map((s) => {
          const stTxt = s.unavailable ? this._t("unavailable") : s.open ? this._t("is_open") : this._t("closed");
          const cls = s.unavailable ? "na" : s.open ? "op" : "ok";
          const tags = [s.away ? this._t("watched_away") : "", s.night ? this._t("watched_night") : ""].filter(Boolean).join(" · ");
          return `<div class="row"><span>${esc(s.name)}<small>${esc(tags)}</small></span><span class="st ${cls}">${esc(stTxt)}</span></div>`;
        })
        .join("");
      allBlock = `<div class="all">
          <button class="toggle" data-toggle="all"><ha-icon icon="${this._showAll ? "mdi:chevron-up" : "mdi:chevron-down"}"></ha-icon>${esc(this._t("all_sensors"))} (${sensors.length})</button>
          ${this._showAll ? `<div class="list">${rows}</div>` : ""}
        </div>`;
    }

    const title = this._config.name || this._t("title");
    const logo = this._config.show_logo === false ? "" : `<img class="logo" src="${esc(this._config.logo || LOGO_URL)}" alt="">`;

    this.shadowRoot.innerHTML = `
      <style>${this._css()}</style>
      <ha-card class="${triggered ? "is-alarm" : ""} ${pending ? "is-pending" : ""}" style="--accent:${accent};--gold:${gold}">
        <div class="hero">
          <div class="brand">${logo}<div class="htitle">${esc(title)}</div></div>
          <div class="pill">${esc(pill)}</div>
        </div>
        <div class="mid">
          ${bigBtn}
          <div class="mode">${esc(modeName)}</div>
          <div class="line">${esc(line)}</div>
          ${hint}
        </div>
        <div class="body">
          ${confirmBlock}
          ${codeBlock}
          ${confirmBlock ? "" : msgBlock}
          ${issuesBlock}
          ${this._lightsBlock(a, state)}
          ${this._info ? "" : `<div class="segs">${segs}</div>`}
          <div class="foot">
            <span class="ostate ${open.length || downAll.length ? "has" : ""}">${esc(openTxt)}</span>
            ${pauseBtn}
          </div>
          ${confirmBlock || listsOpen ? "" : openBlock}
          ${allBlock}
          ${this._historyBlock(a, state)}
        </div>
      </ha-card>`;

    this._bind();
  }

  _bind() {
    const root = this.shadowRoot;
    root.querySelectorAll("[data-action]").forEach((el) =>
      el.addEventListener("click", (ev) => {
        ev.stopPropagation();
        this._request(el.dataset.action);
      })
    );
    root.querySelectorAll("[data-confirm]").forEach((el) =>
      el.addEventListener("click", (ev) => {
        ev.stopPropagation();
        this._confirmNight = null;
        if (el.dataset.confirm === "yes") return this._request("alarm_arm_night", true);
        this._render();
      })
    );
    const input = root.querySelector("#code");
    if (input) {
      input.addEventListener("input", (ev) => (this._codeValue = ev.target.value));
      input.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter") this._run(this._pendingAction, this._codeValue);
      });
    }
    root.querySelectorAll("[data-code]").forEach((el) =>
      el.addEventListener("click", (ev) => {
        ev.stopPropagation();
        if (el.dataset.code === "ok") this._run(this._pendingAction, this._codeValue);
        else {
          this._pendingAction = null;
          this._codeValue = "";
          this._error = "";
          this._render();
        }
      })
    );
    root.querySelectorAll("[data-hide]").forEach((el) =>
      el.addEventListener("click", (ev) => {
        ev.stopPropagation();
        if (el.dataset.hide === "lights") this._hideLights = true;
        else this._hideAway = true;
        this._render();
      })
    );
    root.querySelectorAll("[data-toggle]").forEach((el) =>
      el.addEventListener("click", (ev) => {
        ev.stopPropagation();
        if (el.dataset.toggle === "history") this._showHistory = !this._showHistory;
        else this._showAll = !this._showAll;
        this._render();
      })
    );
  }

  _css() {
    return `
      :host { display:block; }
      ha-card {
        background: linear-gradient(180deg, #1C1D21 0%, #16171A 100%);
        border: 2px solid var(--accent);
        border-radius: 22px;
        box-shadow: 0 0 18px -6px var(--accent);
        overflow: hidden;
        color: #EDEDED;
        transition: border-color .3s, box-shadow .3s;
      }
      ha-card.is-alarm { animation: pulse 1.2s ease-in-out infinite; }
      ha-card.is-alarm .big { animation: beat 1.2s ease-in-out infinite; }
      @keyframes pulse { 0%,100% { box-shadow: 0 0 10px -4px var(--accent); } 50% { box-shadow: 0 0 30px 2px var(--accent); } }
      @keyframes beat { 0%,100% { transform: scale(1); } 50% { transform: scale(1.05); } }
      button { font: inherit; cursor: pointer; }

      .hero {
        background: linear-gradient(135deg, #1D2636 0%, #141A26 55%, #0F131B 100%);
        border-bottom: 1px solid rgba(255,255,255,0.06);
        padding: 14px 18px;
        display:flex; align-items:center; justify-content:space-between; gap:12px;
      }
      .brand { display:flex; align-items:center; gap:10px; min-width:0; }
      .logo { width:30px; height:30px; flex:none; object-fit:contain; filter: drop-shadow(0 1px 3px rgba(0,0,0,.5)); }
      .htitle { font-size: 12px; letter-spacing: .16em; text-transform: uppercase; color: var(--gold); font-weight: 600; }
      .pill { font-size: 11.5px; padding: 4px 11px; border-radius: 999px; color: var(--accent);
        background: color-mix(in srgb, var(--accent) 16%, transparent);
        border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent); white-space: nowrap; }

      .mid { display:flex; flex-direction:column; align-items:center; padding: 18px 18px 4px; text-align:center; }
      .big {
        width: 108px; height: 108px; border-radius: 50%; padding: 0;
        display:flex; align-items:center; justify-content:center;
        background: radial-gradient(circle, color-mix(in srgb, var(--accent) 22%, #16171A) 0%, #16171A 70%);
        border: 3px solid var(--accent);
        box-shadow: 0 0 0 6px color-mix(in srgb, var(--accent) 10%, transparent), 0 0 24px -6px var(--accent);
        color: var(--accent);
        transition: transform .15s;
      }
      .big:not(.idle):active { transform: scale(0.96); }
      .big.idle { cursor: default; }
      .big ha-icon { --mdc-icon-size: 48px; color: var(--accent); }
      .big .num { font-size: 42px; font-weight: 200; line-height: 1; }
      .mode { font-size: 24px; font-weight: 600; margin-top: 12px; line-height: 1.15; }
      .line { font-size: 11.5px; letter-spacing: .12em; text-transform: uppercase; color: var(--gold); margin-top: 5px; }
      .hint { font-size: 11.5px; color: #8C8F96; margin-top: 8px; }

      .body { padding: 8px 16px 14px; display:flex; flex-direction:column; gap: 12px; }
      .segs { display:flex; gap: 4px; padding: 4px; background: #232428; border-radius: 16px; }
      .seg { flex:1; display:flex; flex-direction:column; align-items:center; gap: 3px;
        padding: 8px 2px 7px; border-radius: 12px; border: none; background: transparent;
        color: #9A9DA4; font-size: 11px; font-weight: 500; transition: background .2s; }
      .seg ha-icon { --mdc-icon-size: 21px; color: var(--c); }
      .seg.active { background: var(--c); color: #16171A; }
      .seg.active ha-icon { color: #16171A; }

      .foot { display:flex; align-items:center; justify-content:space-between; gap: 10px; min-height: 32px; }
      .ostate { font-size: 12.5px; color: #9A9DA4; }
      .ostate.has { color: #E8C27A; }
      .pill-btn { display:inline-flex; align-items:center; gap:6px; padding: 6px 12px; border-radius: 12px;
        background: transparent; border: 1px solid color-mix(in srgb, var(--gold) 55%, transparent);
        color: var(--gold); font-size: 12.5px; }
      .pill-btn ha-icon { --mdc-icon-size: 16px; }
      .lights { display:flex; justify-content:center; }
      .lstate { display:inline-flex; align-items:center; gap:6px; min-height: 31px; font-size: 12.5px; color: #C9CBD0; }
      .lstate ha-icon { --mdc-icon-size: 17px; }
      .lstate.ok { color: #7FD1AE; }
      .spin { animation: spin 1s linear infinite; }
      @keyframes spin { to { transform: rotate(360deg); } }

      .action { display:inline-flex; align-items:center; justify-content:center; gap:8px;
        padding: 12px 16px; border-radius: 14px; border: 1px solid rgba(255,255,255,0.12);
        background: rgba(255,255,255,0.06); color: #F5F5F5; font-size: 14px; font-weight: 500; }
      .action.ghost { background: transparent; }
      .code { display:flex; gap:8px; }
      .code input { flex:1; min-width:0; padding: 12px 14px; border-radius: 14px;
        border: 1px solid rgba(255,255,255,0.15); background: rgba(0,0,0,0.25); color:#F5F5F5; font-size: 16px; }
      .confirm { display:flex; flex-direction:column; gap:10px; padding: 14px; border-radius: 16px;
        background: color-mix(in srgb, var(--gold) 10%, transparent); border: 1px solid color-mix(in srgb, var(--gold) 55%, transparent); }
      .ctitle { display:flex; align-items:center; gap:8px; font-size: 14px; font-weight: 600; color: var(--gold); }
      .ctitle ha-icon { --mdc-icon-size: 20px; }
      .blocked { background: rgba(229,72,77,0.10); border-color: rgba(229,72,77,0.45); }
      .blocked .ctitle { color: #FF8A8E; }
      .ctitle.down { color: #FF8A8E; }
      .close { margin-left:auto; padding: 4px; border: none; background: none; color: #9A9DA4; display:inline-flex; }
      .grp { display:flex; flex-direction:column; gap: 6px; }
      .glabel { display:flex; align-items:center; gap: 6px; font-size: 12.5px; color: #C9CBD0; }
      .glabel ha-icon { --mdc-icon-size: 16px; color: #9A9DA4; }
      .chip.strong { font-size: 13px; font-weight: 600; padding: 5px 11px; color: var(--gold);
        background: color-mix(in srgb, var(--gold) 18%, #16171A); border-color: color-mix(in srgb, var(--gold) 60%, transparent); }
      .cask { font-size: 15px; font-weight: 600; }
      .cnote { font-size: 12px; line-height: 1.4; color: #9A9DA4; }
      .cbtns { display:flex; gap:8px; }
      .cbtns .action { flex:1; padding: 12px 8px; }
      .action.yes { background: var(--gold); border-color: var(--gold); color: #16171A; }
      .msg { font-size: 13px; line-height: 1.4; color: #E8C27A; padding: 10px 14px; border-radius: 14px;
        background: rgba(232,176,75,0.10); border: 1px solid rgba(232,176,75,0.30); }
      .msg.err { color: #FFB4B4; background: rgba(229,72,77,0.12); border-color: rgba(229,72,77,0.4); }
      .open { display:flex; flex-wrap:wrap; gap:6px; }
      .chip { font-size: 12px; padding: 4px 10px; border-radius: 999px;
        background: rgba(232,176,75,0.12); color: #E8C27A; border: 1px solid rgba(232,176,75,0.3); }
      .all .toggle { display:flex; align-items:center; gap:6px; background:none; border:none; color:#8C8F96; padding:0; font-size: 12.5px; }
      .all .toggle ha-icon { --mdc-icon-size: 18px; }
      .list { margin-top: 8px; display:flex; flex-direction:column; }
      .row { display:flex; justify-content:space-between; align-items:center; gap:12px; padding: 9px 0;
        border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 13.5px; color:#C9CBD0; }
      .row:last-child { border-bottom: none; }
      .row small { display:block; font-size: 11px; color:#6F737B; margin-top:2px; }
      .st { font-size: 12.5px; white-space: nowrap; }
      .st.ok { color: #7FD1AE; } .st.op { color: #E8C27A; } .st.na { color: #8C8F96; }
      @media (max-width: 420px) {
        .big { width: 96px; height: 96px; }
        .big ha-icon { --mdc-icon-size: 42px; }
        .mode { font-size: 22px; }
      }
    `;
  }
}

// Für Gäste: gleiche Anzeige, aber ohne Modusleiste
class DingoHomeGuardInfoCard extends DingoHomeGuardCard {
  get _info() {
    return true;
  }

  static async getConfigElement() {
    await DingoHomeGuardCard.getConfigElement();
    return document.createElement("dingo-home-guard-info-card-editor");
  }

  getCardSize() {
    return 5;
  }
}

// Schmale Leiste: links das Logo, rechts der Status. Reine Anzeige, nichts bedienbar.
class DingoHomeGuardBarCard extends DingoHomeGuardCard {
  static async getConfigElement() {
    await DingoHomeGuardCard.getConfigElement();
    return document.createElement("dingo-home-guard-bar-card-editor");
  }

  getCardSize() {
    return 1;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 4, rows: "auto" };
  }

  _status(st) {
    const a = st.attributes;
    const base = MODE_OF_STATE[a.base_mode] || MODE_OF_STATE[st.state];
    const red = this._color("alarm");
    if (st.state === "triggered")
      return { text: this._t("alarm_title"), sub: this._t("triggered_by", { n: a.trigger_source || "–" }), icon: BIG_ICONS.alarm, color: red, alarm: true };
    if (st.state === "pending" && base)
      return { text: this._t(base), sub: this._t("pending", { s: secondsUntil(a.countdown_until) }), icon: BIG_ICONS.alarm, color: red };
    if (st.state === "arming") {
      const mode = MODE_OF_STATE[a.target_mode] || "away";
      return { text: this._t(mode), sub: this._t("arming", { s: secondsUntil(a.countdown_until) }), icon: BIG_ICONS[mode], color: this._color(mode) };
    }
    if (!base) return { text: this._t("unavailable"), sub: "", icon: "mdi:wifi-off", color: "#8C8F96" }; // nie "Aus" vortäuschen
    const sub = a.paused ? this._t("paused", { t: mmss(secondsUntil(a.pause_until)) }) : "";
    return { text: this._t(base), sub, icon: BIG_ICONS[base], color: this._color(base) };
  }

  _render() {
    if (!this._hass) return;
    const st = this._hass.states[this._config.entity];
    const s = st ? this._status(st) : { text: this._t("no_entity"), sub: "", icon: "mdi:alert", color: "#8C8F96" };
    const logo = this._config.show_logo === false ? "" : `<img src="${esc(this._config.logo || LOGO_URL)}" alt="">`;
    const name = `<div class="name">${esc(this._config.name || this._t("title"))}</div>`;
    this.shadowRoot.innerHTML = `
      <style>
        :host { display:block; }
        ha-card { box-sizing:border-box; height:60px; padding:0; overflow:hidden;
          background: linear-gradient(135deg, #1D2636 0%, #141A26 55%, #0F131B 100%); color:#EDEDED;
          border:2px solid var(--accent); border-radius:20px; box-shadow:0 0 14px -6px var(--accent); transition: border-color .3s, box-shadow .3s; }
        .bar { box-sizing:border-box; height:100%; padding:0 16px; display:flex; align-items:center; gap:12px; }
        ha-card.is-alarm { animation: pulse 1.2s ease-in-out infinite; }
        @keyframes pulse { 0%,100% { box-shadow: 0 0 8px -4px var(--accent); } 50% { box-shadow: 0 0 24px 2px var(--accent); } }
        img { width:36px; height:36px; flex:none; object-fit:contain; filter: drop-shadow(0 1px 3px rgba(0,0,0,.5)); }
        .name { font-size:12px; letter-spacing:.16em; text-transform:uppercase; color:var(--gold); font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; min-width:0; }
        .state { margin-left:auto; flex:none; max-width:calc(100% - 60px); display:flex; align-items:center; gap:10px; min-width:0; color:var(--accent); }
        .state ha-icon { --mdc-icon-size:24px; flex:none; }
        .txt { min-width:0; text-align:right; line-height:1.2; }
        .txt div { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
        .main { font-size:17px; font-weight:600; }
        .sub { font-size:12px; color:#C9CBD0; }
      </style>
      <ha-card class="${s.alarm ? "is-alarm" : ""}" style="--accent:${s.color};--gold:${this._color("gold")}">
        <div class="bar">${logo}${name}
        <div class="state">
          <div class="txt"><div class="main">${esc(s.text)}</div>${s.sub ? `<div class="sub">${esc(s.sub)}</div>` : ""}</div>
          <ha-icon icon="${s.icon}"></ha-icon>
        </div></div>
      </ha-card>`;
  }
}

if (!customElements.get("dingo-home-guard-card")) {
  customElements.define("dingo-home-guard-card", DingoHomeGuardCard);
  customElements.define("dingo-home-guard-info-card", DingoHomeGuardInfoCard);
  customElements.define("dingo-home-guard-bar-card", DingoHomeGuardBarCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "dingo-home-guard-card",
    name: "Dingo Home Guard",
    description: "Steuerung für Dingo Home Guard: Modi, Pause, Countdown, Hinweise.",
    preview: true,
    documentationURL: "https://github.com/Dingosworld/dingo-home-guard",
  });
  window.customCards.push({
    type: "dingo-home-guard-info-card",
    name: "Dingo Home Guard Info",
    description: "Für Gäste: Status sehen, Alarm ausschalten, Pause, Alarmbeleuchtung. Ohne Moduswechsel.",
    preview: true,
    documentationURL: "https://github.com/Dingosworld/dingo-home-guard",
  });
  window.customCards.push({
    type: "dingo-home-guard-bar-card",
    name: "Dingo Home Guard Leiste",
    description: "Schmale Leiste: links das Logo, rechts der aktuelle Status. Reine Anzeige.",
    preview: true,
    documentationURL: "https://github.com/Dingosworld/dingo-home-guard",
  });
  console.info(`%c DINGO-HOME-GUARD-CARD %c ${CARD_VERSION} `, "background:#7FB8E6;color:#000", "background:#1C1D21;color:#fff");
}
