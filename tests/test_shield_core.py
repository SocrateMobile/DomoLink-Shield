"""Unit tests for DomoLink Shield core, CrowdSec client, BoxBridge, and config flow."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
import sys
import types
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.domolink_shield import (
    _register_websocket_commands,
    async_sync_sidebar_panel,
)
from custom_components.domolink_shield.audit import async_run_ha_audit, compute_score
from custom_components.domolink_shield.box_bridge import BoxBridge
from custom_components.domolink_shield.config_flow import (
    DomoLinkShieldConfigFlow,
    DomoLinkShieldOptionsFlowHandler,
)
from custom_components.domolink_shield.const import (
    CONF_ALLOW_LOCKOUT_RISK,
    CONF_HAS_VPN_FALLBACK,
    CONF_LOCKDOWN_ON_DISTRIBUTED,
    CONF_SHOW_SIDEBAR_PANEL,
    DOMAIN,
    PANEL_URL_PATH,
)
from custom_components.domolink_shield.crowdsec import CrowdSecClient, CrowdSecError
from custom_components.domolink_shield.detector import (
    LoginFailureDetector,
    extract_ip_from_message,
    is_ignored_ip,
)
from custom_components.domolink_shield.policy import (
    ShieldContext,
    ShieldPolicy,
    decide,
)
from custom_components.domolink_shield.watchdog import _classify_failure


def test_audit_detects_weaknesses_and_bounds_score() -> None:
    hass = MagicMock()
    hass.http = types.SimpleNamespace(
        ip_ban_enabled=False,
        login_attempts_threshold=None,
        use_x_forwarded_for=True,
        trusted_proxies=["0.0.0.0/0"],
    )
    hass.config = types.SimpleNamespace(external_url="http://enghien.ddns.net:6969")
    hass.auth.async_get_users = AsyncMock(
        return_value=[types.SimpleNamespace(id="u1", name="Admin", is_active=True, system_generated=False, is_admin=True, mfa_modules=[], refresh_tokens={})]
    )
    findings = asyncio.run(
        async_run_ha_audit(
            hass,
            external_url="http://enghien.ddns.net:6969",
            has_crowdsec=False,
            has_vpn_fallback=False,
            box_context={"exposed_ports": [6969], "remote_access_enabled": True},
        )
    )
    keys = {f.key for f in findings}
    assert "ip_ban_disabled" in keys
    assert "open_trusted_proxies" in keys
    assert "external_http_unencrypted" in keys
    assert "direct_ha_port_exposed" in keys
    assert "box_remote_access_open" in keys
    assert "no_perimeter_barricade" in keys
    assert 0 <= compute_score(findings) <= 100


def test_detector_ip_extraction_sliding_window_and_distributed() -> None:
    assert extract_ip_from_message("Login attempt failed from 93.184.216.34") == "93.184.216.34"
    assert extract_ip_from_message("No IP here") is None
    assert is_ignored_ip("192.168.1.50") is True
    assert is_ignored_ip("127.0.0.1") is True
    assert is_ignored_ip("93.184.216.34", trusted_proxies={"93.184.216.34"}) is True
    assert is_ignored_ip("93.184.216.34") is False

    det = LoginFailureDetector(window_s=60, per_ip_threshold=2, distinct_ip_threshold=2)
    assert det.record_failure("192.168.1.10", 100.0).level == "none"
    assert det.record_failure("93.184.216.34", 100.0).level == "none"
    assert det.record_failure("93.184.216.34", 101.0).level == "ip_abuse"
    assert det.record_failure("151.101.1.69", 102.0).level == "none"  # 1st fail for IP2
    # 2nd fail for IP2 triggers distributed_attack
    assert det.record_failure("151.101.1.69", 103.0).level == "distributed_attack"
    # After window expiry, counts reset
    assert det.record_failure("8.8.4.4", 200.0).level == "none"


def test_policy_anti_lockout_and_cooldown() -> None:
    det = LoginFailureDetector(window_s=60, per_ip_threshold=1, distinct_ip_threshold=1)
    verdict = det.record_failure("93.184.216.35", 100.0)
    assert verdict.level == "distributed_attack"

    ctx = ShieldContext(
        now=100.0,
        already_locked=False,
        last_lockdown_at=None,
        crowdsec_available=True,
        box_bridge_available=True,
    )
    # Without VPN or explicit lockout confirmation, lockdown is blocked
    no_escape = ShieldPolicy(
        auto_response=True,
        ban_on_perimeter=True,
        lockdown_on_distributed_attack=True,
        lockdown_duration_min=30,
        fail_closed_if_perimeter_down=False,
        has_lockout_escape=False,
    )
    kinds = [a.kind for a in decide(verdict, ctx, no_escape)]
    assert "ban_ip" in kinds and "lockdown" not in kinds

    # With VPN fallback, lockdown is emitted
    with_escape = ShieldPolicy(
        auto_response=True,
        ban_on_perimeter=True,
        lockdown_on_distributed_attack=True,
        lockdown_duration_min=30,
        fail_closed_if_perimeter_down=False,
        has_lockout_escape=True,
    )
    kinds_ok = [a.kind for a in decide(verdict, ctx, with_escape)]
    assert kinds_ok == ["notify", "ban_ip", "lockdown"]

    # Already locked -> no duplicate lockdown
    ctx_locked = ShieldContext(
        now=105.0,
        already_locked=True,
        last_lockdown_at=100.0,
        crowdsec_available=True,
        box_bridge_available=True,
    )
    assert "lockdown" not in [a.kind for a in decide(verdict, ctx_locked, with_escape)]


def test_watchdog_classify_failure() -> None:
    assert _classify_failure("timeout", {"shield_locked": True, "wan_connected": True}) == "nat_locked_by_shield"
    assert _classify_failure("timeout", {"shield_locked": False, "wan_connected": False}) == "wan_down"
    assert _classify_failure("timeout", None) == "timeout"


def test_crowdsec_client_permissions() -> None:
    session = MagicMock()
    ro = CrowdSecClient(session, "http://192.168.1.50:8080", bouncer_key="bk")
    assert ro.configured is True
    assert ro.can_write_bans is False
    with pytest.raises(CrowdSecError):
        asyncio.run(ro.async_ban_ip("203.0.113.1"))


def test_box_bridge_service_calls_and_events() -> None:
    callbacks: list[Any] = []
    hass = MagicMock()
    hass.services.has_service = lambda dom, srv: dom == "domolink_box" and srv == "shield_lockdown"
    hass.services.async_call = AsyncMock()
    hass.bus.async_listen = lambda ev, cb: callbacks.append(cb) or (lambda: None)
    hass.data = {}

    bridge = BoxBridge(hass)
    assert bridge.available is True
    asyncio.run(bridge.async_lockdown(reason="attack", duration_min=45))
    hass.services.async_call.assert_awaited_once_with(
        "domolink_box",
        "shield_lockdown",
        {"reason": "attack", "rule_filter": "tagged", "duration_minutes": 45},
        blocking=True,
    )

    received: list[dict[str, Any]] = []
    bridge.async_subscribe(lambda p: received.append(p))
    callbacks[0](types.SimpleNamespace(data={"locked": True}))
    assert received == [{"locked": True}]


def test_config_flow_options_and_ws_admin() -> None:
    assert "__init__" not in DomoLinkShieldOptionsFlowHandler.__dict__
    flow = DomoLinkShieldConfigFlow()
    flow.hass = MagicMock()
    res = asyncio.run(
        flow.async_step_policy(
            {
                CONF_HAS_VPN_FALLBACK: False,
                CONF_ALLOW_LOCKOUT_RISK: False,
                CONF_LOCKDOWN_ON_DISTRIBUTED: True,
            }
        )
    )
    assert res["type"] == "form" and res["errors"]["base"] == "lockout_escape_required"

    ws_mod = sys.modules["homeassistant.components.websocket_api"]
    ws_mod._commands.clear()
    hass = MagicMock()
    hass.data = {DOMAIN: {}}
    _register_websocket_commands(hass)
    assert len(ws_mod._commands) == 7
    assert all(getattr(c, "_require_admin", False) is True for c in ws_mod._commands)

    comp = Path(__file__).resolve().parent.parent / "custom_components" / "domolink_shield"
    for jf in ("manifest.json", "strings.json", "translations/en.json", "translations/fr.json"):
        json.loads((comp / jf).read_text(encoding="utf-8"))


def test_sidebar_panel_sync_and_options() -> None:
    frontend_mod = sys.modules["homeassistant.components.frontend"]
    frontend_mod.async_register_built_in_panel = MagicMock()
    frontend_mod.async_remove_panel = MagicMock()

    hass = MagicMock()
    hass.data = {DOMAIN: {}}
    asyncio.run(async_sync_sidebar_panel(hass, True))
    frontend_mod.async_register_built_in_panel.assert_called_once()
    kwargs = frontend_mod.async_register_built_in_panel.call_args.kwargs
    assert kwargs["update"] is True
    assert kwargs["require_admin"] is True
    assert kwargs["frontend_url_path"] == PANEL_URL_PATH
    assert hass.data[DOMAIN]["panel_registered"] is True

    asyncio.run(async_sync_sidebar_panel(hass, False))
    frontend_mod.async_remove_panel.assert_called_once_with(hass, PANEL_URL_PATH)
    assert hass.data[DOMAIN]["panel_registered"] is False

    # Options flow exposes CONF_SHOW_SIDEBAR_PANEL
    opt = DomoLinkShieldOptionsFlowHandler()
    opt.hass = MagicMock()
    opt.config_entry = types.SimpleNamespace(data={}, options={})
    form_res = asyncio.run(opt.async_step_init(None))
    schema_keys = {k.schema for k in form_res["data_schema"].schema}
    assert CONF_SHOW_SIDEBAR_PANEL in schema_keys


def test_brand_assets_hassfest_dimensions() -> None:
    import struct

    brand_dir = (
        Path(__file__).resolve().parent.parent
        / "custom_components"
        / "domolink_shield"
        / "brand"
    )
    expected = {
        "icon.png": (256, 256),
        "icon@2x.png": (512, 512),
        "logo.png": (750, 240),
        "logo@2x.png": (1500, 480),
    }
    for fname, dims in expected.items():
        data = (brand_dir / fname).read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        w, h = struct.unpack(">II", data[16:24])
        assert (w, h) == dims


def test_ws_update_settings_preserves_secrets() -> None:
    from custom_components.domolink_shield.coordinator import DomoLinkShieldCoordinator

    ws_mod = sys.modules["homeassistant.components.websocket_api"]
    ws_mod._commands.clear()
    hass = MagicMock()
    hass.data = {DOMAIN: {}}
    entry = types.SimpleNamespace(
        entry_id="e1",
        data={"crowdsec_bouncer_key": "keep-me", "external_url": "https://old.example"},
        options={"probe_interval": 300},
    )
    coord = DomoLinkShieldCoordinator(hass, entry)
    hass.data[DOMAIN]["e1"] = coord
    _register_websocket_commands(hass)

    ws_update = ws_mod._commands[-1]
    conn = MagicMock()
    asyncio.run(
        ws_update(
            hass,
            conn,
            {
                "id": 42,
                "type": "domolink_shield/update_settings",
                "settings": {
                    "external_url": "https://new.example",
                    "crowdsec_bouncer_key": "",
                    "probe_interval": 120,
                    "show_sidebar_panel": False,
                },
            },
        )
    )
    hass.config_entries.async_update_entry.assert_called_once()
    updated_opts = hass.config_entries.async_update_entry.call_args.kwargs["options"]
    assert updated_opts["external_url"] == "https://new.example"
    assert updated_opts["probe_interval"] == 120
    assert updated_opts["show_sidebar_panel"] is False
    assert "crowdsec_bouncer_key" not in updated_opts
    conn.send_result.assert_called_once()
    snap = conn.send_result.call_args.args[1]
    assert snap["settings"]["crowdsec_bouncer_key_set"] is True
    assert "keep-me" not in json.dumps(snap)


def test_audit_ha_2026_ui_http_and_tls_ports() -> None:
    hass = MagicMock()
    hass.http = types.SimpleNamespace(ip_ban_enabled=None, login_attempts_threshold=None)
    hass.config = types.SimpleNamespace(external_url="https://example.duckdns.org:6969")
    hass.config_entries.async_entries = lambda dom: (
        [types.SimpleNamespace(data={}, options={"ip_ban_enabled": True, "login_attempts_threshold": 5})]
        if dom == "http"
        else []
    )
    hass.auth.async_get_users = AsyncMock(return_value=[])
    findings = asyncio.run(
        async_run_ha_audit(
            hass,
            external_url="https://example.duckdns.org:6969",
            has_crowdsec=True,
            has_vpn_fallback=True,
            box_context={"exposed_ports": [22, 443], "remote_access_enabled": False},
            cert_days_left=10,
        )
    )
    keys = {f.key for f in findings}
    assert "ip_ban_disabled" not in keys
    assert "tls_cert_expiring_soon" in keys
    assert "unexpected_exposed_ports" in keys

    ro = CrowdSecClient(MagicMock(), "http://192.168.1.202:8080", bouncer_key="bk")
    with pytest.raises(CrowdSecError):
        asyncio.run(ro.async_unban_ip("203.0.113.1"))


def test_adguard_client_unconfigured_and_mocked() -> None:
    from custom_components.domolink_shield.adguard import AdGuardClient

    unconf = AdGuardClient(MagicMock(), "")
    assert unconf.configured is False
    st = asyncio.run(unconf.async_get_status())
    assert st.online is False and st.error == "not_configured"

    class _FakeResp:
        def __init__(self, status: int, data: dict[str, Any]) -> None:
            self.status = status
            self._data = data

        async def json(self) -> dict[str, Any]:
            return self._data

        async def __aenter__(self) -> _FakeResp:
            return self

        async def __aexit__(self, *args: Any) -> None:
            return None

    session = MagicMock()
    session.get = lambda url, **kw: (
        _FakeResp(200, {"protection_enabled": True})
        if url.endswith("/control/status")
        else _FakeResp(200, {"num_dns_queries": 1000, "num_blocked_filtering": 250})
    )
    client = AdGuardClient(session, "http://192.168.1.107", "admin", "secret")
    assert client.configured is True
    res = asyncio.run(client.async_get_status())
    assert res.online is True
    assert res.protection_enabled is True
    assert res.blocked_pct == 25.0
