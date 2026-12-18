"""Read-only Home Assistant & router security posture audit."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Literal


@dataclass(slots=True, frozen=True)
class AuditFinding:
    """Single security posture finding."""

    key: str
    severity: Literal["info", "warning", "critical"]
    weight: int
    translation_key: str
    detail: str = ""


def compute_score(findings: list[AuditFinding]) -> int:
    """Compute bounded 0..100 security score from audit findings."""
    penalty = sum(max(0, f.weight) for f in findings)
    return max(0, min(100, 100 - penalty))


def _detect_http_ban_and_proxies(hass: Any, http_obj: Any) -> tuple[bool | None, Any, bool, list[Any]]:
    """Inspect legacy hass.http attributes as well as HA 2026.8+ UI config/app state."""
    ip_ban = getattr(http_obj, "ip_ban_enabled", None)
    login_thresh = getattr(http_obj, "login_attempts_threshold", None)
    use_xff = bool(getattr(http_obj, "use_x_forwarded_for", False))
    trusted = list(getattr(http_obj, "trusted_proxies", None) or [])

    # HA 2026.8+ stores HTTP server settings in UI config entries / .storage
    config_entries = getattr(hass, "config_entries", None)
    if config_entries is not None and hasattr(config_entries, "async_entries"):
        try:
            for entry in config_entries.async_entries("http") or []:
                merged = {**(getattr(entry, "data", None) or {}), **(getattr(entry, "options", None) or {})}
                if "ip_ban_enabled" in merged and ip_ban is None:
                    ip_ban = bool(merged["ip_ban_enabled"])
                if "login_attempts_threshold" in merged and login_thresh is None:
                    login_thresh = merged["login_attempts_threshold"]
                if "use_x_forwarded_for" in merged:
                    use_xff = bool(merged["use_x_forwarded_for"])
                if "trusted_proxies" in merged and not trusted:
                    trusted = list(merged["trusted_proxies"] or [])
        except Exception:
            pass

    # Fallback: check aiohttp app middlewares/state for active ban manager
    if ip_ban is None and not login_thresh:
        app = getattr(http_obj, "app", None)
        if app is not None:
            middlewares = getattr(app, "middlewares", None) or ()
            if any("ban" in str(m).lower() for m in middlewares):
                ip_ban = True
            elif any("ban" in str(k).lower() for k in getattr(app, "keys", lambda: ())()):
                ip_ban = True

    return ip_ban, login_thresh, use_xff, trusted


async def async_run_ha_audit(
    hass: Any,
    *,
    external_url: str = "",
    has_crowdsec: bool = False,
    has_vpn_fallback: bool = False,
    box_context: dict[str, Any] | None = None,
    cert_days_left: int | None = None,
) -> list[AuditFinding]:
    """Run read-only security checks on Home Assistant and optional router context."""
    findings: list[AuditFinding] = []

    # 1. HTTP ip_ban & trusted_proxies check (supports both YAML and HA 2026.8+ UI)
    http_obj = getattr(hass, "http", None)
    if http_obj is not None:
        ip_ban, login_thresh, use_xff, trusted = _detect_http_ban_and_proxies(hass, http_obj)
        thresh_disabled = login_thresh is not None and int(login_thresh) < 0
        if ip_ban is False or thresh_disabled or (ip_ban is None and not login_thresh):
            findings.append(
                AuditFinding(
                    key="ip_ban_disabled",
                    severity="critical",
                    weight=20,
                    translation_key="ip_ban_disabled",
                    detail="http.ip_ban_enabled / login_attempts_threshold not active",
                )
            )
        if use_xff and (not trusted or any(str(p) in ("0.0.0.0/0", "::/0") for p in trusted)):
            findings.append(
                AuditFinding(
                    key="open_trusted_proxies",
                    severity="critical",
                    weight=20,
                    translation_key="open_trusted_proxies",
                    detail="use_x_forwarded_for enabled without restricted trusted_proxies",
                )
            )

    # 2. External URL HTTPS check
    ext = (external_url or getattr(getattr(hass, "config", None), "external_url", "") or "").strip()
    if ext.lower().startswith("http://"):
        findings.append(
            AuditFinding(
                key="external_http_unencrypted",
                severity="critical",
                weight=25,
                translation_key="external_http_unencrypted",
                detail=f"External URL uses plaintext HTTP ({ext})",
            )
        )

    # 3. Auth users: admin without MFA & stale long-lived tokens
    auth_obj = getattr(hass, "auth", None)
    if auth_obj is not None and hasattr(auth_obj, "async_get_users"):
        try:
            users = await auth_obj.async_get_users()
        except Exception:
            users = []
        now = datetime.now(timezone.utc)
        old_tokens = 0
        for u in users:
            if not getattr(u, "is_active", True) or getattr(u, "system_generated", False):
                continue
            if getattr(u, "is_admin", False):
                mfa = getattr(u, "mfa_modules", None)
                if mfa is not None and len(mfa) == 0:
                    findings.append(
                        AuditFinding(
                            key=f"admin_no_mfa_{getattr(u, 'id', 'unknown')}",
                            severity="warning",
                            weight=10,
                            translation_key="admin_no_mfa",
                            detail=f"Admin user {getattr(u, 'name', 'admin')} has no MFA configured",
                        )
                    )
            tokens = getattr(u, "refresh_tokens", None) or {}
            token_iter = tokens.values() if isinstance(tokens, dict) else tokens
            for tok in token_iter:
                if getattr(tok, "token_type", "") == "long_lived_access_token":
                    created = getattr(tok, "created_at", None)
                    if isinstance(created, datetime):
                        if created.tzinfo is None:
                            created = created.replace(tzinfo=timezone.utc)
                        if now - created > timedelta(days=365):
                            old_tokens += 1
        if old_tokens > 0:
            findings.append(
                AuditFinding(
                    key="stale_long_lived_tokens",
                    severity="warning",
                    weight=10,
                    translation_key="stale_long_lived_tokens",
                    detail=f"{old_tokens} long-lived access token(s) older than 1 year",
                )
            )

    # 4. Router exposure check (from DomoLink-Box context)
    if isinstance(box_context, dict):
        exposed_ports = [int(p) for p in (box_context.get("exposed_ports") or []) if str(p).isdigit()]
        if 8123 in exposed_ports or 6969 in exposed_ports:
            if not has_crowdsec:
                findings.append(
                    AuditFinding(
                        key="direct_ha_port_exposed",
                        severity="critical",
                        weight=20,
                        translation_key="direct_ha_port_exposed",
                        detail="Direct HA port exposed on router without perimeter WAF/CrowdSec",
                    )
                )
        risky_ports = sorted({p for p in exposed_ports if p in (22, 23, 3389, 5900, 8080)})
        if risky_ports:
            findings.append(
                AuditFinding(
                    key="unexpected_exposed_ports",
                    severity="warning",
                    weight=10,
                    translation_key="unexpected_exposed_ports",
                    detail=f"Sensitive WAN ports exposed: {', '.join(map(str, risky_ports))}",
                )
            )
        if box_context.get("remote_access_enabled") is True:
            findings.append(
                AuditFinding(
                    key="box_remote_access_open",
                    severity="warning",
                    weight=10,
                    translation_key="box_remote_access_open",
                    detail="Router remote admin interface is open to WAN",
                )
            )

    # 5. TLS certificate expiry warning (< 14 days)
    if cert_days_left is not None and cert_days_left <= 14:
        findings.append(
            AuditFinding(
                key="tls_cert_expiring_soon",
                severity="warning",
                weight=10,
                translation_key="tls_cert_expiring_soon",
                detail=f"TLS certificate expires in {cert_days_left} day(s)",
            )
        )

    # 6. Perimeter protection check
    if not has_crowdsec and not has_vpn_fallback:
        findings.append(
            AuditFinding(
                key="no_perimeter_barricade",
                severity="warning",
                weight=10,
                translation_key="no_perimeter_barricade",
                detail="Neither CrowdSec perimeter nor WireGuard VPN fallback is configured",
            )
        )

    return findings
