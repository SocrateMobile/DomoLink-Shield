"""Loose-coupled bridge to DomoLink-Box services and events."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

BOX_DOMAIN = "domolink_box"
BOX_EVENT_SHIELD_STATE = f"{BOX_DOMAIN}_shield_state"


class BoxBridge:
    """Interact with DomoLink-Box solely via HA services, states, and bus events."""

    def __init__(self, hass: Any, box_entry_id: str | None = None) -> None:
        self._hass = hass
        self._box_entry_id = (box_entry_id or "").strip() or None
        self._last_shield_locked: bool = False

    @property
    def available(self) -> bool:
        """Return True if domolink_box shield services are registered."""
        services = getattr(self._hass, "services", None)
        if services is None:
            return False
        return bool(services.has_service(BOX_DOMAIN, "shield_lockdown"))

    async def async_lockdown(
        self,
        reason: str = "shield",
        duration_min: int | None = None,
        rule_filter: str = "tagged",
    ) -> None:
        """Call domolink_box.shield_lockdown."""
        data: dict[str, Any] = {"reason": reason, "rule_filter": rule_filter}
        if self._box_entry_id:
            data["entry_id"] = self._box_entry_id
        if duration_min is not None and duration_min > 0:
            data["duration_minutes"] = int(duration_min)
        await self._hass.services.async_call(BOX_DOMAIN, "shield_lockdown", data, blocking=True)

    async def async_release(self, reason: str = "shield") -> None:
        """Call domolink_box.shield_release."""
        data: dict[str, Any] = {"reason": reason}
        if self._box_entry_id:
            data["entry_id"] = self._box_entry_id
        await self._hass.services.async_call(BOX_DOMAIN, "shield_release", data, blocking=True)

    def get_box_context(self) -> dict[str, Any] | None:
        """Read non-sensitive box exposure/lock state from domolink_box coordinator if present."""
        domain_data = getattr(self._hass, "data", {}).get(BOX_DOMAIN)
        if not isinstance(domain_data, dict):
            return None
        for eid, val in domain_data.items():
            if self._box_entry_id and eid != self._box_entry_id:
                continue
            data = getattr(val, "data", None)
            store = getattr(val, "store", None)
            if data is None:
                continue
            exp = getattr(data, "exposure", None)
            wan = getattr(data, "wan", None)
            shield_snap = store.get_shield_snapshot() if store is not None else {}
            locked = bool(shield_snap.get("locked", False))
            self._last_shield_locked = locked
            return {
                "entry_id": eid,
                "wan_connected": bool(getattr(wan, "connected", True)) if wan else True,
                "shield_locked": locked,
                "remote_access_enabled": getattr(exp, "remote_access_enabled", None) if exp else None,
                "vpn_wireguard_enabled": getattr(exp, "vpn_server_wireguard_enabled", None) if exp else None,
                "exposed_ports": list(getattr(exp, "exposed_ports", []) or []) if exp else [],
            }
        return None

    def async_subscribe(self, callback: Callable[[dict[str, Any]], None]) -> Callable[[], None]:
        """Subscribe to domolink_box_shield_state events."""
        bus = getattr(self._hass, "bus", None)
        if bus is None:
            return lambda: None

        def _on_event(event: Any) -> None:
            payload = dict(getattr(event, "data", None) or {})
            if self._box_entry_id and payload.get("entry_id") not in (None, self._box_entry_id):
                return
            self._last_shield_locked = bool(payload.get("locked", False))
            callback(payload)

        return bus.async_listen(BOX_EVENT_SHIELD_STATE, _on_event)
