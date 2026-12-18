"""Binary sensor platform for DomoLink Shield."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DomoLinkShieldCoordinator


@dataclass(frozen=True, kw_only=True)
class ShieldBinaryDescription(BinarySensorEntityDescription):
    is_on_fn: Callable[[dict[str, Any]], bool]


BINARY_DESCRIPTIONS: tuple[ShieldBinaryDescription, ...] = (
    ShieldBinaryDescription(
        key="shield_external_ok",
        name="URL externe joignable",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=lambda d: bool((d.get("probe") or {}).get("reachable", False)),
    ),
    ShieldBinaryDescription(
        key="shield_under_attack",
        name="Attaque en cours",
        device_class=BinarySensorDeviceClass.SAFETY,
        is_on_fn=lambda d: bool(d.get("under_attack", False)),
    ),
    ShieldBinaryDescription(
        key="shield_perimeter_online",
        name="Périmètre CrowdSec en ligne",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=lambda d: bool((d.get("perimeter") or {}).get("online", False)),
    ),
    ShieldBinaryDescription(
        key="shield_adguard_online",
        name="AdGuard DNS en ligne",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        is_on_fn=lambda d: bool(
            (d.get("adguard") or {}).get("online", False)
            and (d.get("adguard") or {}).get("protection_enabled", False)
        ),
    ),
)


class DomoLinkShieldBinarySensor(
    CoordinatorEntity[DomoLinkShieldCoordinator], BinarySensorEntity
):
    """Representation of a DomoLink Shield binary sensor."""

    _attr_has_entity_name = True
    entity_description: ShieldBinaryDescription

    def __init__(
        self, coordinator: DomoLinkShieldCoordinator, description: ShieldBinaryDescription
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{description.key}"
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool | None:
        data = self.coordinator.data
        if not isinstance(data, dict):
            return None
        return self.entity_description.is_on_fn(data)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coord: DomoLinkShieldCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(DomoLinkShieldBinarySensor(coord, d) for d in BINARY_DESCRIPTIONS)
