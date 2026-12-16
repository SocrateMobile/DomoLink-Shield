"""Button platform for DomoLink Shield."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DomoLinkShieldCoordinator


class DomoLinkShieldAuditButton(
    CoordinatorEntity[DomoLinkShieldCoordinator], ButtonEntity
):
    """Button to trigger an immediate security audit and external probe."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: DomoLinkShieldCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_run_audit"
        self._attr_name = "Lancer l'audit sécurité"
        self._attr_icon = "mdi:shield-search"
        self._attr_device_info = coordinator.device_info

    async def async_press(self) -> None:
        await self.coordinator.async_request_refresh()


class DomoLinkShieldLockButton(
    CoordinatorEntity[DomoLinkShieldCoordinator], ButtonEntity
):
    """Button to lock tagged NAT rules immediately."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: DomoLinkShieldCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_lockdown_now"
        self._attr_name = "Verrouiller maintenant"
        self._attr_icon = "mdi:lock-alert"
        self._attr_device_info = coordinator.device_info

    async def async_press(self) -> None:
        await self.coordinator.async_lockdown(reason="button")


class DomoLinkShieldReleaseButton(
    CoordinatorEntity[DomoLinkShieldCoordinator], ButtonEntity
):
    """Button to release Shield NAT lockdown."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: DomoLinkShieldCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_release_now"
        self._attr_name = "Libérer le bouclier"
        self._attr_icon = "mdi:lock-open-check"
        self._attr_device_info = coordinator.device_info

    async def async_press(self) -> None:
        await self.coordinator.async_release(reason="button")


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coord: DomoLinkShieldCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            DomoLinkShieldAuditButton(coord),
            DomoLinkShieldLockButton(coord),
            DomoLinkShieldReleaseButton(coord),
        ]
    )
