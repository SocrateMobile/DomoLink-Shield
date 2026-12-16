"""Switch platform for DomoLink Shield."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_AUTO_RESPONSE, DOMAIN
from .coordinator import DomoLinkShieldCoordinator


class DomoLinkShieldFortressSwitch(
    CoordinatorEntity[DomoLinkShieldCoordinator], SwitchEntity
):
    """Switch controlling Fortress mode (lock/release NAT rules on DomoLink-Box)."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: DomoLinkShieldCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_fortress_mode"
        self._attr_name = "Mode Forteresse"
        self._attr_icon = "mdi:shield-lock"
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.fortress_mode)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_lockdown(reason="fortress_switch")

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_release(reason="fortress_switch")


class DomoLinkShieldAutoResponseSwitch(
    CoordinatorEntity[DomoLinkShieldCoordinator], SwitchEntity
):
    """Switch enabling or pausing automated defensive responses."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: DomoLinkShieldCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.entry.entry_id}_auto_response"
        self._attr_name = "Réponse automatique"
        self._attr_icon = "mdi:shield-refresh"
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool:
        opts = {**(self.coordinator.entry.data or {}), **(self.coordinator.entry.options or {})}
        return bool(opts.get(CONF_AUTO_RESPONSE, True))

    async def async_turn_on(self, **kwargs: Any) -> None:
        new_opts = dict(self.coordinator.entry.options or {})
        new_opts[CONF_AUTO_RESPONSE] = True
        self.hass.config_entries.async_update_entry(self.coordinator.entry, options=new_opts)
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        new_opts = dict(self.coordinator.entry.options or {})
        new_opts[CONF_AUTO_RESPONSE] = False
        self.hass.config_entries.async_update_entry(self.coordinator.entry, options=new_opts)
        self.async_write_ha_state()


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coord: DomoLinkShieldCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [DomoLinkShieldFortressSwitch(coord), DomoLinkShieldAutoResponseSwitch(coord)]
    )
