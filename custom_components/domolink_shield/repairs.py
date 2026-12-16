"""Home Assistant Repairs issue synchronization for DomoLink Shield."""
from __future__ import annotations

from typing import Any

from .audit import AuditFinding
from .const import DOMAIN


def async_sync_repairs(hass: Any, findings: list[AuditFinding]) -> None:
    """Create or clear HA repair issues matching current audit findings."""
    try:
        from homeassistant.helpers import issue_registry as ir
    except ImportError:
        return

    active_keys = {f.key for f in findings if f.severity in ("warning", "critical")}
    for finding in findings:
        if finding.severity not in ("warning", "critical"):
            continue
        sev = (
            ir.IssueSeverity.ERROR
            if finding.severity == "critical"
            else ir.IssueSeverity.WARNING
        )
        ir.async_create_issue(
            hass,
            DOMAIN,
            finding.key,
            is_fixable=False,
            severity=sev,
            translation_key=finding.translation_key,
            translation_placeholders={"detail": finding.detail},
        )

    known_prefix_keys = {
        "ip_ban_disabled",
        "open_trusted_proxies",
        "external_http_unencrypted",
        "stale_long_lived_tokens",
        "direct_ha_port_exposed",
        "box_remote_access_open",
        "no_perimeter_barricade",
    }
    for key in known_prefix_keys - active_keys:
        ir.async_delete_issue(hass, DOMAIN, key)
