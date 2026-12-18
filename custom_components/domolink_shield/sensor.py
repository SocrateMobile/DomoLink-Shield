"""Sensor platform for DomoLink Shield."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, PERCENTAGE, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DomoLinkShieldCoordinator


@dataclass(frozen=True, kw_only=True)
class ShieldSensorDescription(SensorEntityDescription):
    value_fn: Callable[[dict[str, Any]], Any]


SENSOR_DESCRIPTIONS: tuple[ShieldSensorDescription, ...] = (
    ShieldSensorDescription(
        key="shield_score",
        name="Score Sécurité",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:shield-check",
        value_fn=lambda d: d.get("score"),
    ),
    ShieldSensorDescription(
        key="shield_banned_ips",
        name="IPs bannies",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:ip-network-outline",
        value_fn=lambda d: (
            len(d.get("ha_banned_ips") or [])
            + int((d.get("perimeter") or {}).get("decisions_count") or 0)
        ),
    ),
    ShieldSensorDescription(
        key="shield_cert_days_left",
        name="Validité certificat TLS",
        native_unit_of_measurement=UnitOfTime.DAYS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:certificate",
        value_fn=lambda d: (d.get("probe") or {}).get("cert_days_left"),
    ),
    ShieldSensorDescription(
        key="shield_external_latency",
        name="Latence externe",
        native_unit_of_measurement=UnitOfTime.MILLISECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:timer-outline",
        value_fn=lambda d: (d.get("probe") or {}).get("latency_ms"),
    ),
    ShieldSensorDescription(
        key="shield_attacks_24h",
        name="Attaques (24h)",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:shield-alert-outline",
        value_fn=lambda d: int(d.get("attack_count_24h") or 0),
    ),
    ShieldSensorDescription(
        key="shield_adguard_blocked_pct",
        name="AdGuard DNS bloqués",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:dns",
        value_fn=lambda d: (d.get("adguard") or {}).get("blocked_pct"),
    ),
)


class DomoLinkShieldSensor(CoordinatorEntity[DomoLinkShieldCoordinator], SensorEntity):
    """Representation of a DomoLink Shield sensor (no sensitive IPs in attributes)."""

    _attr_has_entity_name = True
    entity_description: ShieldSensorDescription

    def __init__(
        self, coordinator: DomoLinkShieldCoordinator, description: ShieldSensorDescription
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{description.key}"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> Any:
        data = self.coordinator.data
        if not isinstance(data, dict):
            return None
        return self.entity_description.value_fn(data)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coord: DomoLinkShieldCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(DomoLinkShieldSensor(coord, d) for d in SENSOR_DESCRIPTIONS)
