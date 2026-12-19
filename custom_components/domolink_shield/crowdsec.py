"""CrowdSec Local API (LAPI) client for DomoLink Shield."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import aiohttp


class CrowdSecError(Exception):
    """Generic CrowdSec LAPI communication error."""


@dataclass(slots=True)
class CrowdSecDecision:
    """Normalized active CrowdSec ban decision."""

    id: int
    value: str
    origin: str
    scenario: str
    duration: str


class CrowdSecClient:
    """Async client for CrowdSec LAPI (bouncer read + optional machine ban write)."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        base_url: str,
        bouncer_key: str | None = None,
        machine_id: str | None = None,
        machine_password: str | None = None,
    ) -> None:
        self._session = session
        self._base_url = (base_url or "").strip().rstrip("/")
        self._bouncer_key = (bouncer_key or "").strip() or None
        self._machine_id = (machine_id or "").strip() or None
        self._machine_password = (machine_password or "").strip() or None
        self._jwt: str | None = None

    @property
    def configured(self) -> bool:
        return bool(self._base_url and self._bouncer_key)

    @property
    def can_write_bans(self) -> bool:
        return bool(self._base_url and self._machine_id and self._machine_password)

    async def async_health(self) -> bool:
        """Check LAPI /health endpoint."""
        if not self._base_url:
            return False
        try:
            async with self._session.get(
                f"{self._base_url}/health",
                timeout=aiohttp.ClientTimeout(total=5),
            ) as resp:
                return resp.status == 200
        except Exception:
            return False

    async def async_get_decisions(self) -> list[CrowdSecDecision]:
        """Fetch active decisions using bouncer API key."""
        if not self.configured:
            return []
        headers = {"X-Api-Key": str(self._bouncer_key)}
        try:
            async with self._session.get(
                f"{self._base_url}/v1/decisions",
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=8),
            ) as resp:
                if resp.status != 200:
                    raise CrowdSecError(f"LAPI decisions returned HTTP {resp.status}")
                raw = await resp.json()
        except CrowdSecError:
            raise
        except Exception as err:
            raise CrowdSecError(f"LAPI decisions failed: {err}") from err

        if not isinstance(raw, list):
            return []
        out: list[CrowdSecDecision] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            out.append(
                CrowdSecDecision(
                    id=int(item.get("id") or 0),
                    value=str(item.get("value") or ""),
                    origin=str(item.get("origin") or ""),
                    scenario=str(item.get("scenario") or ""),
                    duration=str(item.get("duration") or ""),
                )
            )
        return out

    async def _async_login_machine(self) -> str:
        """Authenticate as CrowdSec machine to obtain JWT for /v1/alerts."""
        if not self.can_write_bans:
            raise CrowdSecError("CrowdSec machine credentials not configured for write bans")
        async with self._session.post(
            f"{self._base_url}/v1/watchers/login",
            json={
                "machine_id": self._machine_id,
                "password": self._machine_password,
            },
            timeout=aiohttp.ClientTimeout(total=8),
        ) as resp:
            if resp.status not in (200, 201):
                raise CrowdSecError(f"CrowdSec machine login failed (HTTP {resp.status})")
            payload = await resp.json()
            token = str(payload.get("token") or "")
            if not token:
                raise CrowdSecError("CrowdSec machine login returned empty token")
            self._jwt = token
            return token

    async def async_ban_ip(
        self,
        ip: str,
        duration: str = "4h",
        reason: str = "domolink_shield:brute_force",
    ) -> None:
        """Push a manual ban decision via /v1/alerts."""
        if not self.can_write_bans:
            raise CrowdSecError("CrowdSec machine credentials not configured for write bans")
        token = self._jwt or await self._async_login_machine()
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        body = [
            {
                "capacity": 0,
                "decisions": [
                    {
                        "duration": duration,
                        "origin": "cscli",
                        "scenario": reason,
                        "scope": "Ip",
                        "simulated": False,
                        "type": "ban",
                        "value": ip,
                    }
                ],
                "events": [],
                "events_count": 1,
                "labels": {"service": "homeassistant"},
                "leakspeed": "0",
                "message": reason,
                "scenario": reason,
                "scenario_hash": "",
                "scenario_version": "0.1",
                "simulated": False,
                "source": {"ip": ip, "scope": "Ip", "value": ip},
                "start_at": now_iso,
                "stop_at": now_iso,
            }
        ]
        async with self._session.post(
            f"{self._base_url}/v1/alerts",
            headers={"Authorization": f"Bearer {token}"},
            json=body,
            timeout=aiohttp.ClientTimeout(total=8),
        ) as resp:
            if resp.status == 401:
                token = await self._async_login_machine()
                async with self._session.post(
                    f"{self._base_url}/v1/alerts",
                    headers={"Authorization": f"Bearer {token}"},
                    json=body,
                    timeout=aiohttp.ClientTimeout(total=8),
                ) as retry_resp:
                    if retry_resp.status not in (200, 201):
                        raise CrowdSecError(f"CrowdSec ban failed (HTTP {retry_resp.status})")
            elif resp.status not in (200, 201):
                raise CrowdSecError(f"CrowdSec ban failed (HTTP {resp.status})")

    async def async_unban_ip(self, ip: str) -> None:
        """Delete active CrowdSec decisions for an IP via DELETE /v1/decisions."""
        if not self.can_write_bans:
            raise CrowdSecError("CrowdSec machine credentials not configured for unban")
        token = self._jwt or await self._async_login_machine()
        url = f"{self._base_url}/v1/decisions"
        params = {"ip": ip}
        async with self._session.delete(
            url,
            params=params,
            headers={"Authorization": f"Bearer {token}"},
            timeout=aiohttp.ClientTimeout(total=8),
        ) as resp:
            if resp.status == 401:
                token = await self._async_login_machine()
                async with self._session.delete(
                    url,
                    params=params,
                    headers={"Authorization": f"Bearer {token}"},
                    timeout=aiohttp.ClientTimeout(total=8),
                ) as retry_resp:
                    if retry_resp.status not in (200, 204):
                        raise CrowdSecError(f"CrowdSec unban failed (HTTP {retry_resp.status})")
            elif resp.status not in (200, 204):
                raise CrowdSecError(f"CrowdSec unban failed (HTTP {resp.status})")
