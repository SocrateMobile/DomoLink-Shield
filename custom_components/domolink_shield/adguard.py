"""AdGuard Home REST API client for DomoLink Shield."""
from __future__ import annotations

from dataclasses import dataclass

import aiohttp


@dataclass(slots=True)
class AdGuardStatus:
    """Normalized AdGuard Home DNS protection status."""

    online: bool
    protection_enabled: bool
    dns_queries: int
    blocked_filtering: int
    blocked_pct: float
    error: str | None = None


class AdGuardClient:
    """Async client for AdGuard Home (/control/status & /control/stats)."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        base_url: str,
        username: str | None = None,
        password: str | None = None,
    ) -> None:
        self._session = session
        self._base_url = (base_url or "").strip().rstrip("/")
        self._username = (username or "").strip() or None
        self._password = (password or "").strip() or None

    @property
    def configured(self) -> bool:
        return bool(self._base_url)

    def _auth(self) -> aiohttp.BasicAuth | None:
        if self._username or self._password:
            return aiohttp.BasicAuth(self._username or "", self._password or "")
        return None

    async def async_get_status(self) -> AdGuardStatus:
        """Query AdGuard Home status and filtering statistics."""
        if not self.configured:
            return AdGuardStatus(False, False, 0, 0, 0.0, error="not_configured")

        auth = self._auth()
        timeout = aiohttp.ClientTimeout(total=6)
        try:
            async with self._session.get(
                f"{self._base_url}/control/status", auth=auth, timeout=timeout
            ) as resp:
                if resp.status != 200:
                    return AdGuardStatus(False, False, 0, 0, 0.0, error=f"http_{resp.status}")
                status_data = await resp.json()
        except Exception as err:
            return AdGuardStatus(False, False, 0, 0, 0.0, error=type(err).__name__)

        protection = bool(status_data.get("protection_enabled", False)) if isinstance(status_data, dict) else False
        queries = 0
        blocked = 0
        try:
            async with self._session.get(
                f"{self._base_url}/control/stats", auth=auth, timeout=timeout
            ) as sresp:
                if sresp.status == 200:
                    stats = await sresp.json()
                    if isinstance(stats, dict):
                        queries = int(stats.get("num_dns_queries") or 0)
                        blocked = int(stats.get("num_blocked_filtering") or 0)
        except Exception:
            pass

        pct = round((blocked / queries) * 100.0, 1) if queries > 0 else 0.0
        return AdGuardStatus(
            online=True,
            protection_enabled=protection,
            dns_queries=queries,
            blocked_filtering=blocked,
            blocked_pct=pct,
            error=None,
        )
