/*
 * Dingo Alarmpanel Card
 * Dashboard-Karte für die Integration "Dingo Alarmpanel".
 * Wird von der Integration automatisch geladen (kein extra Download).
 */

const CARD_VERSION = "0.2.0";

const DEFAULT_COLORS = {
  color_home: "#7FD1AE",
  color_away: "#7FB8E6",
  color_night: "#A99BFF",
  color_off: "#E0795B",
  color_alarm: "#E5484D",
};

const TEXTS = {
  de: {
    mode: "Modus",
    home: "Home", away: "Abwesend", night: "Nacht", off: "Aus",
    armed: "scharf", disarmed: "unscharf", home_sub: "Kameras aktiv, keine Sensorüberwachung",
    arming: "wird scharf in", pending: "Alarm in", seconds: "s",
    triggered: "ALARM", triggered_by: "Ausgelöst durch",
    cancel: "Abbrechen", alarm_off: "Alarm aus",
    pause: "Pause", pause_for: "Pause ({m} Min)", pause_end: "Pause beenden", paused: "Pause · noch",
    open: "Offen", all_sensors: "Alle Sensoren", closed: "zu", is_open: "offen", unavailable: "nicht erreichbar",
    watched_away: "Abwesend", watched_night: "Nacht",
    code: "Code", ok: "OK", back: "Zurück", code_needed: "Bitte Code eingeben",
    no_entity: "Entität nicht gefunden",
  },
  en: {
    mode: "Mode",
    home: "Home", away: "Away", night: "Night", off: "Off",
    armed: "armed", disarmed: "disarmed", home_sub: "Cameras active, no sensor monitoring",
    arming: "arming in", pending: "Alarm in", seconds: "s",
    triggered: "ALARM", triggered_by: "Triggered by",
    cancel: "Cancel", alarm_off: "Alarm off",
    pause: "Pause", pause_for: "Pause ({m} min)", pause_end: "End pause", paused: "Paused · ",
    open: "Open", all_sensors: "All sensors", closed: "closed", is_open: "open", unavailable: "unavailable",
    watched_away: "Away", watched_night: "Night",
    code: "Code", ok: "OK", back: "Back", code_needed: "Please enter code",
    no_entity: "Entity not found",
  },
};

const MODE_OF_STATE = {
  armed_home: "home",
  armed_away: "away",
  armed_night: "night",
  disarmed: "off",
};

