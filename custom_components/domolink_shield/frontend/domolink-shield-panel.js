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
      case "download":
        return `<svg ${common}><path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M5 20h14"/></svg>`;
      case "upload":
        return `<svg ${common}><path d="M12 15V3"/><path d="M7 8l5-5 5 5"/><path d="M5 20h14"/></svg>`;
      default:
        return "";
    }
  }

  const RESTORABLE_KEYS = new Set([
    "external_url",
    "probe_interval",
    "trusted_proxy_ips",
    "crowdsec_url",
    "crowdsec_machine_id",
    "box_entry_id",
    "has_vpn_fallback",
    "allow_lockout_risk",
    "auto_response",
    "ban_on_perimeter",
    "lockdown_on_distributed",
    "fail_closed_if_perimeter_down",
    "lockdown_duration_min",
    "per_ip_threshold",
    "distinct_ip_threshold",
    "window_seconds",
    "show_sidebar_panel",
    "notify_service",
    "adguard_url",
    "adguard_username",
  ]);

  const SECRET_KEYS = new Set([
    "crowdsec_bouncer_key",
    "crowdsec_machine_password",
    "adguard_password",
  ]);

  const FINDING_LABELS = {
    ip_ban_disabled: {
      title: "Blocage automatique des intrus désactivé",
      desc: "Activez le bannissement IP dans Home Assistant (Paramètres → Système → Réseau) pour bloquer automatiquement les tentatives répétées.",
    },
    open_trusted_proxies: {
      title: "Liste des proxys de confiance trop large",
      desc: "Limitez les proxys de confiance aux seules adresses IP de votre serveur afin d'empêcher toute usurpation d'adresse.",
    },
    external_http_unencrypted: {
      title: "Accès externe non sécurisé (HTTP)",
      desc: "Votre adresse externe n'est pas chiffrée. Utilisez HTTPS pour protéger vos identifiants et vos données sur Internet.",
    },
    admin_no_mfa: {
      title: "Compte administrateur sans double authentification",
      desc: "Activez la double authentification (2FA) dans votre Profil Home Assistant pour sécuriser ce compte administrateur.",
    },
    stale_long_lived_tokens: {
      title: "Anciens jetons d'accès encore actifs",
      desc: "Certains jetons d'accès longue durée ont plus d'un an. Supprimez ceux que vous n'utilisez plus dans votre Profil.",
    },
    direct_ha_port_exposed: {
      title: "Home Assistant exposé sans bouclier",
      desc: "Le port d'accès externe est ouvert sur Internet sans protection CrowdSec active devant.",
    },
    unexpected_exposed_ports: {
      title: "Ports sensibles ouverts sur Internet",
      desc: "Des ports techniques sensibles sont ouverts vers l'extérieur sur votre Freebox. Fermez ceux qui ne sont pas indispensables.",
    },
    box_remote_access_open: {
      title: "Accès à distance de la Freebox activé",
      desc: "L'interface d'administration de votre Freebox est accessible depuis Internet. Désactivez-la dans Freebox OS → Gestion des accès (utilisez plutôt le VPN).",
    },
    tls_cert_expiring_soon: {
      title: "Certificat HTTPS bientôt expiré",
      desc: "Votre certificat de sécurité expire prochainement. Vérifiez que son renouvellement automatique fonctionne.",
    },
    no_perimeter_barricade: {
      title: "Aucune protection externe configurée",
      desc: "Ajoutez CrowdSec ou un accès VPN WireGuard de secours pour renforcer la sécurité depuis l'extérieur.",
    },
  };

  function _severityLabel(sev) {
    if (sev === "critical") return "Critique";
    if (sev === "warning") return "Attention";
    if (sev === "info") return "Info";
    return String(sev || "");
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

    _exportConfig() {
      const cfg = (this._snap && this._snap.settings) || {};
      const safeSettings = {};
      RESTORABLE_KEYS.forEach((k) => {
        if (k in cfg) safeSettings[k] = cfg[k];
      });
      const payload = {
        schema: "domolink_shield_config",
        version: (this._snap && this._snap.version) || "0.5.1",
        exported_at: new Date().toISOString(),
        secrets_excluded: true,
        settings: safeSettings,
      };
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `domolink-shield-config-${new Date().toISOString().slice(0, 10)}.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      this._msg = "Configuration sauvegardée (secrets et clés API exclus)";
      this._render();
    }

    _importConfigFile(file) {
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const raw = JSON.parse(String(reader.result || "{}"));
          if (!raw || typeof raw !== "object") {
            throw new Error("Format JSON invalide");
          }
          const src = raw.settings && typeof raw.settings === "object" ? raw.settings : raw;
          const clean = {};
          Object.keys(src).forEach((k) => {
            if (RESTORABLE_KEYS.has(k)) {
              clean[k] = src[k];
            }
          });
          const count = Object.keys(clean).length;
          if (count === 0) {
            this._msg = "Aucun paramètre valide trouvé dans ce fichier";
            this._render();
            return;
          }
          this._call(
            { type: "domolink_shield/update_settings", settings: clean },
            `Configuration restaurée (${count} paramètre(s), secrets conservés)`
          );
        } catch (err) {
          this._msg = `Échec de la restauration : ${(err && err.message) || "fichier invalide"}`;
          this._render();
        }
      };
      reader.readAsText(file);
    }

    _renderField(label, name, inputHtml, full = false) {
      return `
        <div class="field${full ? " full" : ""}">
          <span>${label}</span>
          <div class="field-row">
            ${inputHtml}
            <button type="button" class="save-badge" data-save-key="${_esc(name)}" ${this._busy ? "disabled" : ""}>Enregistrer</button>
          </div>
        </div>
      `;
    }

    _renderCheck(label, name, checked) {
      return `
        <div class="chk-row">
          <label class="chk"><input type="checkbox" name="${_esc(name)}" ${checked ? "checked" : ""} /><span>${label}</span></label>
          <button type="button" class="save-badge" data-save-key="${_esc(name)}" ${this._busy ? "disabled" : ""}>Enregistrer</button>
        </div>
      `;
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
                    .map((f) => {
                      const lbl = FINDING_LABELS[f.translation_key];
                      const title = lbl ? lbl.title : f.translation_key;
                      const desc = lbl ? lbl.desc : f.detail;
                      return `<div class="finding-row">
                        <div><strong>${_esc(title)}</strong><div class="sub">${_esc(desc)}</div></div>
                        <span class="pill ${_esc(f.severity)}">${_esc(_severityLabel(f.severity))} (-${_esc(f.weight)})</span>
                      </div>`;
                    })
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
          <details class="bans-accordion">
            <summary>
              <span>Afficher / masquer la liste des adresses IP bannies (${haBans.length + decisions.length})</span>
              <span class="acc-chevron">▾</span>
            </summary>
            <div class="sub" style="margin-top:10px;line-height:1.6;">
              Bloquées par Home Assistant : ${haBans.length ? _esc(haBans.join(", ")) : "Aucune"}
            </div>
            <div style="margin-top:8px;display:flex;flex-direction:column;gap:6px;">
              ${
                decisions.length === 0
                  ? '<div class="sub">Bloquées par CrowdSec : Aucune décision active</div>'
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
          </details>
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
              ${this._renderField("URL externe HTTPS", "external_url", `<input name="external_url" type="text" value="${_esc(cfg.external_url)}" placeholder="https://exemple.duckdns.org:6969" />`)}
              ${this._renderField("Intervalle de sonde (60–3600 s)", "probe_interval", `<input name="probe_interval" type="number" min="60" max="3600" value="${_esc(cfg.probe_interval ?? 300)}" />`)}
              ${this._renderField("IPs proxy de confiance (séparées par des virgules)", "trusted_proxy_ips", `<input name="trusted_proxy_ips" type="text" value="${_esc(cfg.trusted_proxy_ips)}" placeholder="192.168.1.108" />`, true)}
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("crowdsec", "#38bdf8", 18)}<span>Périmètre CrowdSec LAPI</span></div>
              ${_statusBadge(perim.configured ? (perim.online ? "En ligne" : "Hors ligne") : "Non configuré", perim.configured ? (perim.online ? "online" : "offline") : "unconfigured")}
            </div>
            <div class="form-grid">
              ${this._renderField("URL CrowdSec LAPI", "crowdsec_url", `<input name="crowdsec_url" type="text" value="${_esc(cfg.crowdsec_url)}" placeholder="http://192.168.1.50:8080" />`)}
              ${this._renderField(`Clé API Bouncer ${cfg.crowdsec_bouncer_key_set ? "(configurée)" : ""}`, "crowdsec_bouncer_key", `<input name="crowdsec_bouncer_key" type="password" value="" placeholder="${cfg.crowdsec_bouncer_key_set ? "•••••••• (laisser vide pour conserver)" : "Clé bouncer"}" />`)}
              ${this._renderField("Identifiant Machine (ban auto)", "crowdsec_machine_id", `<input name="crowdsec_machine_id" type="text" value="${_esc(cfg.crowdsec_machine_id)}" placeholder="domolink-shield" />`)}
              ${this._renderField(`Mot de passe Machine ${cfg.crowdsec_machine_password_set ? "(configuré)" : ""}`, "crowdsec_machine_password", `<input name="crowdsec_machine_password" type="password" value="" placeholder="${cfg.crowdsec_machine_password_set ? "•••••••• (laisser vide pour conserver)" : "Mot de passe machine"}" />`)}
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("box", "#38bdf8", 18)}<span>Pont DomoLink-Box</span></div>
              ${_statusBadge(s.box_bridge_available ? "En ligne" : "Non détecté", s.box_bridge_available ? "online" : "unconfigured")}
            </div>
            <div class="form-grid">
              ${this._renderField("Entry ID DomoLink-Box (vide = détection automatique)", "box_entry_id", `<input name="box_entry_id" type="text" value="${_esc(cfg.box_entry_id)}" placeholder="Laisser vide pour auto" />`, true)}
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("dns", "#38bdf8", 18)}<span>Supervision AdGuard Home</span></div>
              ${_statusBadge(ag.configured ? (ag.online ? (ag.protection_enabled ? "En ligne" : "Protection coupée") : "Hors ligne") : "Non configuré", ag.configured ? (ag.online ? (ag.protection_enabled ? "online" : "warn") : "offline") : "unconfigured")}
            </div>
            <div class="form-grid">
              ${this._renderField("URL AdGuard Home (ex: http://192.168.1.107:80)", "adguard_url", `<input name="adguard_url" type="text" value="${_esc(cfg.adguard_url)}" placeholder="http://192.168.1.x" />`, true)}
              ${this._renderField("Utilisateur AdGuard (optionnel)", "adguard_username", `<input name="adguard_username" type="text" value="${_esc(cfg.adguard_username)}" placeholder="admin" />`)}
              ${this._renderField(`Mot de passe AdGuard ${cfg.adguard_password_set ? "(configuré)" : ""}`, "adguard_password", `<input name="adguard_password" type="password" value="" placeholder="${cfg.adguard_password_set ? "•••••••• (laisser vide pour conserver)" : "Mot de passe"}" />`)}
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("bell", "#38bdf8", 18)}<span>Notifications Mobiles Actionnables</span></div>
              ${_statusBadge(s.notify_configured ? "Actives" : "Non configurées", s.notify_configured ? "online" : "unconfigured")}
            </div>
            <div class="form-grid">
              ${this._renderField("Service de notification (ex: notify.mobile_app_iphone)", "notify_service", `<input name="notify_service" type="text" value="${_esc(cfg.notify_service)}" placeholder="notify.mobile_app_..." />`, true)}
            </div>
          </div>

          <div class="card">
            <div class="card-head">
              <div class="section-title">${_svgIcon("score", "#10b981", 18)}<span>Politique de défense &amp; Seuils</span></div>
              ${_statusBadge(cfg.auto_response ? "Réponse auto active" : "Mode passif", cfg.auto_response ? "online" : "warn")}
            </div>
            <div class="form-grid">
              ${this._renderField("Durée verrouillage auto (min, 0 = manuel)", "lockdown_duration_min", `<input name="lockdown_duration_min" type="number" min="0" max="1440" value="${_esc(cfg.lockdown_duration_min ?? 60)}" />`)}
              ${this._renderField("Seuil échecs par IP (2–50)", "per_ip_threshold", `<input name="per_ip_threshold" type="number" min="2" max="50" value="${_esc(cfg.per_ip_threshold ?? 5)}" />`)}
              ${this._renderField("Seuil IPs distinctes (2–50)", "distinct_ip_threshold", `<input name="distinct_ip_threshold" type="number" min="2" max="50" value="${_esc(cfg.distinct_ip_threshold ?? 3)}" />`)}
              ${this._renderField("Fenêtre de détection (30–3600 s)", "window_seconds", `<input name="window_seconds" type="number" min="30" max="3600" value="${_esc(cfg.window_seconds ?? 600)}" />`)}
            </div>
            <div class="checks-grid">
              ${this._renderCheck("Accès VPN WireGuard configuré en secours", "has_vpn_fallback", Boolean(cfg.has_vpn_fallback))}
              ${this._renderCheck("Accepter le risque de coupure externe sans VPN", "allow_lockout_risk", Boolean(cfg.allow_lockout_risk))}
              ${this._renderCheck("Activer la réponse automatique", "auto_response", Boolean(cfg.auto_response))}
              ${this._renderCheck("Bannir les IPs sur CrowdSec", "ban_on_perimeter", Boolean(cfg.ban_on_perimeter))}
              ${this._renderCheck("Verrouiller NAT si attaque distribuée", "lockdown_on_distributed", Boolean(cfg.lockdown_on_distributed))}
              ${this._renderCheck("Fail-closed si périmètre CrowdSec hors ligne", "fail_closed_if_perimeter_down", Boolean(cfg.fail_closed_if_perimeter_down))}
              ${this._renderCheck("Afficher le panneau dans la barre latérale", "show_sidebar_panel", cfg.show_sidebar_panel !== false)}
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
          .wrap { max-width:1320px; margin:0 auto; display:flex; flex-direction:column; gap:14px; }
          .topbar { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; padding:14px 18px; background:rgba(15,23,42,0.85); border:1px solid rgba(56,189,248,0.22); border-radius:16px; backdrop-filter:blur(10px); }
          .brand { display:flex; align-items:center; gap:12px; }
          .status-nav { display:flex; flex-direction:column; gap:8px; border-bottom:1px solid rgba(56,189,248,0.16); padding-bottom:10px; }
          .status-row-top { display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:8px; }
          .status-row-bottom { display:grid; grid-template-columns:repeat(6,minmax(0,1fr)); gap:8px; align-items:center; }
          .status-chip { display:flex; align-items:center; justify-content:space-between; gap:6px; height:32px; box-sizing:border-box; font-size:12px; color:#cbd5e1; background:rgba(15,23,42,0.75); border:1px solid rgba(56,189,248,0.16); padding:0 10px; border-radius:999px; white-space:nowrap; min-width:0; }
          .status-chip > span:first-child { overflow:hidden; text-overflow:ellipsis; min-width:0; }
          .status-badge { display:inline-flex; align-items:center; justify-content:center; gap:5px; height:22px; box-sizing:border-box; padding:0 8px; border-radius:999px; font-size:11px; font-weight:700; white-space:nowrap; flex-shrink:0; }
          .status-badge .dot { width:6px; height:6px; border-radius:50%; background:currentColor; box-shadow:0 0 6px currentColor; }
          .status-badge.ok { background:rgba(16,185,129,.18); color:#34d399; border:1px solid rgba(16,185,129,.35); }
          .status-badge.critical { background:rgba(248,113,113,.18); color:#f87171; border:1px solid rgba(248,113,113,.35); }
          .status-badge.warning { background:rgba(251,191,36,.18); color:#fbbf24; border:1px solid rgba(251,191,36,.35); }
          .status-badge.muted { background:rgba(148,163,184,.14); color:#94a3b8; border:1px solid rgba(148,163,184,.25); }
          .tabs { grid-column:4 / -1; display:flex; gap:8px; justify-content:flex-end; flex-wrap:wrap; align-items:center; }
          .tab-btn { display:inline-flex; align-items:center; gap:7px; height:32px; box-sizing:border-box; padding:0 14px; border-radius:10px; border:1px solid transparent; background:transparent; color:#94a3b8; cursor:pointer; font-weight:600; font-size:13px; white-space:nowrap; }
          .tab-btn:hover { color:#e6edf3; background:rgba(56,189,248,0.08); }
          .tab-btn.active { color:#e6edf3; background:rgba(56,189,248,0.16); border-color:rgba(56,189,248,0.4); }
          @media (max-width: 1100px) {
            .status-row-top, .status-row-bottom { grid-template-columns:repeat(3,minmax(0,1fr)); }
            .tabs { grid-column:1 / -1; justify-content:flex-start; }
          }
          .grid { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:10px; }
          .grid .card { padding:13px 14px; min-width:0; }
          .grid .card-head { flex-wrap:nowrap; gap:6px; }
          .grid .card-head .sub { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; min-width:0; }
          .grid .kpi { font-size:clamp(17px,1.7vw,22px); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
          .grid .card > .sub { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; margin-top:2px; }
          @media (max-width: 1024px) { .grid { grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); } }
          .settings-stack { display:flex; flex-direction:column; gap:14px; }
          .card { background:rgba(22,27,34,0.88); border:1px solid rgba(56,189,248,0.14); border-radius:14px; padding:16px; transition:border-color .2s ease; }
          .card:hover { border-color:rgba(56,189,248,0.35); }
          .card-head { display:flex; align-items:center; justify-content:space-between; gap:8px; flex-wrap:wrap; }
          .sub { color:#8b949e; font-size:12px; }
          .kpi { font-size:24px; font-weight:800; margin-top:8px; letter-spacing:-0.01em; }
          button { display:inline-flex; align-items:center; gap:8px; padding:9px 14px; border-radius:10px; border:1px solid rgba(56,189,248,0.25); background:#162032; color:#e6edf3; cursor:pointer; font-weight:600; font-size:13px; }
          button.btn-sm { padding:5px 10px; font-size:12px; border-radius:8px; }
          button.save-badge { padding:4px 9px; font-size:11px; font-weight:700; border-radius:999px; background:rgba(16,185,129,.16); color:#34d399; border:1px solid rgba(16,185,129,.4); white-space:nowrap; flex-shrink:0; }
          button.save-badge:hover:not(:disabled) { background:rgba(16,185,129,.28); border-color:#34d399; }
          button:hover:not(:disabled) { border-color:#38bdf8; background:#1c2940; }
          button.primary { background:#065f46; border-color:#10b981; }
          button.danger { background:#991b1b; border-color:#ef4444; }
          button:disabled { opacity:.5; cursor:not-allowed; }
          input[type="text"], input[type="number"], input[type="password"] { background:#0b1120; color:#e6edf3; border:1px solid rgba(56,189,248,0.22); border-radius:8px; padding:8px 11px; width:100%; box-sizing:border-box; min-width:0; }
          .form-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:12px; margin-top:12px; }
          .field { display:flex; flex-direction:column; gap:5px; font-size:12px; color:#cbd5e1; }
          .field.full { grid-column:1 / -1; }
          .field-row { display:flex; align-items:center; gap:8px; }
          .checks-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(310px,1fr)); gap:10px; margin-top:14px; }
          .chk-row { display:flex; align-items:center; justify-content:space-between; gap:10px; padding:7px 10px; background:rgba(255,255,255,0.02); border:1px solid rgba(56,189,248,0.12); border-radius:10px; }
          .chk { display:flex; align-items:center; gap:8px; font-size:13px; color:#cbd5e1; cursor:pointer; min-width:0; }
          .finding-row { display:flex; justify-content:space-between; align-items:center; gap:8px; padding:10px 12px; background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.05); border-radius:10px; }
          .bans-accordion { margin-top:12px; border:1px solid rgba(56,189,248,0.16); border-radius:10px; padding:8px 12px; background:rgba(15,23,42,0.45); }
          .bans-accordion summary { display:flex; justify-content:space-between; align-items:center; cursor:pointer; font-size:13px; font-weight:600; color:#cbd5e1; list-style:none; user-select:none; }
          .bans-accordion summary::-webkit-details-marker { display:none; }
          .bans-accordion .acc-chevron { color:#38bdf8; transition:transform .2s ease; display:inline-block; }
          .bans-accordion[open] .acc-chevron { transform:rotate(180deg); }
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
              <button id="btn-export-cfg" ${this._busy ? "disabled" : ""} title="Exporter la configuration sans les secrets">${_svgIcon("download", "#38bdf8", 16)} Sauvegarder config</button>
              <button id="btn-import-cfg" ${this._busy ? "disabled" : ""} title="Restaurer une configuration JSON">${_svgIcon("upload", "#38bdf8", 16)} Restaurer config</button>
              <input id="inp-import-cfg" type="file" accept="application/json,.json" style="display:none;" />
              <button id="btn-audit" ${this._busy ? "disabled" : ""}>${_svgIcon("audit", "#38bdf8", 16)} Lancer audit</button>
              ${
                s.fortress_mode
                  ? `<button class="primary" id="btn-release" ${this._busy ? "disabled" : ""}>${_svgIcon("fortressUnlock", "#34d399", 16)} Libérer Forteresse</button>`
                  : `<button class="danger" id="btn-lock" ${this._busy ? "disabled" : ""}>${_svgIcon("fortressLock", "#fca5a5", 16)} Mode Forteresse</button>`
              }
            </div>
          </div>

          <div class="status-nav">
            <div class="status-row-top">
              <div class="status-chip"><span>Watchdog</span> ${_statusBadge(probe.reachable ? "En ligne" : "Hors ligne", probe.reachable ? "online" : "offline")}</div>
              <div class="status-chip"><span>CrowdSec</span> ${_statusBadge(perim.configured ? (perim.online ? "En ligne" : "Hors ligne") : "Non configuré", perim.configured ? (perim.online ? "online" : "offline") : "unconfigured")}</div>
              <div class="status-chip"><span>AdGuard</span> ${_statusBadge(ag.configured ? (ag.online ? (ag.protection_enabled ? `${ag.blocked_pct ?? 0}%` : "Coupé") : "Hors ligne") : "Inactif", ag.configured ? (ag.online ? (ag.protection_enabled ? "online" : "warn") : "offline") : "unconfigured")}</div>
              <div class="status-chip"><span>DomoLink-Box</span> ${_statusBadge(s.box_bridge_available ? "En ligne" : "Absent", s.box_bridge_available ? "online" : "unconfigured")}</div>
              <div class="status-chip"><span>IP Ban HA</span> ${_statusBadge(s.ha_ip_ban_enabled ? "Actif" : "Inactif", s.ha_ip_ban_enabled ? "online" : "warn")}</div>
              <div class="status-chip"><span>TLS</span> ${_statusBadge(probe.cert_days_left != null ? (s.tls_expiring_soon ? `${probe.cert_days_left}j !` : `OK (${probe.cert_days_left}j)`) : "Inconnu", probe.cert_days_left != null ? (s.tls_expiring_soon ? "warn" : "online") : "unconfigured")}</div>
            </div>
            <div class="status-row-bottom">
              <div class="status-chip"><span>Ports WAN</span> ${_statusBadge(s.unexpected_ports ? "Sensibles" : ((s.exposed_ports || []).length ? `${s.exposed_ports.length} ouvert(s)` : "Fermés"), s.unexpected_ports ? "warn" : "online")}</div>
              <div class="status-chip"><span>Notifs Mobile</span> ${_statusBadge(s.notify_configured ? "Actives" : "Inactives", s.notify_configured ? "online" : "unconfigured")}</div>
              <div class="status-chip"><span>Forteresse</span> ${_statusBadge(s.fortress_mode ? "Verrouillé" : "Normal", s.fortress_mode ? "offline" : "online")}</div>
              <div class="tabs">
                <button class="tab-btn ${this._tab === "overview" ? "active" : ""}" data-tab="overview">${_svgIcon("score", "#38bdf8", 16)} Vue d'ensemble</button>
                <button class="tab-btn ${this._tab === "settings" ? "active" : ""}" data-tab="settings">${_svgIcon("settings", "#38bdf8", 16)} Paramètres</button>
                <button class="tab-btn ${this._tab === "tutorials" ? "active" : ""}" data-tab="tutorials">${_svgIcon("book", "#38bdf8", 16)} Tutos &amp; Guides</button>
              </div>
            </div>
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
      const bExport = sr.getElementById("btn-export-cfg");
      if (bExport) bExport.onclick = () => this._exportConfig();
      const inpImport = sr.getElementById("inp-import-cfg");
      const bImport = sr.getElementById("btn-import-cfg");
      if (bImport && inpImport) {
        bImport.onclick = () => inpImport.click();
        inpImport.onchange = () => {
          const f = inpImport.files && inpImport.files[0];
          inpImport.value = "";
          if (f) this._importConfigFile(f);
        };
      }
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
        sr.querySelectorAll("[data-save-key]").forEach((btn) => {
          btn.onclick = () => {
            const k = btn.getAttribute("data-save-key");
            if (!k) return;
            const inp = form.querySelector(`input[name="${k}"]`);
            if (!inp) return;
            let val;
            if (inp.type === "checkbox") val = Boolean(inp.checked);
            else if (inp.type === "number") val = Number(inp.value);
            else val = String(inp.value || "").trim();
            if (SECRET_KEYS.has(k) && !val) {
              this._msg = "Saisissez une valeur pour modifier ce secret";
              this._render();
              return;
            }
            this._call({ type: "domolink_shield/update_settings", settings: { [k]: val } }, `Paramètre « ${k} » enregistré`);
          };
        });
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
