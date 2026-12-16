"""External HTTPS & TLS certificate watchdog."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
import socket
import ssl
import time
from urllib.parse import urlparse

import aiohttp


@dataclass(slots=True)
class ProbeResult:
    """Result of probing the external Home Assistant URL."""

    reachable: bool
    status_code: int | None
    latency_ms: float | None
    tls_valid: bool | None
    cert_expires_at: datetime | None
    error: str | None = None

    @property
    def cert_days_left(self) -> int | None:
        if self.cert_expires_at is None:
            return None
        delta = self.cert_expires_at - datetime.now(timezone.utc)
        return max(0, int(delta.total_seconds() // 86400))


def _sync_read_cert_expiry(host: str, port: int) -> datetime | None:
    """Fetch TLS leaf certificate notAfter synchronously (runs in executor)."""
    ctx = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=8.0) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as ssock:
            cert = ssock.getpeercert()
            not_after = cert.get("notAfter") if cert else None
            if not not_after:
                return None
            # Format: 'May 10 12:00:00 2027 GMT'
            dt = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
            return dt.replace(tzinfo=timezone.utc)


async def async_read_cert_expiry(host: str, port: int = 443) -> datetime | None:
    """Fetch TLS certificate expiration asynchronously via executor."""
    loop = asyncio.get_running_loop()
    try:
        return await loop.run_in_executor(None, _sync_read_cert_expiry, host, port)
    except Exception:
        return None


async def async_probe_external(
    session: aiohttp.ClientSession,
    url: str,
    timeout: float = 10.0,
    box_context: dict[str, object] | None = None,
) -> ProbeResult:
    """Probe {external_url}/manifest.json without triggering auth failures."""
    clean = (url or "").strip().rstrip("/")
    if not clean:
        return ProbeResult(False, None, None, None, None, error="not_configured")

    parsed = urlparse(clean)
    host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    target = f"{clean}/manifest.json"
    t0 = time.monotonic()

    try:
        req_timeout = aiohttp.ClientTimeout(total=timeout)
        async with session.get(target, timeout=req_timeout) as resp:
            latency_ms = round((time.monotonic() - t0) * 1000.0, 1)
            cert_exp: datetime | None = None
            tls_valid: bool | None = None
            if parsed.scheme == "https" and host:
                cert_exp = await async_read_cert_expiry(host, port)
                tls_valid = True
            ok = 200 <= resp.status < 400
            err = None if ok else f"http_{resp.status}"
            return ProbeResult(ok, resp.status, latency_ms, tls_valid, cert_exp, error=err)
    except aiohttp.ClientSSLError:
        return ProbeResult(False, None, None, False, None, error="tls")
    except (TimeoutError, asyncio.TimeoutError):
        return ProbeResult(
            False, None, None, None, None, error=_classify_failure("timeout", box_context)
        )
    except aiohttp.ClientError:
        return ProbeResult(
            False, None, None, None, None, error=_classify_failure("unreachable", box_context)
        )


def _classify_failure(base_err: str, box_context: dict[str, object] | None) -> str:
    """Enrich external probe failure using DomoLink-Box context."""
    if not isinstance(box_context, dict):
        return base_err
    if box_context.get("shield_locked") is True:
        return "nat_locked_by_shield"
    if box_context.get("wan_connected") is False:
        return "wan_down"
    return base_err
