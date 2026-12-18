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
      case "settings":
        return `<svg ${common}><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1Z"/></svg>`;
      case "book":
        return `<svg ${common}><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>`;
      case "box":
        return `<svg ${common}><rect x="2" y="7" width="20" height="10" rx="2"/><circle cx="7" cy="12" r="1" fill="${color}"/><circle cx="11" cy="12" r="1" fill="${color}"/><path d="M15 12h3"/></svg>`;
      case "bell":
        return `<svg ${common}><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>`;
      case "history":
        return `<svg ${common}><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 14"/></svg>`;
      case "dns":
        return `<svg ${common}><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 11v6c0 1.66 3.58 3 8 3s8-1.34 8-3v-6"/></svg>`;
      default:
        return "";
    }
  }

  function _statusBadge(label, state) {
    // state: "online" | "offline" | "warn" | "unconfigured"
    const cls = state === "online" ? "ok" : state === "offline" ? "critical" : state === "warn" ? "warning" : "muted";
    return `<span class="status-badge ${cls}"><span class="dot"></span>${_esc(label)}</span>`;
  }

  class DomoLinkShieldPanel extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._hass = null;
      this._narrow = false;
      this._tab = "overview";
      this._snap = null;
      this._busy = false;
      this._msg = "";
      this._lastFetch = 0;
    }

    set hass(hass) {
      this._hass = hass;
      const now = Date.now();
      if (hass && hass.callWS && (!this._snap || (this._tab !== "settings" && now - this._lastFetch > 15000))) {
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
        const res = await this._hass.callWS(payload);
        this._msg = okMsg;
        if (res && res.score !== undefined) {
          this._snap = res;
        } else {
          this._snap = await this._hass.callWS({ type: "domolink_shield/get_snapshot" });
        }
      } catch (err) {
        this._msg = (err && err.message) || "Commande refusée";
      } finally {
        this._busy = false;
        this._render();
      }
    }

    _copyText(text) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(() => {
          this._msg = "Extrait copié dans le presse-papiers";
          this._render();
        }).catch(() => {});
      }
    }

    _renderOverview(s) {
      const probe = s.probe || {};
      const perim = s.perimeter || {};
      const ag = s.adguard || {};
      const findings = Array.isArray(s.findings) ? s.findings : [];
      const decisions = Array.isArray(perim.decisions) ? perim.decisions : [];
      const haBans = Array.isArray(s.ha_banned_ips) ? s.ha_banned_ips : [];

      const scoreNum = Number(s.score ?? 0);
      const scoreColor = scoreNum >= 80 ? "#10b981" : scoreNum >= 50 ? "#fbbf24" : "#f87171";
      const probeColor = probe.reachable ? "#10b981" : "#f87171";
      const perimColor = perim.configured ? (perim.online ? "#10b981" : "#f87171") : "#8b949e";
      const fortressColor = s.fortress_mode ? "#f87171" : "#38bdf8";

      return `
        <div class="grid">
          <div class="card">
            <div class="card-head"><span class="sub">Score Sécurité</span>${_svgIcon("score", scoreColor, 20)}</div>
            <div class="kpi" style="color:${scoreColor};">${_esc(s.score)} / 100</div>
            <div class="sub">${findings.length} point(s) relevé(s)</div>
          </div>
          <div class="card">
            <div class="card-head"><span class="sub">Watchdog URL Externe</span>${_statusBadge(probe.reachable ? "En ligne" : "Hors ligne", probe.reachable ? "online" : "offline")}</div>
            <div class="kpi" style="color:${probeColor};">${probe.reachable ? "Joignable" : "Injoignable"}</div>
            <div class="sub">${probe.latency_ms != null ? `${_esc(probe.latency_ms)} ms` : _esc(probe.error || "—")}${probe.cert_days_left != null ? ` • TLS ${_esc(probe.cert_days_left)}j` : ""}</div>
          </div>
          <div class="card">
            <div class="card-head"><span class="sub">Périmètre CrowdSec</span>${_statusBadge(perim.configured ? (perim.online ? "En ligne" : "Hors ligne") : "Non configuré", perim.configured ? (perim.online ? "online" : "offline") : "unconfigured")}</div>
            <div class="kpi" style="color:${perimColor};">${perim.configured ? (perim.online ? "Actif" : "Hors ligne") : "Non configuré"}</div>
            <div class="sub">${_esc(perim.decisions_count || 0)} ban(s) CrowdSec • ${_esc(haBans.length)} ban(s) HA</div>
          </div>
          <div class="card">
            <div class="card-head"><span class="sub">Pont DomoLink-Box</span>${_statusBadge(s.box_bridge_available ? "En ligne" : "Hors ligne", s.box_bridge_available ? "online" : "unconfigured")}</div>
            <div class="kpi" style="color:${fortressColor};">${s.fortress_mode ? "Verrouillé" : "Normal"}</div>
            <div class="sub">${s.box_bridge_available ? "Pont DomoLink-Box connecté" : "DomoLink-Box non détecté"}</div>
          </div>
          <div class="card">
            <div class="card-head"><span class="sub">AdGuard Home DNS</span>${_statusBadge(ag.configured ? (ag.online ? (ag.protection_enabled ? "En ligne" : "Protection coupée") : "Hors ligne") : "Non configuré", ag.configured ? (ag.online ? (ag.protection_enabled ? "online" : "warn") : "offline") : "unconfigured")}</div>
            <div class="kpi" style="color:${ag.configured ? (ag.online ? "#10b981" : "#f87171") : "#8b949e"};">${ag.configured ? (ag.online ? `${_esc(ag.blocked_pct ?? 0)}% bloqués` : "Hors ligne") : "Non configuré"}</div>
            <div class="sub">${ag.online ? `${_esc(ag.blocked_filtering || 0)} / ${_esc(ag.dns_queries || 0)} requêtes` : _esc(ag.error || "Renseignez l'URL dans Paramètres")}</div>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <div class="section-title">${_svgIcon("audit", "#38bdf8", 18)}<span>Audit de posture (${findings.length})</span></div>
            ${findings.length ? `<button class="btn-sm" data-goto-tab="tutorials">${_svgIcon("book", "#38bdf8", 14)} Voir les tutos</button>` : ""}
          </div>
          <div style="margin-top:12px;display:flex;flex-direction:column;gap:8px;">
            ${
              findings.length === 0
                ? '<div class="pill ok">Aucun problème détecté</div>'
                : findings
                    .map(
                      (f) => `<div class="finding-row">
                        <div><strong>${_esc(f.translation_key)}</strong><div class="sub">${_esc(f.detail)}</div></div>
                        <span class="pill ${_esc(f.severity)}">${_esc(f.severity)} (-${_esc(f.weight)})</span>
                      </div>`
                    )
                    .join("")
            }
          </div>
        </div>

        <div class="card">
          <div class="section-title">${_svgIcon("history", "#38bdf8", 18)}<span>Journal des attaques — 24h (${_esc(s.attack_count_24h || 0)})</span></div>
          <div style="margin-top:10px;display:flex;flex-direction:column;gap:6px;">
            ${
              !(s.attack_history && s.attack_history.length)
                ? '<div class="sub">Aucune tentative suspecte enregistrée récemment.</div>'
                : s.attack_history
                    .slice(0, 15)
                    .map(
                      (ev) => `<div class="finding-row">
                        <div><strong>${_esc(ev.ip)}</strong> <span class="sub">(${_esc(ev.level)})</span><div class="sub">${_esc((ev.actions || []).join(", ") || "détecté")}</div></div>
                        <span class="sub">${_esc(String(ev.ts || "").replace("T", " ").slice(0, 19))}</span>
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
            HA ip_bans.yaml : ${haBans.length ? _esc(haBans.join(", ")) : "Aucune"}
          </div>
          <div style="margin-top:8px;display:flex;flex-direction:column;gap:6px;">
            ${
              decisions.length === 0
                ? '<div class="sub">CrowdSec LAPI : Aucune décision active</div>'
                : decisions
                    .map(
                      (d) => `<div class="finding-row">
                        <div><strong>${_esc(d.value)}</strong> <span class="sub">(${_esc(d.scenario)} • ${_esc(d.duration)})</span></div>
                        ${
                          perim.can_write_bans
                            ? `<button class="btn-sm" data-unban-ip="${_esc(d.value)}" ${this._busy ? "disabled" : ""}>Débannir</button>`
                            : ""
                        }
                      </div>`
                    )
                    .join("")
            }
          </div>
        </div>
      `;
    }

    _renderSettings(s) {
      const cfg = s.settings || {};
      const probe = s.probe || {};
      const perim = s.perimeter || {};
      const ag = s.adguard || {};
      const hasExtUrl = Boolean(cfg.external_url);

      return `
        <form id="settings-form" class="settings-stack">
          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("watchdog", "#38bdf8", 18)}<span>Watchdog Externe &amp; Proxy</span></div>
              ${_statusBadge(hasExtUrl ? (probe.reachable ? "En ligne" : "Hors ligne") : "Non configuré", hasExtUrl ? (probe.reachable ? "online" : "offline") : "unconfigured")}
            </div>
            <div class="form-grid">
              <label class="field"><span>URL externe HTTPS</span><input name="external_url" type="text" value="${_esc(cfg.external_url)}" placeholder="https://exemple.duckdns.org:6969" /></label>
              <label class="field"><span>Intervalle de sonde (60–3600 s)</span><input name="probe_interval" type="number" min="60" max="3600" value="${_esc(cfg.probe_interval ?? 300)}" /></label>
              <label class="field full"><span>IPs proxy de confiance (séparées par des virgules)</span><input name="trusted_proxy_ips" type="text" value="${_esc(cfg.trusted_proxy_ips)}" placeholder="192.168.1.108" /></label>
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("crowdsec", "#38bdf8", 18)}<span>Périmètre CrowdSec LAPI</span></div>
              ${_statusBadge(perim.configured ? (perim.online ? "En ligne" : "Hors ligne") : "Non configuré", perim.configured ? (perim.online ? "online" : "offline") : "unconfigured")}
            </div>
            <div class="form-grid">
              <label class="field"><span>URL CrowdSec LAPI</span><input name="crowdsec_url" type="text" value="${_esc(cfg.crowdsec_url)}" placeholder="http://192.168.1.50:8080" /></label>
              <label class="field"><span>Clé API Bouncer ${cfg.crowdsec_bouncer_key_set ? "(configurée)" : ""}</span><input name="crowdsec_bouncer_key" type="password" value="" placeholder="${cfg.crowdsec_bouncer_key_set ? "•••••••• (laisser vide pour conserver)" : "Clé bouncer"}" /></label>
              <label class="field"><span>Identifiant Machine (ban auto)</span><input name="crowdsec_machine_id" type="text" value="${_esc(cfg.crowdsec_machine_id)}" placeholder="domolink-shield" /></label>
              <label class="field"><span>Mot de passe Machine ${cfg.crowdsec_machine_password_set ? "(configuré)" : ""}</span><input name="crowdsec_machine_password" type="password" value="" placeholder="${cfg.crowdsec_machine_password_set ? "•••••••• (laisser vide pour conserver)" : "Mot de passe machine"}" /></label>
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("box", "#38bdf8", 18)}<span>Pont DomoLink-Box</span></div>
              ${_statusBadge(s.box_bridge_available ? "En ligne" : "Non détecté", s.box_bridge_available ? "online" : "unconfigured")}
            </div>
            <div class="form-grid">
              <label class="field full"><span>Entry ID DomoLink-Box (vide = détection automatique)</span><input name="box_entry_id" type="text" value="${_esc(cfg.box_entry_id)}" placeholder="Laisser vide pour auto" /></label>
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("dns", "#38bdf8", 18)}<span>Supervision AdGuard Home</span></div>
              ${_statusBadge(ag.configured ? (ag.online ? (ag.protection_enabled ? "En ligne" : "Protection coupée") : "Hors ligne") : "Non configuré", ag.configured ? (ag.online ? (ag.protection_enabled ? "online" : "warn") : "offline") : "unconfigured")}
            </div>
            <div class="form-grid">
              <label class="field full"><span>URL AdGuard Home (ex: http://192.168.1.107:80)</span><input name="adguard_url" type="text" value="${_esc(cfg.adguard_url)}" placeholder="http://192.168.1.x" /></label>
              <label class="field"><span>Utilisateur AdGuard (optionnel)</span><input name="adguard_username" type="text" value="${_esc(cfg.adguard_username)}" placeholder="admin" /></label>
              <label class="field"><span>Mot de passe AdGuard ${cfg.adguard_password_set ? "(configuré)" : ""}</span><input name="adguard_password" type="password" value="" placeholder="${cfg.adguard_password_set ? "•••••••• (laisser vide pour conserver)" : "Mot de passe"}" /></label>
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("bell", "#38bdf8", 18)}<span>Notifications Mobiles Actionnables</span></div>
              ${_statusBadge(s.notify_configured ? "Actives" : "Non configurées", s.notify_configured ? "online" : "unconfigured")}
            </div>
            <div class="form-grid">
              <label class="field full"><span>Service de notification (ex: notify.mobile_app_iphone)</span><input name="notify_service" type="text" value="${_esc(cfg.notify_service)}" placeholder="notify.mobile_app_..." /></label>
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("score", "#10b981", 18)}<span>Politique de défense &amp; Seuils</span></div>
              ${_statusBadge(cfg.auto_response ? "Réponse auto active" : "Mode passif", cfg.auto_response ? "online" : "warn")}
            </div>
            <div class="form-grid">
              <label class="field"><span>Durée verrouillage auto (min, 0 = manuel)</span><input name="lockdown_duration_min" type="number" min="0" max="1440" value="${_esc(cfg.lockdown_duration_min ?? 60)}" /></label>
              <label class="field"><span>Seuil échecs par IP (2–50)</span><input name="per_ip_threshold" type="number" min="2" max="50" value="${_esc(cfg.per_ip_threshold ?? 5)}" /></label>
              <label class="field"><span>Seuil IPs distinctes (2–50)</span><input name="distinct_ip_threshold" type="number" min="2" max="50" value="${_esc(cfg.distinct_ip_threshold ?? 3)}" /></label>
              <label class="field"><span>Fenêtre de détection (30–3600 s)</span><input name="window_seconds" type="number" min="30" max="3600" value="${_esc(cfg.window_seconds ?? 600)}" /></label>
            </div>
            <div class="checks-grid">
              <label class="chk"><input type="checkbox" name="has_vpn_fallback" ${cfg.has_vpn_fallback ? "checked" : ""} /><span>Accès VPN WireGuard configuré en secours</span></label>
              <label class="chk"><input type="checkbox" name="allow_lockout_risk" ${cfg.allow_lockout_risk ? "checked" : ""} /><span>Accepter le risque de coupure externe sans VPN</span></label>
              <label class="chk"><input type="checkbox" name="auto_response" ${cfg.auto_response ? "checked" : ""} /><span>Activer la réponse automatique</span></label>
              <label class="chk"><input type="checkbox" name="ban_on_perimeter" ${cfg.ban_on_perimeter ? "checked" : ""} /><span>Bannir les IPs sur CrowdSec</span></label>
              <label class="chk"><input type="checkbox" name="lockdown_on_distributed" ${cfg.lockdown_on_distributed ? "checked" : ""} /><span>Verrouiller NAT si attaque distribuée</span></label>
              <label class="chk"><input type="checkbox" name="fail_closed_if_perimeter_down" ${cfg.fail_closed_if_perimeter_down ? "checked" : ""} /><span>Fail-closed si périmètre CrowdSec hors ligne</span></label>
              <label class="chk"><input type="checkbox" name="show_sidebar_panel" ${cfg.show_sidebar_panel !== false ? "checked" : ""} /><span>Afficher le panneau dans la barre latérale</span></label>
            </div>
          </div>

          <div style="display:flex;justify-content:flex-end;gap:10px;">
            <button type="submit" class="primary" ${this._busy ? "disabled" : ""}>${_svgIcon("score", "#34d399", 16)} Enregistrer tous les paramètres</button>
          </div>
        </form>
      `;
    }

    _renderTutorials(s) {
      const probe = s.probe || {};
      const perim = s.perimeter || {};
      const findingKeys = new Set((s.findings || []).map((f) => f.key));
      const ipBanOk = Boolean(s.ha_ip_ban_enabled) && !findingKeys.has("ip_ban_disabled");
      const portOk = !findingKeys.has("direct_ha_port_exposed") && !findingKeys.has("box_remote_access_open");
      const authOk = !findingKeys.has("admin_no_mfa") && !findingKeys.has("stale_long_lived_tokens");

      const yamlHttp = `http:\n  ip_ban_enabled: true\n  login_attempts_threshold: 5`;
      const crowdsecCmd = `docker compose up -d\ndocker exec crowdsec cscli bouncers add domolink-shield\ndocker exec crowdsec cscli machines add domolink-shield --password "VOTRE_MDP"`;

      return `
        <div class="settings-stack">
          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("audit", ipBanOk ? "#10b981" : "#fbbf24", 18)}<span>1. Bannissement IP natif Home Assistant</span></div>
              ${_statusBadge(ipBanOk ? "Actif" : "À configurer", ipBanOk ? "online" : "warn")}
            </div>
            <p class="sub tuto-p"><strong>HA 2026.8+ / 2026.12 :</strong> activez le bannissement IP dans <strong>Paramètres → Système → Réseau → Serveur HTTP</strong>.<br/>Pour les anciennes versions (<code>configuration.yaml</code>) :</p>
            <div class="code-box"><pre>${_esc(yamlHttp)}</pre><button class="btn-sm" data-copy="${_esc(yamlHttp)}">Copier</button></div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("watchdog", portOk ? "#10b981" : "#f87171", 18)}<span>2. Watchdog Externe &amp; Accès Freebox sécurisé</span></div>
              ${_statusBadge(probe.reachable ? (portOk ? "En ligne & sécurisé" : "En ligne (port exposé)") : "Hors ligne", probe.reachable ? (portOk ? "online" : "warn") : "offline")}
            </div>
            <ol class="tuto-list">
              <li>Dans <strong>Freebox OS → Paramètres → Gestion des accès</strong>, décochez <em>Activer l'accès distant</em>.</li>
              <li>Activez le serveur <strong>VPN WireGuard</strong> sur la Freebox comme accès de secours avant d'activer le verrouillage NAT automatique.</li>
              <li>Si vous exposez Home Assistant sur Internet, placez un reverse proxy (Caddy/NGINX) + CrowdSec devant plutôt qu'une redirection directe.</li>
            </ol>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("crowdsec", perim.online ? "#10b981" : "#8b949e", 18)}<span>3. Barricade Périmétrique (Caddy + CrowdSec LAPI)</span></div>
              ${_statusBadge(perim.configured ? (perim.online ? "En ligne" : "Hors ligne") : "Non configuré", perim.configured ? (perim.online ? "online" : "offline") : "unconfigured")}
            </div>
            <p class="sub tuto-p">Déployez le dossier <code>barricade/</code> sur une VM ou un LXC, générez une clé Bouncer et des identifiants Machine, puis saisissez-les dans l'onglet <strong>Paramètres</strong>.</p>
            <div class="code-box"><pre>${_esc(crowdsecCmd)}</pre><button class="btn-sm" data-copy="${_esc(crowdsecCmd)}">Copier</button></div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("box", s.box_bridge_available ? "#10b981" : "#8b949e", 18)}<span>4. Pont DomoLink-Box &amp; Mode Forteresse</span></div>
              ${_statusBadge(s.box_bridge_available ? "En ligne" : "Non détecté", s.box_bridge_available ? "online" : "unconfigured")}
            </div>
            <ol class="tuto-list">
              <li>Installez et configurez l'intégration <strong>DomoLink-Box</strong> sur votre Freebox.</li>
              <li>Ajoutez le tag <code>[shield]</code> dans le commentaire de vos redirections NAT sensibles sur Freebox OS pour qu'elles soient coupées automatiquement en Mode Forteresse.</li>
            </ol>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("score", authOk ? "#10b981" : "#fbbf24", 18)}<span>5. Comptes Administrateurs (2FA / MFA) &amp; Jetons</span></div>
              ${_statusBadge(authOk ? "Conforme" : "Action requise", authOk ? "online" : "warn")}
            </div>
            <ol class="tuto-list">
              <li>Dans Home Assistant : <strong>Profil → Sécurité → Authentification multifacteur (TOTP)</strong> pour chaque compte administrateur.</li>
              <li>Vérifiez et révoquez les anciens <em>Jetons d'accès longue durée</em> inutilisés en bas de votre page Profil.</li>
            </ol>
          </div>
        </div>
      `;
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
      const ag = s.adguard || {};

      let bodyHtml = "";
      if (this._tab === "settings") bodyHtml = this._renderSettings(s);
      else if (this._tab === "tutorials") bodyHtml = this._renderTutorials(s);
      else bodyHtml = this._renderOverview(s);

      this.shadowRoot.innerHTML = `
        <style>
          :host { display:block; background:radial-gradient(circle at top right, #111c33 0%, #0b1120 60%); color:#e6edf3; min-height:100vh; font-family:system-ui,-apple-system,sans-serif; padding:20px; box-sizing:border-box; }
          .wrap { max-width:1120px; margin:0 auto; display:flex; flex-direction:column; gap:14px; }
          .topbar { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; padding:14px 18px; background:rgba(15,23,42,0.85); border:1px solid rgba(56,189,248,0.22); border-radius:16px; backdrop-filter:blur(10px); }
          .brand { display:flex; align-items:center; gap:12px; }
          .status-strip { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
          .status-chip { display:inline-flex; align-items:center; gap:6px; font-size:12px; color:#cbd5e1; background:rgba(15,23,42,0.75); border:1px solid rgba(56,189,248,0.16); padding:5px 10px; border-radius:999px; }
          .status-badge { display:inline-flex; align-items:center; gap:6px; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700; }
          .status-badge .dot { width:7px; height:7px; border-radius:50%; background:currentColor; box-shadow:0 0 6px currentColor; }
          .status-badge.ok { background:rgba(16,185,129,.18); color:#34d399; border:1px solid rgba(16,185,129,.35); }
          .status-badge.critical { background:rgba(248,113,113,.18); color:#f87171; border:1px solid rgba(248,113,113,.35); }
          .status-badge.warning { background:rgba(251,191,36,.18); color:#fbbf24; border:1px solid rgba(251,191,36,.35); }
          .status-badge.muted { background:rgba(148,163,184,.14); color:#94a3b8; border:1px solid rgba(148,163,184,.25); }
          .tabs { display:flex; gap:8px; flex-wrap:wrap; border-bottom:1px solid rgba(56,189,248,0.16); padding-bottom:10px; }
          .tab-btn { display:inline-flex; align-items:center; gap:7px; padding:8px 14px; border-radius:10px; border:1px solid transparent; background:transparent; color:#94a3b8; cursor:pointer; font-weight:600; font-size:13px; }
          .tab-btn:hover { color:#e6edf3; background:rgba(56,189,248,0.08); }
          .tab-btn.active { color:#e6edf3; background:rgba(56,189,248,0.16); border-color:rgba(56,189,248,0.4); }
          .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:12px; }
          .settings-stack { display:flex; flex-direction:column; gap:14px; }
          .card { background:rgba(22,27,34,0.88); border:1px solid rgba(56,189,248,0.14); border-radius:14px; padding:16px; transition:border-color .2s ease; }
          .card:hover { border-color:rgba(56,189,248,0.35); }
          .card-head { display:flex; align-items:center; justify-content:space-between; gap:8px; flex-wrap:wrap; }
          .sub { color:#8b949e; font-size:12px; }
          .kpi { font-size:24px; font-weight:800; margin-top:8px; letter-spacing:-0.01em; }
          button { display:inline-flex; align-items:center; gap:8px; padding:9px 14px; border-radius:10px; border:1px solid rgba(56,189,248,0.25); background:#162032; color:#e6edf3; cursor:pointer; font-weight:600; font-size:13px; }
          button.btn-sm { padding:5px 10px; font-size:12px; border-radius:8px; }
          button:hover:not(:disabled) { border-color:#38bdf8; background:#1c2940; }
          button.primary { background:#065f46; border-color:#10b981; }
          button.danger { background:#991b1b; border-color:#ef4444; }
          button:disabled { opacity:.5; cursor:not-allowed; }
          input[type="text"], input[type="number"], input[type="password"] { background:#0b1120; color:#e6edf3; border:1px solid rgba(56,189,248,0.22); border-radius:8px; padding:8px 11px; width:100%; box-sizing:border-box; }
          .form-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:12px; margin-top:12px; }
          .field { display:flex; flex-direction:column; gap:5px; font-size:12px; color:#cbd5e1; }
          .field.full { grid-column:1 / -1; }
          .checks-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:10px; margin-top:14px; }
          .chk { display:flex; align-items:center; gap:8px; font-size:13px; color:#cbd5e1; cursor:pointer; }
          .finding-row { display:flex; justify-content:space-between; align-items:center; gap:8px; padding:10px 12px; background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.05); border-radius:10px; }
          .pill { display:inline-block; padding:3px 9px; border-radius:999px; font-size:11px; font-weight:700; text-transform:uppercase; }
          .critical { background:rgba(248,113,113,.18); color:#f87171; border:1px solid rgba(248,113,113,.3); }
          .warning { background:rgba(251,191,36,.18); color:#fbbf24; border:1px solid rgba(251,191,36,.3); }
          .ok { background:rgba(16,185,129,.18); color:#34d399; border:1px solid rgba(16,185,129,.3); }
          .section-title { display:flex; align-items:center; gap:8px; font-weight:700; font-size:15px; }
          .tuto-p { margin:10px 0 8px; line-height:1.5; font-size:13px; color:#cbd5e1; }
          .tuto-list { margin:10px 0 0; padding-left:18px; line-height:1.6; font-size:13px; color:#cbd5e1; }
          .code-box { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; background:#0b1120; border:1px solid rgba(56,189,248,0.2); border-radius:10px; padding:10px 12px; margin-top:8px; }
          .code-box pre { margin:0; font-size:12px; color:#7dd3fc; overflow-x:auto; white-space:pre-wrap; }
          code { background:rgba(56,189,248,0.12); color:#7dd3fc; padding:1px 5px; border-radius:5px; font-size:12px; }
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

          <div class="status-strip">
            <div class="status-chip">Watchdog ${_statusBadge(probe.reachable ? "En ligne" : "Hors ligne", probe.reachable ? "online" : "offline")}</div>
            <div class="status-chip">CrowdSec ${_statusBadge(perim.configured ? (perim.online ? "En ligne" : "Hors ligne") : "Non configuré", perim.configured ? (perim.online ? "online" : "offline") : "unconfigured")}</div>
            <div class="status-chip">AdGuard ${_statusBadge(ag.configured ? (ag.online ? (ag.protection_enabled ? `En ligne (${ag.blocked_pct ?? 0}%)` : "Coupé") : "Hors ligne") : "Non configuré", ag.configured ? (ag.online ? (ag.protection_enabled ? "online" : "warn") : "offline") : "unconfigured")}</div>
            <div class="status-chip">DomoLink-Box ${_statusBadge(s.box_bridge_available ? "En ligne" : "Non détecté", s.box_bridge_available ? "online" : "unconfigured")}</div>
            <div class="status-chip">IP Ban HA ${_statusBadge(s.ha_ip_ban_enabled ? "Actif" : "Désactivé", s.ha_ip_ban_enabled ? "online" : "warn")}</div>
            <div class="status-chip">TLS ${_statusBadge(probe.cert_days_left != null ? (s.tls_expiring_soon ? `Expire (${probe.cert_days_left}j)` : `OK (${probe.cert_days_left}j)`) : "Inconnu", probe.cert_days_left != null ? (s.tls_expiring_soon ? "warn" : "online") : "unconfigured")}</div>
            <div class="status-chip">Ports WAN ${_statusBadge(s.unexpected_ports ? "Sensibles ouverts" : ((s.exposed_ports || []).length ? `${s.exposed_ports.length} ouvert(s)` : "Fermés"), s.unexpected_ports ? "warn" : "online")}</div>
            <div class="status-chip">Notifs Mobile ${_statusBadge(s.notify_configured ? "Actives" : "Inactives", s.notify_configured ? "online" : "unconfigured")}</div>
            <div class="status-chip">Forteresse ${_statusBadge(s.fortress_mode ? "Verrouillé" : "Normal", s.fortress_mode ? "offline" : "online")}</div>
          </div>

          <div class="tabs">
            <button class="tab-btn ${this._tab === "overview" ? "active" : ""}" data-tab="overview">${_svgIcon("score", "#38bdf8", 16)} Vue d'ensemble</button>
            <button class="tab-btn ${this._tab === "settings" ? "active" : ""}" data-tab="settings">${_svgIcon("settings", "#38bdf8", 16)} Paramètres</button>
            <button class="tab-btn ${this._tab === "tutorials" ? "active" : ""}" data-tab="tutorials">${_svgIcon("book", "#38bdf8", 16)} Tutos &amp; Guides</button>
          </div>

          ${this._msg ? `<div class="card" style="padding:10px 14px;border-color:rgba(56,189,248,0.4);">${_esc(this._msg)}</div>` : ""}

          ${bodyHtml}
        </div>
      `;

      const sr = this.shadowRoot;
      const menuBtn = sr.getElementById("menu-btn");
      if (menuBtn) {
        menuBtn.hass = this._hass;
        menuBtn.narrow = this._narrow;
      }

      sr.querySelectorAll("[data-tab]").forEach((el) => {
        el.onclick = () => {
          this._tab = el.getAttribute("data-tab") || "overview";
          this._render();
        };
      });
      sr.querySelectorAll("[data-goto-tab]").forEach((el) => {
        el.onclick = () => {
          this._tab = el.getAttribute("data-goto-tab") || "tutorials";
          this._render();
        };
      });
      sr.querySelectorAll("[data-copy]").forEach((el) => {
        el.onclick = () => this._copyText(el.getAttribute("data-copy") || "");
      });
      sr.querySelectorAll("[data-unban-ip]").forEach((el) => {
        el.onclick = () => {
          const ip = (el.getAttribute("data-unban-ip") || "").trim();
          if (ip) this._call({ type: "domolink_shield/unban_ip", ip }, `IP ${ip} débannie sur CrowdSec`);
        };
      });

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

      const form = sr.getElementById("settings-form");
      if (form) {
        form.onsubmit = (ev) => {
          ev.preventDefault();
          const payload = {};
          form.querySelectorAll("input[name]").forEach((inp) => {
            const k = inp.getAttribute("name");
            if (!k) return;
            if (inp.type === "checkbox") payload[k] = Boolean(inp.checked);
            else if (inp.type === "number") payload[k] = Number(inp.value);
            else payload[k] = String(inp.value || "").trim();
          });
          this._call({ type: "domolink_shield/update_settings", settings: payload }, "Paramètres enregistrés");
        };
      }
    }
  }

  if (!customElements.get("domolink-shield-panel")) {
    customElements.define("domolink-shield-panel", DomoLinkShieldPanel);
  }
})();
