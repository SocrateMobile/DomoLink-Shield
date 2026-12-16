"""Sliding-window brute-force and distributed attack detector."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import ipaddress
import re
from typing import Literal

_IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_IPV6_RE = re.compile(r"\b(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}\b")
_MAX_EVENTS = 5000


@dataclass(slots=True)
class DetectorVerdict:
    """Verdict returned after recording a failed login attempt."""

    ip: str
    ip_failures: int
    distinct_ips: int
    level: Literal["none", "ip_abuse", "distributed_attack"]


def extract_ip_from_message(message: str) -> str | None:
    """Extract first valid public/private IP address from a HA notification message."""
    if not message:
        return None
    for candidate in _IPV4_RE.findall(message) + _IPV6_RE.findall(message):
        try:
            ipaddress.ip_address(candidate)
            return candidate
        except ValueError:
            continue
    return None


def is_ignored_ip(ip_str: str, trusted_proxies: set[str] | None = None) -> bool:
    """Return True for loopback, private/LAN IPs, or configured proxy IPs."""
    if trusted_proxies and ip_str in trusted_proxies:
        return True
    try:
        ip_obj = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    return ip_obj.is_loopback or ip_obj.is_private or ip_obj.is_link_local or ip_obj.is_reserved


class LoginFailureDetector:
    """Bounded sliding-window detector for single-IP abuse and distributed attacks."""

    def __init__(
        self,
        window_s: int = 600,
        per_ip_threshold: int = 5,
        distinct_ip_threshold: int = 3,
        trusted_proxies: set[str] | None = None,
    ) -> None:
        self.window_s = max(30, int(window_s))
        self.per_ip_threshold = max(1, int(per_ip_threshold))
        self.distinct_ip_threshold = max(1, int(distinct_ip_threshold))
        self.trusted_proxies = set(trusted_proxies or set())
        self._events: deque[tuple[float, str]] = deque(maxlen=_MAX_EVENTS)

    def prune(self, now: float) -> None:
        """Drop events outside the sliding window."""
        cutoff = now - self.window_s
        while self._events and self._events[0][0] < cutoff:
            self._events.popleft()

    def record_failure(self, ip: str, ts: float) -> DetectorVerdict:
        """Record a login failure for an IP and evaluate threat level."""
        self.prune(ts)
        if is_ignored_ip(ip, self.trusted_proxies):
            return DetectorVerdict(ip=ip, ip_failures=0, distinct_ips=0, level="none")

        self._events.append((ts, ip))
        ip_counts: dict[str, int] = {}
        for _, ev_ip in self._events:
            ip_counts[ev_ip] = ip_counts.get(ev_ip, 0) + 1

        ip_failures = ip_counts.get(ip, 0)
        abusive_ips = sum(1 for cnt in ip_counts.values() if cnt >= self.per_ip_threshold)

        if abusive_ips >= self.distinct_ip_threshold:
            level: Literal["none", "ip_abuse", "distributed_attack"] = "distributed_attack"
        elif ip_failures >= self.per_ip_threshold:
            level = "ip_abuse"
        else:
            level = "none"

        return DetectorVerdict(
            ip=ip,
            ip_failures=ip_failures,
            distinct_ips=len(ip_counts),
            level=level,
        )