const ICONS = {
  home: "mdi:home-variant",
  away: "mdi:shield-lock",
  night: "mdi:moon-waning-crescent",
  off: "mdi:shield-off-outline",
  alarm: "mdi:alarm-light",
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

class DingoAlarmpanelCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._hass = null;
    this._timer = null;
    this._pendingAction = null; // wartet auf Code: {service, domain, data}
    this._codeValue = "";
    this._error = "";
    this._showAll = false;
    this._lastKey = "";
  }

  static getStubConfig(hass) {
    const found = Object.keys(hass?.states || {}).find((e) => e.startsWith("alarm_control_panel.dingo_alarmpanel"));
    return { entity: found || "alarm_control_panel.dingo_alarmpanel" };
  }

  static getConfigForm() {
    return {
      schema: [
        { name: "entity", required: true, selector: { entity: { domain: "alarm_control_panel", integration: "dingo_alarmpanel" } } },
        { name: "name", selector: { text: {} } },
        { name: "show_all_sensors", selector: { boolean: {} } },
        {
          type: "expandable",
          name: "",
          title: "Farben / Colors",
          schema: [
            { name: "color_home", selector: { text: {} } },
            { name: "color_away", selector: { text: {} } },
            { name: "color_night", selector: { text: {} } },
            { name: "color_off", selector: { text: {} } },
            { name: "color_alarm", selector: { text: {} } },
          ],
        },
      ],
      computeLabel: (s) =>
        ({
          entity: "Alarmpanel",
          name: "Name (optional)",
          show_all_sensors: "Liste aller Sensoren anzeigen / Show all sensors",
          color_home: "Farbe Home (#7FD1AE)",
          color_away: "Farbe Abwesend (#7FB8E6)",
          color_night: "Farbe Nacht (#A99BFF)",
          color_off: "Farbe Aus (#E0795B)",
          color_alarm: "Farbe Alarm (#E5484D)",
        }[s.name] ?? s.name),
    };
  }

  setConfig(config) {
    if (!config || !config.entity) throw new Error("entity fehlt / entity missing");
    this._config = { ...DEFAULT_COLORS, ...config };
    this._lastKey = "";
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const st = hass.states[this._config.entity];
    const key = st ? `${st.state}|${st.last_updated}` : "none";
    if (key !== this._lastKey) {
      this._lastKey = key;
      this._render();
    }
  }

  getCardSize() {
    return 5;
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
  _t(key) {
    const lang = (this._hass?.locale?.language || this._hass?.language || "en").toLowerCase().startsWith("de") ? "de" : "en";
    return TEXTS[lang][key] ?? TEXTS.en[key] ?? key;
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
    const st = this._hass.states[this._config.entity];
    const domain = ["pause", "resume", "cancel"].includes(action) ? "dingo_alarmpanel" : "alarm_control_panel";
    const data = { entity_id: this._config.entity };
    if (code) data.code = code;
    this._error = "";
    try {
      await this._hass.callService(domain, action, data);
      this._pendingAction = null;
      this._codeValue = "";
    } catch (err) {
      this._error = err?.message || String(err);
    }
    this._render();
  }

  _request(action) {
    const st = this._hass.states[this._config.entity];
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

    const shownMode = arming ? targetMode : baseMode;
    const accent = triggered || pending ? this._color("alarm") : this._color(shownMode);

    // Kopfzeile
    let title = this._t(shownMode);
    let sub = "";
    if (triggered) {
      title = this._t("triggered");
      sub = `${this._t("triggered_by")}: ${a.trigger_source || "–"}`;
    } else if (pending) {
      sub = `${this._t("pending")} ${countdown} ${this._t("seconds")} · ${a.trigger_source || ""}`;
    } else if (arming) {
      sub = `${this._t("arming")} ${countdown} ${this._t("seconds")}`;
    } else if (a.paused) {
      sub = `${this._t("paused")} ${mmss(pauseLeft)}`;
    } else if (shownMode === "home") {
      sub = this._t("home_sub");
    } else if (shownMode === "off") {
      sub = this._t("disarmed");
    } else {
      sub = this._t("armed");
    }
    const icon = triggered || pending ? ICONS.alarm : ICONS[shownMode];

    // Countdown-Block
    const countdownBlock =
      arming || pending
        ? `<div class="countdown" style="--c:${accent}">
             <div class="big">${countdown}<span>${esc(this._t("seconds"))}</span></div>
             <button class="action" data-action="cancel">${esc(this._t("cancel"))}</button>
           </div>`
        : "";

    // Alarm-Block
    const alarmBlock = triggered
      ? `<button class="action alarm" data-action="alarm_disarm">${esc(this._t("alarm_off"))}</button>`
      : "";

    // Modus-Tasten
    const modes = ["home", "away", "night", "off"];
    const buttons = modes
      .map((m) => {
        const active = !triggered && !pending && (arming ? m === targetMode : m === baseMode);
        const c = this._color(m);
        return `<button class="mode ${active ? "active" : ""}" style="--c:${c}" data-action="${SERVICE_OF_MODE[m]}">
                  <ha-icon icon="${ICONS[m]}"></ha-icon><span>${esc(this._t(m))}</span>
                </button>`;
      })
      .join("");

    // Pause
    const canPause = ["armed_away", "armed_night"].includes(state);
    const pauseBtn = canPause
      ? a.paused
        ? `<button class="action wide" data-action="resume"><ha-icon icon="mdi:play"></ha-icon>${esc(this._t("pause_end"))}</button>`
        : `<button class="action wide" data-action="pause"><ha-icon icon="mdi:pause"></ha-icon>${esc(this._t("pause_for").replace("{m}", a.pause_minutes ?? 10))}</button>`
      : "";

    // Code-Eingabe
    const codeBlock = this._pendingAction
      ? `<div class="code">
           <input id="code" type="password" inputmode="numeric" autocomplete="off" placeholder="${esc(this._t("code_needed"))}" value="${esc(this._codeValue)}">
           <button class="action" data-code="ok">${esc(this._t("ok"))}</button>
           <button class="action ghost" data-code="back">${esc(this._t("back"))}</button>
         </div>`
      : "";

    // Hinweise
    const msg = this._error || (triggered ? "" : a.message);
    const msgBlock = msg ? `<div class="msg ${this._error ? "err" : ""}">${esc(msg)}</div>` : "";

    // Offene Sensoren
    const open = a.open_sensors || [];
    const openBlock = open.length
      ? `<div class="open"><div class="label">${esc(this._t("open"))}</div>${open
          .map((n) => `<span class="chip">${esc(n)}</span>`)
          .join("")}</div>`
      : "";

    // Alle Sensoren (optional, aufklappbar)
    let allBlock = "";
    if (this._config.show_all_sensors && Array.isArray(a.sensor_list) && a.sensor_list.length) {
      const rows = a.sensor_list
        .map((s) => {
          const stTxt = s.unavailable ? this._t("unavailable") : s.open ? this._t("is_open") : this._t("closed");
          const cls = s.unavailable ? "na" : s.open ? "op" : "ok";
          const tags = [s.away ? this._t("watched_away") : "", s.night ? this._t("watched_night") : ""].filter(Boolean).join(" · ");
          return `<div class="row"><span>${esc(s.name)}<small>${esc(tags)}</small></span><span class="st ${cls}">${esc(stTxt)}</span></div>`;
        })
        .join("");
      allBlock = `<div class="all">
          <button class="toggle" data-toggle="all"><ha-icon icon="${this._showAll ? "mdi:chevron-up" : "mdi:chevron-down"}"></ha-icon>${esc(this._t("all_sensors"))} (${a.sensor_list.length})</button>
          ${this._showAll ? `<div class="list">${rows}</div>` : ""}
        </div>`;
    }

    const name = this._config.name ? `<div class="name">${esc(this._config.name)}</div>` : "";

    this.shadowRoot.innerHTML = `
      <style>${this._css()}</style>
      <ha-card class="${triggered ? "is-alarm" : ""} ${pending ? "is-pending" : ""}" style="--accent:${accent}">
        ${name}
        <div class="head">
          <div class="txt">
            <div class="label">${esc(this._t("mode"))}</div>
            <div class="title">${esc(title)}</div>
            <div class="sub">${esc(sub)}</div>
          </div>
          <div class="badge"><ha-icon icon="${icon}"></ha-icon></div>
        </div>
        ${countdownBlock}
        ${alarmBlock}
        ${codeBlock}
        ${msgBlock}
        <div class="modes">${buttons}</div>
        ${pauseBtn}
        ${openBlock}
        ${allBlock}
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
    const toggle = root.querySelector("[data-toggle]");
    if (toggle)
      toggle.addEventListener("click", (ev) => {
        ev.stopPropagation();
        this._showAll = !this._showAll;
        this._render();
      });
  }

  _css() {
    return `
      :host { display:block; }
      ha-card {
        background: linear-gradient(180deg, #1C1D21 0%, #16171A 100%);
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 22px;
        box-shadow: none;
        padding: 18px;
        color: #F5F5F5;
        display: flex; flex-direction: column; gap: 14px;
        transition: background .3s, border-color .3s;
      }
      ha-card.is-alarm {
        background: linear-gradient(180deg, rgba(229,72,77,0.35) 0%, rgba(229,72,77,0.18) 100%);
        border-color: rgba(229,72,77,0.8);
        animation: pulse 1.4s ease-in-out infinite;
      }
      ha-card.is-pending { border-color: color-mix(in srgb, var(--accent) 70%, transparent); }
      @keyframes pulse { 0%,100% { box-shadow: 0 0 0 0 rgba(229,72,77,0.0); } 50% { box-shadow: 0 0 24px 2px rgba(229,72,77,0.45); } }
      .name { font-size: 11px; letter-spacing: .14em; text-transform: uppercase; color: #8C8F96; }
      .head { display:flex; align-items:center; justify-content:space-between; gap:12px; }
      .label { font-size: 12px; color: #8C8F96; }
      .title { font-size: 32px; font-weight: 300; line-height: 1.15; color: var(--accent); }
      .sub { font-size: 12.5px; color: #A3A6AD; margin-top: 4px; }
      .badge { width:56px; height:56px; border-radius:50%; flex:none;
        background: color-mix(in srgb, var(--accent) 16%, transparent);
        display:flex; align-items:center; justify-content:center; }
      .badge ha-icon { --mdc-icon-size: 28px; color: var(--accent); }
      .modes { display:grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
      button { font: inherit; cursor: pointer; }
      .mode {
        display:flex; flex-direction:column; align-items:center; gap:6px;
        padding: 14px 4px 12px; border-radius: 18px;
        background: linear-gradient(180deg, #1C1D21 0%, #16171A 100%);
        border: 1px solid rgba(255,255,255,0.07);
        color: #C9CBD0; font-size: 12.5px; font-weight: 500;
      }
      .mode ha-icon { --mdc-icon-size: 22px; color: #9A9DA4; }
      .mode.active {
        background: color-mix(in srgb, var(--c) 16%, transparent);
        border-color: color-mix(in srgb, var(--c) 60%, transparent);
        color: var(--c);
      }
      .mode.active ha-icon { color: var(--c); }
      .action {
        display:inline-flex; align-items:center; justify-content:center; gap:8px;
        padding: 12px 16px; border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.12);
        background: rgba(255,255,255,0.06); color: #F5F5F5; font-size: 14px; font-weight: 500;
      }
      .action ha-icon { --mdc-icon-size: 20px; }
      .action.wide { width: 100%; }
      .action.ghost { background: transparent; }
      .action.alarm { width:100%; background: #E5484D; border-color: #E5484D; font-size: 16px; padding: 14px; }
      .countdown { display:flex; align-items:center; justify-content:space-between; gap:12px;
        padding: 12px 16px; border-radius: 18px;
        background: color-mix(in srgb, var(--c) 12%, transparent);
        border: 1px solid color-mix(in srgb, var(--c) 45%, transparent); }
      .countdown .big { font-size: 44px; font-weight: 200; color: var(--c); line-height: 1; }
      .countdown .big span { font-size: 16px; color: #A3A6AD; margin-left: 4px; }
      .code { display:flex; gap:8px; }
      .code input { flex:1; min-width:0; padding: 12px 14px; border-radius: 14px;
        border: 1px solid rgba(255,255,255,0.15); background: rgba(0,0,0,0.25); color:#F5F5F5; font-size: 16px; }
      .msg { font-size: 13px; line-height: 1.4; color: #E8C27A; padding: 10px 14px; border-radius: 14px;
        background: rgba(232,176,75,0.10); border: 1px solid rgba(232,176,75,0.30); }
      .msg.err { color: #FFB4B4; background: rgba(229,72,77,0.12); border-color: rgba(229,72,77,0.4); }
      .open { display:flex; flex-wrap:wrap; align-items:center; gap:6px; }
      .open .label { margin-right: 4px; }
      .chip { font-size: 12px; padding: 4px 10px; border-radius: 999px;
        background: rgba(232,176,75,0.12); color: #E8C27A; border: 1px solid rgba(232,176,75,0.3); }
      .all .toggle { display:flex; align-items:center; gap:6px; background:none; border:none; color:#8C8F96; padding:0; font-size: 12.5px; }
      .all .toggle ha-icon { --mdc-icon-size: 18px; }
      .list { margin-top: 8px; display:flex; flex-direction:column; }
      .row { display:flex; justify-content:space-between; align-items:center; gap:12px; padding: 9px 0;
        border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 13.5px; color:#C9CBD0; }
      .row:last-child { border-bottom: none; }
      .row small { display:block; font-size: 11px; color:#6F737B; margin-top:2px; }
      .st { font-size: 12.5px; }
      .st.ok { color: #7FD1AE; } .st.op { color: #E8C27A; } .st.na { color: #8C8F96; }
      @media (max-width: 420px) {
        .title { font-size: 26px; }
        .mode { padding: 12px 2px 10px; font-size: 11.5px; }
      }
    `;
  }
}

if (!customElements.get("dingo-alarmpanel-card")) {
  customElements.define("dingo-alarmpanel-card", DingoAlarmpanelCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "dingo-alarmpanel-card",
    name: "Dingo Alarmpanel",
    description: "Steuerung für Dingo Alarmpanel: Modi, Pause, Countdown, Hinweise.",
    preview: true,
    documentationURL: "https://github.com/Dingosworld/dingo-alarmpanel",
  });
  console.info(`%c DINGO-ALARMPANEL-CARD %c ${CARD_VERSION} `, "background:#7FB8E6;color:#000", "background:#1C1D21;color:#fff");
}
