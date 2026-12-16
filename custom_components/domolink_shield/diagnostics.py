"""Diagnostics support for DomoLink Shield (with strict redaction)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN, TO_REDACT


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return redacted diagnostics for a DomoLink Shield config entry."""
    coord = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    snapshot = coord.get_admin_snapshot() if coord is not None else {}
    return {
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "options": async_redact_data(dict(entry.options or {}), TO_REDACT),
        "snapshot": async_redact_data(snapshot, TO_REDACT),
    }
