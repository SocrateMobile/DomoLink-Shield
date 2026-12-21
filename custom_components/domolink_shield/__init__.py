"""DomoLink Shield integration for Home Assistant."""
from __future__ import annotations

import ipaddress
import logging
import os
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.service import async_register_admin_service

from .const import (
    CONF_ADGUARD_PASSWORD,
    CONF_ADGUARD_URL,
    CONF_ADGUARD_USERNAME,
    CONF_ALLOW_LOCKOUT_RISK,
    CONF_AUTO_RESPONSE,
    CONF_BAN_ON_PERIMETER,
    CONF_BOX_ENTRY_ID,
    CONF_CROWDSEC_BOUNCER_KEY,
    CONF_CROWDSEC_MACHINE_ID,
    CONF_CROWDSEC_MACHINE_PASSWORD,
    CONF_CROWDSEC_URL,
    CONF_DISTINCT_IP_THRESHOLD,
    CONF_EXTERNAL_URL,
    CONF_FAIL_CLOSED_PERIMETER_DOWN,
    CONF_HAS_VPN_FALLBACK,
    CONF_LOCKDOWN_DURATION_MIN,
    CONF_LOCKDOWN_ON_DISTRIBUTED,
    CONF_NOTIFY_SERVICE,
    CONF_PER_IP_THRESHOLD,
    CONF_PROBE_INTERVAL,
    CONF_SHOW_SIDEBAR_PANEL,
    CONF_TRUSTED_PROXY_IPS,
    CONF_WINDOW_SECONDS,
    DOMAIN,
    FRONTEND_URL_PATH,
    PANEL_FILE_NAME,
    PANEL_ICON,
    PANEL_NAME,
    PANEL_TITLE,
    PANEL_URL_PATH,
    PLATFORMS,
    SERVICE_BAN_IP,
    SERVICE_LOCKDOWN_NOW,
    SERVICE_RELEASE_NOW,
    SERVICE_RUN_AUDIT,
    SERVICE_UNBAN_IP,
    VERSION,
    WS_BAN_IP,
    WS_GET_SNAPSHOT,
    WS_LOCKDOWN,
    WS_RELEASE,
    WS_RUN_AUDIT,
    WS_UNBAN_IP,
    WS_UPDATE_SETTINGS,
)
from .coordinator import DomoLinkShieldCoordinator
from .detector import extract_ip_from_message

_LOGGER = logging.getLogger(__name__)


def _get_coordinator(hass: HomeAssistant) -> DomoLinkShieldCoordinator | None:
    for val in hass.data.get(DOMAIN, {}).values():
        if isinstance(val, DomoLinkShieldCoordinator):
            return val
    return None


async def async_sync_sidebar_panel(hass: HomeAssistant, show: bool) -> None:
    """Register or remove the DomoLink Shield sidebar panel dynamically."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    try:
        from homeassistant.components import frontend
    except ImportError:
        return

    if show:
        frontend.async_register_built_in_panel(
            hass,
            component_name="custom",
            sidebar_title=PANEL_TITLE,
            sidebar_icon=PANEL_ICON,
            frontend_url_path=PANEL_URL_PATH,
            config={
                "_panel_custom": {
                    "name": PANEL_NAME,
                    "embed_iframe": False,
                    "trust_external": False,
                    "module_url": f"{FRONTEND_URL_PATH}/{PANEL_FILE_NAME}?v={VERSION}",
                }
            },
            require_admin=True,
            update=True,
        )
        domain_data["panel_registered"] = True
    else:
        if domain_data.get("panel_registered") and hasattr(frontend, "async_remove_panel"):
            frontend.async_remove_panel(hass, PANEL_URL_PATH)
        domain_data["panel_registered"] = False


async def _async_register_frontend(hass: HomeAssistant, show_panel: bool = True) -> None:
    """Register static frontend path once and sync the sidebar panel state."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
    if not await hass.async_add_executor_job(os.path.isdir, frontend_dir):
        _LOGGER.warning("DomoLink Shield frontend directory not found: %s", frontend_dir)
        return
    try:
        from homeassistant.components.http import StaticPathConfig

        if not domain_data.get("static_registered"):
            if hasattr(hass.http, "async_register_static_paths"):
                await hass.http.async_register_static_paths(
                    [StaticPathConfig(FRONTEND_URL_PATH, frontend_dir, cache_headers=False)]
                )
            domain_data["static_registered"] = True

        await async_sync_sidebar_panel(hass, show_panel)
    except Exception as err:
        _LOGGER.warning("Shield frontend registration failed: %s", err)


