(function () {
  function _esc(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  class DomoLinkShieldPanel extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._hass = null;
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
        this.shadowRoot.innerHTML = `<div style="padding:24px;font-family:system-ui;color:#e6edf3;background:#0d1117;min-height:100vh;">🛡️ Chargement de DomoLink Shield... ${_esc(this._msg)}</div>`;
        return;
      }
      const probe = s.probe || {};
      const perim = s.perimeter || {};
      const findings = Array.isArray(s.findings) ? s.findings : [];
      const decisions = Array.isArray(perim.decisions) ? perim.decisions : [];
      const haBans = Array.isArray(s.ha_banned_ips) ? s.ha_banned_ips : [];

      this.shadowRoot.innerHTML = `
        <style>
          :host { display:block; background:#0d1117; color:#e6edf3; min-height:100vh; font-family:system-ui,-apple-system,sans-serif; padding:20px; }
          .wrap { max-width:1100px; margin:0 auto; display:flex; flex-direction:column; gap:16px; }
          .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; }
          .card { background:#161b22; border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:16px; }
          .sub { color:#8b949e; font-size:12px; }
          .kpi { font-size:26px; font-weight:800; margin-top:4px; }
          button { padding:8px 14px; border-radius:10px; border:1px solid rgba(255,255,255,0.14); background:#21262d; color:#e6edf3; cursor:pointer; font-weight:600; }
          button.primary { background:#238636; border-color:#2ea043; }
          button.danger { background:#b91c1c; border-color:#dc2626; }
          button:disabled { opacity:.5; cursor:not-allowed; }
          input { background:#0d1117; color:#e6edf3; border:1px solid rgba(255,255,255,0.14); border-radius:8px; padding:7px 10px; }
          .pill { display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; }
          .critical { background:rgba(248,113,113,.2); color:#f87171; }
          .warning { background:rgba(251,191,36,.2); color:#fbbf24; }
          .ok { background:rgba(52,211,153,.2); color:#34d399; }
        </style>
        <div class="wrap">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
            <div>
              <h2 style="margin:0;">🛡️ DomoLink Shield <span class="sub">v${_esc(s.version)}</span></h2>
              <div class="sub">Supervision sécurité Home Assistant, Watchdog externe &amp; Barricade Freebox Ultra</div>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button id="btn-audit" ${this._busy ? "disabled" : ""}>🔍 Lancer audit</button>
              ${
                s.fortress_mode
                  ? `<button class="primary" id="btn-release" ${this._busy ? "disabled" : ""}>🔓 Libérer Forteresse</button>`
                  : `<button class="danger" id="btn-lock" ${this._busy ? "disabled" : ""}>🔒 Mode Forteresse</button>`
              }
            </div>
          </div>

          ${this._msg ? `<div class="card" style="padding:10px 14px;">${_esc(this._msg)}</div>` : ""}

          <div class="grid">
            <div class="card">
              <div class="sub">Score Sécurité</div>
              <div class="kpi">${_esc(s.score)} / 100</div>
              <div class="sub">${findings.length} point(s) relevé(s)</div>
            </div>
            <div class="card">
              <div class="sub">Watchdog URL Externe</div>
              <div class="kpi">${probe.reachable ? "● En ligne" : "● Injoignable"}</div>
              <div class="sub">${probe.latency_ms != null ? `${_esc(probe.latency_ms)} ms` : _esc(probe.error || "—")}${probe.cert_days_left != null ? ` • TLS ${_esc(probe.cert_days_left)}j` : ""}</div>
            </div>
            <div class="card">
              <div class="sub">Périmètre CrowdSec</div>
              <div class="kpi">${perim.configured ? (perim.online ? "● Actif" : "● Hors ligne") : "Non configuré"}</div>
              <div class="sub">${_esc(perim.decisions_count || 0)} ban(s) CrowdSec • ${_esc(haBans.length)} ban(s) HA</div>
            </div>
            <div class="card">
              <div class="sub">Mode Forteresse (NAT Box)</div>
              <div class="kpi">${s.fortress_mode ? "🔒 Verrouillé" : "🔓 Normal"}</div>
              <div class="sub">${s.box_bridge_available ? "Pont DomoLink-Box connecté" : "DomoLink-Box non détecté"}</div>
            </div>
          </div>

          <div class="card">
            <strong>📋 Audit de posture (${findings.length})</strong>
            <div style="margin-top:10px;display:flex;flex-direction:column;gap:8px;">
              ${
                findings.length === 0
                  ? '<div class="pill ok">✓ Aucun problème détecté</div>'
                  : findings
                      .map(
                        (f) => `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px 10px;background:rgba(255,255,255,0.03);border-radius:10px;">
                          <div><strong>${_esc(f.translation_key)}</strong><div class="sub">${_esc(f.detail)}</div></div>
                          <span class="pill ${_esc(f.severity)}">${_esc(f.severity)} (-${_esc(f.weight)})</span>
                        </div>`
                      )
                      .join("")
              }
            </div>
          </div>

          <div class="card">
            <strong>⛔ Bannissements actifs (${haBans.length + decisions.length})</strong>
            ${
              perim.can_write_bans
                ? `<div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
                    <input id="inp-ban-ip" type="text" placeholder="IP à bannir (ex: 203.0.113.5)" />
                    <button class="danger" id="btn-ban-ip" ${this._busy ? "disabled" : ""}>Bannir sur CrowdSec</button>
                  </div>`
                : ""
            }
            <div class="sub" style="margin-top:10px;">
              HA ip_bans.yaml : ${haBans.length ? _esc(haBans.join(", ")) : "Aucune"}<br/>
              CrowdSec LAPI : ${decisions.length ? _esc(decisions.map((d) => `${d.value} (${d.scenario})`).join(", ")) : "Aucune"}
            </div>
          </div>
        </div>
      `;

      const sr = this.shadowRoot;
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
