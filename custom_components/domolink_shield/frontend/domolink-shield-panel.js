(function () {
  function _esc(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function _svgIcon(name, color = "#38bdf8", size = 20) {
    const common = `width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0;filter:drop-shadow(0 0 6px ${color}40);"`;
    switch (name) {
      case "shieldLogo":
        return `<svg width="${size}" height="${size}" viewBox="0 0 36 36" fill="none" style="flex-shrink:0;">
          <rect x="1.5" y="1.5" width="33" height="33" rx="9" fill="#0b1120" stroke="#38bdf8" stroke-opacity="0.7" stroke-width="1.5"/>
          <path d="M5 10V6.5A1.5 1.5 0 0 1 6.5 5H10M26 5H29.5A1.5 1.5 0 0 1 31 6.5V10M31 26V29.5A1.5 1.5 0 0 1 29.5 31H26M10 31H6.5A1.5 1.5 0 0 1 5 29.5V26" stroke="#38bdf8" stroke-opacity="0.65" stroke-width="1.3" stroke-linecap="round"/>
          <path d="M18 7.5L26 11V17.5C26 22.8 22.4 27 18 28.8C13.6 27 10 22.8 10 17.5V11L18 7.5Z" fill="#0f172a" stroke="#22d3ee" stroke-width="1.7"/>
          <rect x="14.5" y="17" width="7" height="5.5" rx="1.4" fill="#10b981" fill-opacity="0.22" stroke="#10b981" stroke-width="1.5"/>
          <path d="M16 17V15.2A2 2 0 0 1 20 15.2V17" stroke="#10b981" stroke-width="1.5" stroke-linecap="round"/>
        </svg>`;
      case "score":
        return `<svg ${common}><path d="M12 2.5L19.5 5.8V11.8C19.5 16.8 16.2 20.6 12 22C7.8 20.6 4.5 16.8 4.5 11.8V5.8L12 2.5Z"/><path d="M8.8 12.2L11 14.4L15.5 9.8"/></svg>`;
      case "watchdog":
        return `<svg ${common}><circle cx="12" cy="12" r="2.2"/><path d="M7.8 16.2a6 6 0 0 1 0-8.4M16.2 7.8a6 6 0 0 1 0 8.4M4.9 19.1a10 10 0 0 1 0-14.2M19.1 4.9a10 10 0 0 1 0 14.2"/></svg>`;
      case "crowdsec":
        return `<svg ${common}><rect x="3" y="4" width="18" height="6" rx="2"/><rect x="3" y="14" width="18" height="6" rx="2"/><circle cx="7.5" cy="7" r="1" fill="${color}"/><circle cx="7.5" cy="17" r="1" fill="${color}"/><path d="M12 7h5M12 17h5"/></svg>`;
      case "fortressLock":
        return `<svg ${common}><rect x="5" y="11" width="14" height="10" rx="2.5"/><path d="M8 11V7.5a4 4 0 0 1 8 0V11"/><circle cx="12" cy="16" r="1.2" fill="${color}"/></svg>`;
      case "fortressUnlock":
        return `<svg ${common}><rect x="5" y="11" width="14" height="10" rx="2.5"/><path d="M8 11V7.5a4 4 0 0 1 7.6-1.7"/><circle cx="12" cy="16" r="1.2" fill="${color}"/></svg>`;
      case "audit":
        return `<svg ${common}><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/><path d="M8.5 11.2l1.7 1.7 3.5-3.5"/></svg>`;
      case "ban":
        return `<svg ${common}><circle cx="12" cy="12" r="9"/><path d="M5.7 5.7l12.6 12.6"/></svg>`;
      default:
        return "";
    }
  }

  class DomoLinkShieldPanel extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._hass = null;
      this._narrow = false;
      this._snap = null;
      this._busy = false;
      this._msg = "";
      this._lastFetch = 0;
    }

    set hass(hass) {
      this._hass = hass;
      const now = Date.now();
      if (hass && hass.callWS && now - this._lastFetch > 15000) {
        this._lastFetch = now;
        this._refresh();
      }
    }

    set narrow(val) {
      const next = Boolean(val);
      if (this._narrow !== next) {
        this._narrow = next;
        this._render();
      }
    }

    async _refresh() {
      if (!this._hass || !this._hass.callWS) return;
      try {
        this._snap = await this._hass.callWS({ type: "domolink_shield/get_snapshot" });
      } catch (err) {
        this._msg = (err && err.message) || "Erreur de chargement";
      }
      this._render();
    }

    async _call(payload, okMsg) {
      if (!this._hass || !this._hass.callWS || this._busy) return;
      this._busy = true;
      this._render();
      try {
        await this._hass.callWS(payload);
        this._msg = okMsg;
        this._snap = await this._hass.callWS({ type: "domolink_shield/get_snapshot" });
      } catch (err) {
        this._msg = (err && err.message) || "Commande refusée";
      } finally {
        this._busy = false;
        this._render();
      }
    }

    _render() {
      if (!this.shadowRoot) return;
      const s = this._snap;
      if (!s) {
        this.shadowRoot.innerHTML = `<div style="display:flex;align-items:center;gap:12px;padding:24px;font-family:system-ui;color:#e6edf3;background:#0b1120;min-height:100vh;">${_svgIcon("shieldLogo", "#38bdf8", 32)}<span>Chargement de DomoLink Shield... ${_esc(this._msg)}</span></div>`;
        return;
      }
      const probe = s.probe || {};
      const perim = s.perimeter || {};
      const findings = Array.isArray(s.findings) ? s.findings : [];
      const decisions = Array.isArray(perim.decisions) ? perim.decisions : [];
      const haBans = Array.isArray(s.ha_banned_ips) ? s.ha_banned_ips : [];

      const scoreNum = Number(s.score ?? 0);
      const scoreColor = scoreNum >= 80 ? "#10b981" : scoreNum >= 50 ? "#fbbf24" : "#f87171";
      const probeColor = probe.reachable ? "#10b981" : "#f87171";
      const perimColor = perim.configured ? (perim.online ? "#10b981" : "#f87171") : "#8b949e";
      const fortressColor = s.fortress_mode ? "#f87171" : "#38bdf8";

      this.shadowRoot.innerHTML = `
        <style>
          :host { display:block; background:radial-gradient(circle at top right, #111c33 0%, #0b1120 60%); color:#e6edf3; min-height:100vh; font-family:system-ui,-apple-system,sans-serif; padding:20px; box-sizing:border-box; }
          .wrap { max-width:1120px; margin:0 auto; display:flex; flex-direction:column; gap:16px; }
          .topbar { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; padding:14px 18px; background:rgba(15,23,42,0.85); border:1px solid rgba(56,189,248,0.22); border-radius:16px; backdrop-filter:blur(10px); }
          .brand { display:flex; align-items:center; gap:12px; }
          .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:12px; }
          .card { background:rgba(22,27,34,0.88); border:1px solid rgba(56,189,248,0.14); border-radius:14px; padding:16px; transition:border-color .2s ease; }
          .card:hover { border-color:rgba(56,189,248,0.35); }
          .card-head { display:flex; align-items:center; justify-content:space-between; gap:8px; }
          .sub { color:#8b949e; font-size:12px; }
          .kpi { font-size:24px; font-weight:800; margin-top:8px; letter-spacing:-0.01em; }
          button { display:inline-flex; align-items:center; gap:8px; padding:9px 14px; border-radius:10px; border:1px solid rgba(56,189,248,0.25); background:#162032; color:#e6edf3; cursor:pointer; font-weight:600; font-size:13px; }
          button:hover:not(:disabled) { border-color:#38bdf8; background:#1c2940; }
          button.primary { background:#065f46; border-color:#10b981; }
          button.danger { background:#991b1b; border-color:#ef4444; }
          button:disabled { opacity:.5; cursor:not-allowed; }
          input { background:#0b1120; color:#e6edf3; border:1px solid rgba(56,189,248,0.22); border-radius:8px; padding:8px 11px; min-width:220px; }
          .pill { display:inline-block; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700; text-transform:uppercase; }
          .critical { background:rgba(248,113,113,.18); color:#f87171; border:1px solid rgba(248,113,113,.3); }
          .warning { background:rgba(251,191,36,.18); color:#fbbf24; border:1px solid rgba(251,191,36,.3); }
          .ok { background:rgba(16,185,129,.18); color:#34d399; border:1px solid rgba(16,185,129,.3); }
          .section-title { display:flex; align-items:center; gap:8px; font-weight:700; font-size:15px; }
        </style>
        <div class="wrap">
          <div class="topbar">
            <div class="brand">
              ${this._narrow ? `<ha-menu-button id="menu-btn"></ha-menu-button>` : ""}
              ${_svgIcon("shieldLogo", "#38bdf8", 38)}
              <div>
                <h2 style="margin:0;font-size:19px;display:flex;align-items:center;gap:8px;">DomoLink Shield <span class="sub">v${_esc(s.version)}</span></h2>
                <div class="sub">Supervision sécurité Home Assistant, Watchdog externe &amp; Barricade Freebox Ultra</div>
              </div>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button id="btn-audit" ${this._busy ? "disabled" : ""}>${_svgIcon("audit", "#38bdf8", 16)} Lancer audit</button>
              ${
                s.fortress_mode
                  ? `<button class="primary" id="btn-release" ${this._busy ? "disabled" : ""}>${_svgIcon("fortressUnlock", "#34d399", 16)} Libérer Forteresse</button>`
                  : `<button class="danger" id="btn-lock" ${this._busy ? "disabled" : ""}>${_svgIcon("fortressLock", "#fca5a5", 16)} Mode Forteresse</button>`
              }
            </div>
          </div>

          ${this._msg ? `<div class="card" style="padding:10px 14px;border-color:rgba(56,189,248,0.4);">${_esc(this._msg)}</div>` : ""}

          <div class="grid">
            <div class="card">
              <div class="card-head"><span class="sub">Score Sécurité</span>${_svgIcon("score", scoreColor, 20)}</div>
              <div class="kpi" style="color:${scoreColor};">${_esc(s.score)} / 100</div>
              <div class="sub">${findings.length} point(s) relevé(s)</div>
            </div>
            <div class="card">
              <div class="card-head"><span class="sub">Watchdog URL Externe</span>${_svgIcon("watchdog", probeColor, 20)}</div>
              <div class="kpi" style="color:${probeColor};">${probe.reachable ? "En ligne" : "Injoignable"}</div>
              <div class="sub">${probe.latency_ms != null ? `${_esc(probe.latency_ms)} ms` : _esc(probe.error || "—")}${probe.cert_days_left != null ? ` • TLS ${_esc(probe.cert_days_left)}j` : ""}</div>
            </div>
            <div class="card">
              <div class="card-head"><span class="sub">Périmètre CrowdSec</span>${_svgIcon("crowdsec", perimColor, 20)}</div>
              <div class="kpi" style="color:${perimColor};">${perim.configured ? (perim.online ? "Actif" : "Hors ligne") : "Non configuré"}</div>
              <div class="sub">${_esc(perim.decisions_count || 0)} ban(s) CrowdSec • ${_esc(haBans.length)} ban(s) HA</div>
            </div>
            <div class="card">
              <div class="card-head"><span class="sub">Mode Forteresse (NAT Box)</span>${_svgIcon(s.fortress_mode ? "fortressLock" : "fortressUnlock", fortressColor, 20)}</div>
              <div class="kpi" style="color:${fortressColor};">${s.fortress_mode ? "Verrouillé" : "Normal"}</div>
              <div class="sub">${s.box_bridge_available ? "Pont DomoLink-Box connecté" : "DomoLink-Box non détecté"}</div>
            </div>
          </div>

          <div class="card">
            <div class="section-title">${_svgIcon("audit", "#38bdf8", 18)}<span>Audit de posture (${findings.length})</span></div>
            <div style="margin-top:12px;display:flex;flex-direction:column;gap:8px;">
              ${
                findings.length === 0
                  ? '<div class="pill ok">Aucun problème détecté</div>'
                  : findings
                      .map(
                        (f) => `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:10px 12px;background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.05);border-radius:10px;">
                          <div><strong>${_esc(f.translation_key)}</strong><div class="sub">${_esc(f.detail)}</div></div>
                          <span class="pill ${_esc(f.severity)}">${_esc(f.severity)} (-${_esc(f.weight)})</span>
                        </div>`
                      )
                      .join("")
              }
            </div>
          </div>

          <div class="card">
            <div class="section-title">${_svgIcon("ban", "#f87171", 18)}<span>Bannissements actifs (${haBans.length + decisions.length})</span></div>
            ${
              perim.can_write_bans
                ? `<div style="display:flex;gap:8px;margin-top:12px;flex-wrap:wrap;">
                    <input id="inp-ban-ip" type="text" placeholder="IP à bannir (ex: 203.0.113.5)" />
                    <button class="danger" id="btn-ban-ip" ${this._busy ? "disabled" : ""}>Bannir sur CrowdSec</button>
                  </div>`
                : ""
            }
            <div class="sub" style="margin-top:10px;line-height:1.6;">
              HA ip_bans.yaml : ${haBans.length ? _esc(haBans.join(", ")) : "Aucune"}<br/>
              CrowdSec LAPI : ${decisions.length ? _esc(decisions.map((d) => `${d.value} (${d.scenario})`).join(", ")) : "Aucune"}
            </div>
          </div>
        </div>
      `;

      const sr = this.shadowRoot;
      const menuBtn = sr.getElementById("menu-btn");
      if (menuBtn) {
        menuBtn.hass = this._hass;
        menuBtn.narrow = this._narrow;
      }
      const bAudit = sr.getElementById("btn-audit");
      if (bAudit) bAudit.onclick = () => this._call({ type: "domolink_shield/run_audit" }, "Audit terminé");
      const bLock = sr.getElementById("btn-lock");
      if (bLock) bLock.onclick = () => this._call({ type: "domolink_shield/lockdown", reason: "panel" }, "Mode Forteresse activé");
      const bRel = sr.getElementById("btn-release");
      if (bRel) bRel.onclick = () => this._call({ type: "domolink_shield/release", reason: "panel" }, "Mode Forteresse libéré");
      const bBan = sr.getElementById("btn-ban-ip");
      if (bBan) {
        bBan.onclick = () => {
          const ip = (sr.getElementById("inp-ban-ip")?.value || "").trim();
          if (ip) this._call({ type: "domolink_shield/ban_ip", ip }, `IP ${ip} bannie sur CrowdSec`);
        };
      }
    }
  }

  if (!customElements.get("domolink-shield-panel")) {
    customElements.define("domolink-shield-panel", DomoLinkShieldPanel);
  }
})();