def _register_websocket_commands(hass: HomeAssistant) -> None:
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get("ws_registered"):
        return

    @websocket_api.websocket_command({vol.Required("type"): WS_GET_SNAPSHOT})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_get_snapshot(
        hass: HomeAssistant,
        connection: websocket_api.ActiveConnection,
        msg: dict[str, Any],
    ) -> None:
        coord = _get_coordinator(hass)
        if coord is None:
            connection.send_error(msg["id"], "not_found", "DomoLink Shield not configured")
            return
        connection.send_result(msg["id"], coord.get_admin_snapshot())

    @websocket_api.websocket_command({vol.Required("type"): WS_RUN_AUDIT})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_run_audit(
        hass: HomeAssistant,
        connection: websocket_api.ActiveConnection,
        msg: dict[str, Any],
    ) -> None:
        coord = _get_coordinator(hass)
        if coord is None:
            connection.send_error(msg["id"], "not_found", "DomoLink Shield not configured")
            return
        await coord.async_request_refresh()
        connection.send_result(msg["id"], coord.get_admin_snapshot())

    @websocket_api.websocket_command(
        {
            vol.Required("type"): WS_LOCKDOWN,
            vol.Optional("reason", default="panel"): str,
            vol.Optional("duration_min"): vol.Coerce(int),
        }
    )
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_lockdown(
        hass: HomeAssistant,
        connection: websocket_api.ActiveConnection,
        msg: dict[str, Any],
    ) -> None:
        coord = _get_coordinator(hass)
        if coord is None:
            connection.send_error(msg["id"], "not_found", "DomoLink Shield not configured")
            return
        await coord.async_lockdown(
            reason=str(msg.get("reason") or "panel"),
            duration_min=msg.get("duration_min"),
        )
        connection.send_result(msg["id"], {"ok": True})

    @websocket_api.websocket_command(
        {
            vol.Required("type"): WS_RELEASE,
            vol.Optional("reason", default="panel"): str,
        }
    )
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_release(
        hass: HomeAssistant,
        connection: websocket_api.ActiveConnection,
        msg: dict[str, Any],
    ) -> None:
        coord = _get_coordinator(hass)
        if coord is None:
            connection.send_error(msg["id"], "not_found", "DomoLink Shield not configured")
            return
        await coord.async_release(reason=str(msg.get("reason") or "panel"))
        connection.send_result(msg["id"], {"ok": True})

    @websocket_api.websocket_command(
        {
            vol.Required("type"): WS_BAN_IP,
            vol.Required("ip"): str,
            vol.Optional("duration", default="4h"): str,
            vol.Optional("reason", default="manual_panel"): str,
        }
    )
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_ban_ip(
        hass: HomeAssistant,
        connection: websocket_api.ActiveConnection,
        msg: dict[str, Any],
    ) -> None:
        coord = _get_coordinator(hass)
        if coord is None:
            connection.send_error(msg["id"], "not_found", "DomoLink Shield not configured")
            return
        await coord.crowdsec.async_ban_ip(
            str(msg["ip"]).strip(),
            duration=str(msg.get("duration") or "4h"),
            reason=str(msg.get("reason") or "manual_panel"),
        )
        await coord.async_request_refresh()
        connection.send_result(msg["id"], {"ok": True})

    @websocket_api.websocket_command(
        {
            vol.Required("type"): WS_UPDATE_SETTINGS,
            vol.Required("settings"): {
                vol.Optional(CONF_EXTERNAL_URL): str,
                vol.Optional(CONF_PROBE_INTERVAL): vol.All(
                    vol.Coerce(int), vol.Range(min=60, max=3600)
                ),
                vol.Optional(CONF_TRUSTED_PROXY_IPS): str,
                vol.Optional(CONF_CROWDSEC_URL): str,
                vol.Optional(CONF_CROWDSEC_BOUNCER_KEY): str,
                vol.Optional(CONF_CROWDSEC_MACHINE_ID): str,
                vol.Optional(CONF_CROWDSEC_MACHINE_PASSWORD): str,
                vol.Optional(CONF_BOX_ENTRY_ID): str,
                vol.Optional(CONF_HAS_VPN_FALLBACK): bool,
                vol.Optional(CONF_ALLOW_LOCKOUT_RISK): bool,
                vol.Optional(CONF_AUTO_RESPONSE): bool,
                vol.Optional(CONF_BAN_ON_PERIMETER): bool,
                vol.Optional(CONF_LOCKDOWN_ON_DISTRIBUTED): bool,
                vol.Optional(CONF_FAIL_CLOSED_PERIMETER_DOWN): bool,
                vol.Optional(CONF_LOCKDOWN_DURATION_MIN): vol.All(
                    vol.Coerce(int), vol.Range(min=0, max=1440)
                ),
                vol.Optional(CONF_PER_IP_THRESHOLD): vol.All(
                    vol.Coerce(int), vol.Range(min=2, max=50)
                ),
                vol.Optional(CONF_DISTINCT_IP_THRESHOLD): vol.All(
                    vol.Coerce(int), vol.Range(min=2, max=50)
                ),
                vol.Optional(CONF_WINDOW_SECONDS): vol.All(
                    vol.Coerce(int), vol.Range(min=30, max=3600)
                ),
                vol.Optional(CONF_SHOW_SIDEBAR_PANEL): bool,
                vol.Optional(CONF_NOTIFY_SERVICE): str,
                vol.Optional(CONF_ADGUARD_URL): str,
                vol.Optional(CONF_ADGUARD_USERNAME): str,
                vol.Optional(CONF_ADGUARD_PASSWORD): str,
            },
        }
    )
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_update_settings(
        hass: HomeAssistant,
        connection: websocket_api.ActiveConnection,
        msg: dict[str, Any],
    ) -> None:
        coord = _get_coordinator(hass)
        if coord is None:
            connection.send_error(msg["id"], "not_found", "DomoLink Shield not configured")
            return
        incoming = dict(msg.get("settings") or {})
        new_opts = dict(coord.entry.options or {})
        for key, val in incoming.items():
            if key in (
                CONF_CROWDSEC_BOUNCER_KEY,
                CONF_CROWDSEC_MACHINE_PASSWORD,
                CONF_ADGUARD_PASSWORD,
            ):
                cleaned = str(val).strip()
                if cleaned:
                    new_opts[key] = cleaned
            elif isinstance(val, str):
                new_opts[key] = val.strip()
            else:
                new_opts[key] = val
        hass.config_entries.async_update_entry(coord.entry, options=new_opts)
        connection.send_result(msg["id"], coord.get_admin_snapshot())

    @websocket_api.websocket_command(
        {
            vol.Required("type"): WS_UNBAN_IP,
            vol.Required("ip"): str,
        }
    )
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_unban_ip(
        hass: HomeAssistant,
        connection: websocket_api.ActiveConnection,
        msg: dict[str, Any],
    ) -> None:
        coord = _get_coordinator(hass)
        if coord is None:
            connection.send_error(msg["id"], "not_found", "DomoLink Shield not configured")
            return
        await coord.crowdsec.async_unban_ip(str(msg["ip"]).strip())
        await coord.async_request_refresh()
        connection.send_result(msg["id"], coord.get_admin_snapshot())

    websocket_api.async_register_command(hass, ws_get_snapshot)
    websocket_api.async_register_command(hass, ws_run_audit)
    websocket_api.async_register_command(hass, ws_lockdown)
    websocket_api.async_register_command(hass, ws_release)
    websocket_api.async_register_command(hass, ws_ban_ip)
    websocket_api.async_register_command(hass, ws_unban_ip)
    websocket_api.async_register_command(hass, ws_update_settings)
    domain_data["ws_registered"] = True


