"""Select entities for Huawei AP."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, AP_MODE_FAT, AP_MODE_FIT
from .coordinator import HuaweiAPCoordinator


SELECT_DESCRIPTIONS = [
    SelectEntityDescription(
        key="ap_mode",
        name="AP Mode",
        icon="mdi:access-point-network",
    ),
]

AP_MODE_OPTIONS = {
    AP_MODE_FAT: "FAT (Standalone)",
    AP_MODE_FIT: "FIT (Managed)",
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Huawei AP select entities."""
    coordinator: HuaweiAPCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = [
        HuaweiAPModeSelect(coordinator, entry, description)
        for description in SELECT_DESCRIPTIONS
    ]

    async_add_entities(entities)


class HuaweiAPModeSelect(CoordinatorEntity[HuaweiAPCoordinator], SelectEntity):
    """Select entity for AP mode."""

    _attr_has_entity_name = True
    _attr_options = list(AP_MODE_OPTIONS.values())

    def __init__(
        self,
        coordinator: HuaweiAPCoordinator,
        entry: ConfigEntry,
        description: SelectEntityDescription,
    ) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Huawei AP",
            "manufacturer": "Huawei",
            "model": "AirEngine 5760-51",
        }

    @property
    def current_option(self) -> str | None:
        """Return the current AP mode."""
        if self.coordinator.data:
            mode = self.coordinator.data.ap_mode
            return AP_MODE_OPTIONS.get(mode, AP_MODE_OPTIONS[AP_MODE_FAT])
        return AP_MODE_OPTIONS[AP_MODE_FAT]

    async def async_select_option(self, option: str) -> None:
        """Set the AP mode."""
        # Reverse lookup the mode key
        mode_key = None
        for key, value in AP_MODE_OPTIONS.items():
            if value == option:
                mode_key = key
                break

        if mode_key:
            await self.coordinator.async_set_ap_mode(mode_key)
