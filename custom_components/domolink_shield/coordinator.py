"""Coordinator for DomoLink Shield."""
from __future__ import annotations

from collections import deque
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
import logging
import os
import time
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .adguard import AdGuardClient, AdGuardStatus
from .audit import AuditFinding, async_run_ha_audit, compute_score
from .box_bridge import BoxBridge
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
    DEFAULT_DISTINCT_IP_THRESHOLD,
    DEFAULT_LOCKDOWN_DURATION_MIN,
    DEFAULT_PER_IP_THRESHOLD,
    DEFAULT_PROBE_INTERVAL,
    DEFAULT_SHOW_SIDEBAR_PANEL,
    DEFAULT_WINDOW_SECONDS,
    DOMAIN,
    NAME,
    VERSION,
)
from .crowdsec import CrowdSecClient, CrowdSecDecision
from .detector import LoginFailureDetector
from .policy import ShieldContext, ShieldPolicy, decide
from .repairs import async_sync_repairs
from .watchdog import ProbeResult, async_probe_external

_LOGGER = logging.getLogger(__name__)


class DomoLinkShieldCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate audit, external watchdog, attack detection, and perimeter actions."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.entry = entry
        merged = {**(entry.data or {}), **(entry.options or {})}
        interval = max(60, int(merged.get(CONF_PROBE_INTERVAL, DEFAULT_PROBE_INTERVAL)))
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{entry.entry_id}",
            update_interval=timedelta(seconds=interval),
        )
        session = async_get_clientsession(hass)
        self.crowdsec = CrowdSecClient(
            session,
            base_url=str(merged.get(CONF_CROWDSEC_URL) or ""),
            bouncer_key=merged.get(CONF_CROWDSEC_BOUNCER_KEY),
            machine_id=merged.get(CONF_CROWDSEC_MACHINE_ID),
            machine_password=merged.get(CONF_CROWDSEC_MACHINE_PASSWORD),
        )
        self.box_bridge = BoxBridge(hass, merged.get(CONF_BOX_ENTRY_ID))
        self.adguard = AdGuardClient(
            session,
            base_url=str(merged.get(CONF_ADGUARD_URL) or ""),
            username=merged.get(CONF_ADGUARD_USERNAME),
            password=merged.get(CONF_ADGUARD_PASSWORD),
        )
        trusted_raw = str(merged.get(CONF_TRUSTED_PROXY_IPS) or "")
        trusted_set = {x.strip() for x in trusted_raw.split(",") if x.strip()}
        self.detector = LoginFailureDetector(
            window_s=int(merged.get(CONF_WINDOW_SECONDS, DEFAULT_WINDOW_SECONDS)),
            per_ip_threshold=int(merged.get(CONF_PER_IP_THRESHOLD, DEFAULT_PER_IP_THRESHOLD)),
            distinct_ip_threshold=int(
                merged.get(CONF_DISTINCT_IP_THRESHOLD, DEFAULT_DISTINCT_IP_THRESHOLD)
            ),
            trusted_proxies=trusted_set,
        )
        self.findings: list[AuditFinding] = []
        self.score: int = 100
        self.probe: ProbeResult = ProbeResult(False, None, None, None, None, error="pending")
        self.perimeter_online: bool = False
        self.crowdsec_decisions: list[CrowdSecDecision] = []
        self.ha_banned_ips: list[str] = []
        self.under_attack: bool = False
        self.fortress_mode: bool = False
        self.last_lockdown_at: float | None = None
        self.last_attack_reason: str = ""
        self.attack_history: deque[dict[str, Any]] = deque(maxlen=30)
        self.adguard_status: AdGuardStatus = AdGuardStatus(False, False, 0, 0, 0.0, error="pending")
        self._last_tls_alert_day: str | None = None
        self._session = session

    @property
    def show_sidebar_panel(self) -> bool:
        return bool(
            (self.entry.options or {}).get(
                CONF_SHOW_SIDEBAR_PANEL, DEFAULT_SHOW_SIDEBAR_PANEL
            )
        )

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.entry.entry_id)},
            name=NAME,
            manufacturer="DomoLink",
            model="Security Shield",
            sw_version=VERSION,
        )

    def _get_policy(self) -> ShieldPolicy:
        merged = {**(self.entry.data or {}), **(self.entry.options or {})}
        has_vpn = bool(merged.get(CONF_HAS_VPN_FALLBACK, False))
        allow_risk = bool(merged.get(CONF_ALLOW_LOCKOUT_RISK, False))
        box_ctx = self.box_bridge.get_box_context()
        if box_ctx and box_ctx.get("vpn_wireguard_enabled"):
            has_vpn = True
        return ShieldPolicy(
            auto_response=bool(merged.get(CONF_AUTO_RESPONSE, True)),
            ban_on_perimeter=bool(merged.get(CONF_BAN_ON_PERIMETER, True)),
            lockdown_on_distributed_attack=bool(
                merged.get(CONF_LOCKDOWN_ON_DISTRIBUTED, True)
            ),
            lockdown_duration_min=int(
                merged.get(CONF_LOCKDOWN_DURATION_MIN, DEFAULT_LOCKDOWN_DURATION_MIN)
            ),
            fail_closed_if_perimeter_down=bool(
                merged.get(CONF_FAIL_CLOSED_PERIMETER_DOWN, False)
            ),
            has_lockout_escape=has_vpn or allow_risk,
        )

    def _read_ip_bans_yaml(self) -> list[str]:
        """Read banned IPs from HA ip_bans.yaml synchronously (called in executor)."""
        cfg_dir = getattr(getattr(self.hass, "config", None), "config_dir", None)
        if not cfg_dir:
            return []
        path = os.path.join(cfg_dir, "ip_bans.yaml")
        if not os.path.isfile(path):
            return []
        ips: list[str] = []
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#") and line[0] not in (" ", "\t"):
                        ips.append(stripped.rstrip(":"))
        except OSError:
            return []
        return ips

    async def _async_update_data(self) -> dict[str, Any]:
        merged = {**(self.entry.data or {}), **(self.entry.options or {})}
        ext_url = str(merged.get(CONF_EXTERNAL_URL) or "").strip()
        box_ctx = self.box_bridge.get_box_context()
        if box_ctx is not None:
            self.fortress_mode = bool(box_ctx.get("shield_locked", False))

        self.probe = await async_probe_external(
            self._session, ext_url, timeout=10.0, box_context=box_ctx
        )

        self.findings = await async_run_ha_audit(
            self.hass,
            external_url=ext_url,
            has_crowdsec=self.crowdsec.configured,
            has_vpn_fallback=bool(merged.get(CONF_HAS_VPN_FALLBACK, False))
            or bool(box_ctx and box_ctx.get("vpn_wireguard_enabled")),
            box_context=box_ctx,
            cert_days_left=self.probe.cert_days_left,
        )
        self.score = compute_score(self.findings)
        async_sync_repairs(self.hass, self.findings)

        if self.probe.cert_days_left is not None and self.probe.cert_days_left <= 14:
            today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            if self._last_tls_alert_day != today_str:
                self._last_tls_alert_day = today_str
                await self._async_send_push(
                    "DomoLink Shield : Certificat TLS bientôt expiré",
                    f"Votre certificat TLS expire dans {self.probe.cert_days_left} jour(s).",
                )

        if self.crowdsec.configured:
            self.perimeter_online = await self.crowdsec.async_health()
            if self.perimeter_online:
                try:
                    self.crowdsec_decisions = await self.crowdsec.async_get_decisions()
                except Exception as err:
                    _LOGGER.debug("CrowdSec decisions fetch failed: %s", err)
        else:
            self.perimeter_online = False
            self.crowdsec_decisions = []

        self.ha_banned_ips = await self.hass.async_add_executor_job(self._read_ip_bans_yaml)
        if self.adguard.configured:
            self.adguard_status = await self.adguard.async_get_status()
        else:
            self.adguard_status = AdGuardStatus(False, False, 0, 0, 0.0, error="not_configured")
        return self.get_admin_snapshot()

    async def async_handle_login_failure_ip(self, ip: str) -> None:
        """Process a detected failed login IP through detector and policy engine."""
        now = time.monotonic()
        verdict = self.detector.record_failure(ip, now)
        if verdict.level == "none":
            return

        self.under_attack = True
        self.last_attack_reason = f"{verdict.level} ({verdict.ip})"
        actions_taken: list[str] = []
        policy = self._get_policy()
        box_ctx = self.box_bridge.get_box_context()
        ctx = ShieldContext(
            now=now,
            already_locked=bool(box_ctx and box_ctx.get("shield_locked")) or self.fortress_mode,
            last_lockdown_at=self.last_lockdown_at,
            crowdsec_available=self.crowdsec.can_write_bans and self.perimeter_online,
            box_bridge_available=self.box_bridge.available,
        )
        for action in decide(verdict, ctx, policy):
            actions_taken.append(action.kind)
            if action.kind == "notify":
                await self._async_notify_attack(action.ip or ip, action.reason)
            elif action.kind == "ban_ip" and action.ip:
                try:
                    await self.crowdsec.async_ban_ip(action.ip, reason=action.reason)
                except Exception as err:
                    _LOGGER.warning("CrowdSec ban failed for %s: %s", action.ip, err)
            elif action.kind == "lockdown":
                self.last_lockdown_at = now
                await self.async_lockdown(
                    reason=action.reason, duration_min=action.duration_min
                )
        self.attack_history.appendleft(
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "epoch": time.time(),
                "ip": verdict.ip,
                "level": verdict.level,
                "actions": actions_taken,
            }
        )
        self.async_set_updated_data(self.get_admin_snapshot())

    async def _async_send_push(
        self, title: str, message: str, actions: list[dict[str, str]] | None = None
    ) -> None:
        merged = {**(self.entry.data or {}), **(self.entry.options or {})}
        srv = str(merged.get(CONF_NOTIFY_SERVICE) or "").strip()
        if not srv or "." not in srv:
            return
        domain, service = srv.split(".", 1)
        data: dict[str, Any] = {"title": title, "message": message}
        if actions:
            data["data"] = {"actions": actions}
        try:
            await self.hass.services.async_call(domain, service, data)
        except Exception as err:
            _LOGGER.debug("Mobile notify call failed (%s): %s", srv, err)

    async def _async_notify_attack(self, ip: str, reason: str) -> None:
        try:
            await self.hass.services.async_call(
                "persistent_notification",
                "create",
                {
                    "title": "🛡️ DomoLink Shield : Alerte intrusion",
                    "message": f"Activité suspecte détectée depuis `{ip}` ({reason}).",
                    "notification_id": f"{DOMAIN}_alert_{ip}",
                },
            )
        except Exception:
            pass
        await self._async_send_push(
            "DomoLink Shield : Alerte intrusion",
            f"Activité suspecte depuis {ip} ({reason}).",
            actions=[
                {"action": "SHIELD_LOCKDOWN", "title": "Mode Forteresse"},
                {"action": f"SHIELD_BAN_{ip}", "title": f"Bannir {ip}"},
            ],
        )

    async def async_lockdown(
        self, reason: str = "shield", duration_min: int | None = None
    ) -> None:
        """Activate Fortress mode (lock tagged NAT rules on DomoLink-Box)."""
        if self.box_bridge.available:
            await self.box_bridge.async_lockdown(reason=reason, duration_min=duration_min)
        self.fortress_mode = True
        self.async_set_updated_data(self.get_admin_snapshot())

    async def async_release(self, reason: str = "shield") -> None:
        """Release Fortress mode (re-enable shield-locked NAT rules)."""
        if self.box_bridge.available:
            await self.box_bridge.async_release(reason=reason)
        self.fortress_mode = False
        self.under_attack = False
        self.async_set_updated_data(self.get_admin_snapshot())

    def get_settings_snapshot(self) -> dict[str, Any]:
        """Return merged settings with secrets redacted as boolean flags."""
        merged = {**(self.entry.data or {}), **(self.entry.options or {})}
        return {
            CONF_EXTERNAL_URL: str(merged.get(CONF_EXTERNAL_URL) or ""),
            CONF_PROBE_INTERVAL: int(merged.get(CONF_PROBE_INTERVAL, DEFAULT_PROBE_INTERVAL)),
            CONF_TRUSTED_PROXY_IPS: str(merged.get(CONF_TRUSTED_PROXY_IPS) or ""),
            CONF_CROWDSEC_URL: str(merged.get(CONF_CROWDSEC_URL) or ""),
            "crowdsec_bouncer_key_set": bool(merged.get(CONF_CROWDSEC_BOUNCER_KEY)),
            CONF_CROWDSEC_MACHINE_ID: str(merged.get(CONF_CROWDSEC_MACHINE_ID) or ""),
            "crowdsec_machine_password_set": bool(merged.get(CONF_CROWDSEC_MACHINE_PASSWORD)),
            CONF_BOX_ENTRY_ID: str(merged.get(CONF_BOX_ENTRY_ID) or ""),
            CONF_HAS_VPN_FALLBACK: bool(merged.get(CONF_HAS_VPN_FALLBACK, True)),
            CONF_ALLOW_LOCKOUT_RISK: bool(merged.get(CONF_ALLOW_LOCKOUT_RISK, False)),
            CONF_AUTO_RESPONSE: bool(merged.get(CONF_AUTO_RESPONSE, True)),
            CONF_BAN_ON_PERIMETER: bool(merged.get(CONF_BAN_ON_PERIMETER, True)),
            CONF_LOCKDOWN_ON_DISTRIBUTED: bool(merged.get(CONF_LOCKDOWN_ON_DISTRIBUTED, True)),
            CONF_FAIL_CLOSED_PERIMETER_DOWN: bool(
                merged.get(CONF_FAIL_CLOSED_PERIMETER_DOWN, False)
            ),
            CONF_LOCKDOWN_DURATION_MIN: int(
                merged.get(CONF_LOCKDOWN_DURATION_MIN, DEFAULT_LOCKDOWN_DURATION_MIN)
            ),
            CONF_PER_IP_THRESHOLD: int(merged.get(CONF_PER_IP_THRESHOLD, DEFAULT_PER_IP_THRESHOLD)),
            CONF_DISTINCT_IP_THRESHOLD: int(
                merged.get(CONF_DISTINCT_IP_THRESHOLD, DEFAULT_DISTINCT_IP_THRESHOLD)
            ),
            CONF_WINDOW_SECONDS: int(merged.get(CONF_WINDOW_SECONDS, DEFAULT_WINDOW_SECONDS)),
            CONF_SHOW_SIDEBAR_PANEL: bool(
                merged.get(CONF_SHOW_SIDEBAR_PANEL, DEFAULT_SHOW_SIDEBAR_PANEL)
            ),
            CONF_NOTIFY_SERVICE: str(merged.get(CONF_NOTIFY_SERVICE) or ""),
            CONF_ADGUARD_URL: str(merged.get(CONF_ADGUARD_URL) or ""),
            CONF_ADGUARD_USERNAME: str(merged.get(CONF_ADGUARD_USERNAME) or ""),
            "adguard_password_set": bool(merged.get(CONF_ADGUARD_PASSWORD)),
        }

    def get_admin_snapshot(self) -> dict[str, Any]:
        """Build full admin-only snapshot for the Shield panel."""
        box_ctx = self.box_bridge.get_box_context()
        finding_keys = {f.key for f in self.findings}
        merged = {**(self.entry.data or {}), **(self.entry.options or {})}
        cutoff_24h = time.time() - 86400
        attack_count_24h = sum(
            1 for item in self.attack_history if float(item.get("epoch") or 0) >= cutoff_24h
        )
        return {
            "version": VERSION,
            "score": self.score,
            "findings": [asdict(f) for f in self.findings],
            "probe": {
                "reachable": self.probe.reachable,
                "status_code": self.probe.status_code,
                "latency_ms": self.probe.latency_ms,
                "tls_valid": self.probe.tls_valid,
                "cert_days_left": self.probe.cert_days_left,
                "error": self.probe.error,
            },
            "perimeter": {
                "configured": self.crowdsec.configured,
                "can_write_bans": self.crowdsec.can_write_bans,
                "online": self.perimeter_online,
                "decisions_count": len(self.crowdsec_decisions),
                "decisions": [asdict(d) for d in self.crowdsec_decisions[:50]],
            },
            "ha_banned_ips": list(self.ha_banned_ips[:50]),
            "ha_ip_ban_enabled": "ip_ban_disabled" not in finding_keys,
            "tls_expiring_soon": bool(
                self.probe.cert_days_left is not None and self.probe.cert_days_left <= 14
            ),
            "exposed_ports": list((box_ctx or {}).get("exposed_ports") or []),
            "unexpected_ports": "unexpected_exposed_ports" in finding_keys,
            "notify_configured": bool(str(merged.get(CONF_NOTIFY_SERVICE) or "").strip()),
            "attack_count_24h": attack_count_24h,
            "attack_history": list(self.attack_history),
            "under_attack": self.under_attack,
            "last_attack_reason": self.last_attack_reason,
            "fortress_mode": self.fortress_mode,
            "box_bridge_available": self.box_bridge.available,
            "box_context": box_ctx,
            "adguard": {
                "configured": self.adguard.configured,
                "online": self.adguard_status.online,
                "protection_enabled": self.adguard_status.protection_enabled,
                "dns_queries": self.adguard_status.dns_queries,
                "blocked_filtering": self.adguard_status.blocked_filtering,
                "blocked_pct": self.adguard_status.blocked_pct,
                "error": self.adguard_status.error,
            },
            "settings": self.get_settings_snapshot(),
        }
