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


async def async_run_ha_audit(
    hass: Any,
    *,
    external_url: str = "",
    has_crowdsec: bool = False,
    has_vpn_fallback: bool = False,
    box_context: dict[str, Any] | None = None,
) -> list[AuditFinding]:
    """Run read-only security checks on Home Assistant and optional router context."""
    findings: list[AuditFinding] = []

    # 1. HTTP ip_ban & trusted_proxies check
    http_obj = getattr(hass, "http", None)
    if http_obj is not None:
        ip_ban = getattr(http_obj, "ip_ban_enabled", None)
        login_thresh = getattr(http_obj, "login_attempts_threshold", None)
        if ip_ban is False or (ip_ban is None and not login_thresh):
            findings.append(
                AuditFinding(
                    key="ip_ban_disabled",
                    severity="critical",
                    weight=20,
                    translation_key="ip_ban_disabled",
                    detail="http.ip_ban_enabled / login_attempts_threshold not active",
                )
            )
        use_xff = getattr(http_obj, "use_x_forwarded_for", False)
        trusted = getattr(http_obj, "trusted_proxies", None) or []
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
        exposed_ports = box_context.get("exposed_ports") or []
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

    # 5. Perimeter protection check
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