def _register_services(hass: HomeAssistant) -> None:
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get("services_registered"):
        return

    async def handle_run_audit(call: ServiceCall) -> None:
        coord = _get_coordinator(hass)
        if coord is not None:
            await coord.async_request_refresh()

    async def handle_lockdown(call: ServiceCall) -> None:
        coord = _get_coordinator(hass)
        if coord is not None:
            dur = call.data.get("duration_minutes")
            await coord.async_lockdown(
                reason=str(call.data.get("reason") or "service"),
                duration_min=int(dur) if dur is not None else None,
            )

    async def handle_release(call: ServiceCall) -> None:
        coord = _get_coordinator(hass)
        if coord is not None:
            await coord.async_release(reason=str(call.data.get("reason") or "service"))

    async def handle_ban_ip(call: ServiceCall) -> None:
        coord = _get_coordinator(hass)
        ip = str(call.data.get("ip") or "").strip()
        if coord is not None and ip:
            await coord.crowdsec.async_ban_ip(
                ip,
                duration=str(call.data.get("duration") or "4h"),
                reason=str(call.data.get("reason") or "service"),
            )
            await coord.async_request_refresh()

    async def handle_unban_ip(call: ServiceCall) -> None:
        coord = _get_coordinator(hass)
        ip = str(call.data.get("ip") or "").strip()
        if coord is not None and ip:
            await coord.crowdsec.async_unban_ip(ip)
            await coord.async_request_refresh()

    def _validate_ip_address(value: Any) -> str:
        text = str(value or "").strip()
        if not text:
            raise vol.Invalid("IP address is required")
        try:
            return str(ipaddress.ip_address(text))
        except ValueError as err:
            raise vol.Invalid(f"Invalid IP address: {text}") from err

    schema_lockdown = vol.Schema(
        {
            vol.Optional("reason", default="service"): vol.All(str, vol.Length(max=200)),
            vol.Optional("duration_minutes"): vol.All(vol.Coerce(int), vol.Range(min=1, max=1440)),
        }
    )
    schema_release = vol.Schema(
        {
            vol.Optional("reason", default="service"): vol.All(str, vol.Length(max=200)),
        }
    )
    schema_ban_ip = vol.Schema(
        {
            vol.Required("ip"): _validate_ip_address,
            vol.Optional("duration", default="4h"): vol.All(str, vol.Length(min=1, max=32)),
            vol.Optional("reason", default="service"): vol.All(str, vol.Length(max=200)),
        }
    )
    schema_unban_ip = vol.Schema(
        {
            vol.Required("ip"): _validate_ip_address,
        }
    )

    async_register_admin_service(hass, DOMAIN, SERVICE_RUN_AUDIT, handle_run_audit)
    async_register_admin_service(hass, DOMAIN, SERVICE_LOCKDOWN_NOW, handle_lockdown, schema=schema_lockdown)
    async_register_admin_service(hass, DOMAIN, SERVICE_RELEASE_NOW, handle_release, schema=schema_release)
    async_register_admin_service(hass, DOMAIN, SERVICE_BAN_IP, handle_ban_ip, schema=schema_ban_ip)
    async_register_admin_service(hass, DOMAIN, SERVICE_UNBAN_IP, handle_unban_ip, schema=schema_unban_ip)
    domain_data["services_registered"] = True


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up DomoLink Shield from a ConfigEntry."""
    hass.data.setdefault(DOMAIN, {})
    coord = DomoLinkShieldCoordinator(hass, entry)
    await coord.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = coord
    await _async_register_frontend(hass, show_panel=coord.show_sidebar_panel)
    _register_websocket_commands(hass)
    _register_services(hass)

    # Listen to persistent_notification signal for http-login failed attempts
    try:
        from homeassistant.components.persistent_notification import SIGNAL_PERSISTENT_NOTIFICATIONS_UPDATED

        def _on_pn_update(_update_type: str, notifications: dict[str, Any]) -> None:
            notif = notifications.get("http-login") if isinstance(notifications, dict) else None
            if isinstance(notif, dict):
                ip = extract_ip_from_message(str(notif.get("message") or ""))
                if ip:
                    hass.async_create_task(coord.async_handle_login_failure_ip(ip))

        entry.async_on_unload(
            async_dispatcher_connect(
                hass, SIGNAL_PERSISTENT_NOTIFICATIONS_UPDATED, _on_pn_update
            )
        )
    except Exception:
        pass

    # Subscribe to DomoLink-Box shield state events (thread-safe onto HA event loop)
    def _on_box_shield_event(payload: dict[str, Any]) -> None:
        locked = bool(payload.get("locked", False))

        def _apply() -> None:
            coord.fortress_mode = locked
            coord.async_set_updated_data(coord.get_admin_snapshot())

        hass.loop.call_soon_threadsafe(_apply)

    entry.async_on_unload(coord.box_bridge.async_subscribe(_on_box_shield_event))

    # Listen to Companion App actionable notification responses
    def _on_mobile_action(event: Any) -> None:
        action = str((getattr(event, "data", None) or {}).get("action") or "")
        if action == "SHIELD_LOCKDOWN":
            hass.async_create_task(coord.async_lockdown(reason="mobile_push"))
        elif action.startswith("SHIELD_BAN_"):
            target_ip = action.removeprefix("SHIELD_BAN_").strip()
            if target_ip and coord.crowdsec.can_write_bans:
                hass.async_create_task(coord.crowdsec.async_ban_ip(target_ip, reason="mobile_push"))

    entry.async_on_unload(hass.bus.async_listen("mobile_app_notification_action", _on_mobile_action))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        domain_data = hass.data.get(DOMAIN, {})
        domain_data.pop(entry.entry_id, None)
        if not any(isinstance(v, DomoLinkShieldCoordinator) for v in domain_data.values()):
            await async_sync_sidebar_panel(hass, False)
    return unload_ok
