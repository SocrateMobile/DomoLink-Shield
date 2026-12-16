"""Pure decision engine for DomoLink Shield."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .detector import DetectorVerdict


@dataclass(slots=True, frozen=True)
class ShieldPolicy:
    """Configured automated response policy."""

    auto_response: bool
    ban_on_perimeter: bool
    lockdown_on_distributed_attack: bool
    lockdown_duration_min: int
    fail_closed_if_perimeter_down: bool
    has_lockout_escape: bool  # True if WireGuard VPN or explicit user confirmation


@dataclass(slots=True, frozen=True)
class ShieldContext:
    """Current runtime context evaluated by the decision engine."""

    now: float
    already_locked: bool
    last_lockdown_at: float | None
    crowdsec_available: bool
    box_bridge_available: bool
    cooldown_s: float = 600.0


@dataclass(slots=True, frozen=True)
class ShieldAction:
    """Declarative action produced by decide()."""

    kind: Literal["notify", "ban_ip", "lockdown", "release"]
    ip: str | None = None
    reason: str = ""
    duration_min: int | None = None


def decide(
    verdict: DetectorVerdict,
    context: ShieldContext,
    policy: ShieldPolicy,
) -> list[ShieldAction]:
    """Decide which defensive actions to execute given a detector verdict."""
    if verdict.level == "none":
        return []

    actions: list[ShieldAction] = [
        ShieldAction(
            kind="notify",
            ip=verdict.ip,
            reason=f"{verdict.level}:{verdict.ip_failures}_failures",
        )
    ]

    if not policy.auto_response:
        return actions

    if (
        verdict.level in ("ip_abuse", "distributed_attack")
        and policy.ban_on_perimeter
        and context.crowdsec_available
    ):
        actions.append(
            ShieldAction(
                kind="ban_ip",
                ip=verdict.ip,
                reason=f"domolink_shield:{verdict.level}",
            )
        )

    if (
        verdict.level == "distributed_attack"
        and policy.lockdown_on_distributed_attack
        and context.box_bridge_available
        and policy.has_lockout_escape
        and not context.already_locked
    ):
        in_cooldown = (
            context.last_lockdown_at is not None
            and (context.now - context.last_lockdown_at) < context.cooldown_s
        )
        if not in_cooldown:
            dur = policy.lockdown_duration_min if policy.lockdown_duration_min > 0 else None
            actions.append(
                ShieldAction(
                    kind="lockdown",
                    reason="distributed_attack",
                    duration_min=dur,
                )
            )

    return actions
