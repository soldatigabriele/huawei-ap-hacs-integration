"""Button entities for Huawei AP."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import HuaweiAPCoordinator


BUTTON_DESCRIPTIONS = [
    ButtonEntityDescription(
        key="save_config",
        name="Save Configuration",
        icon="mdi:content-save",
    ),
    ButtonEntityDescription(
        key="reboot",
        name="Reboot",
        icon="mdi:restart",
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Huawei AP buttons."""
    coordinator: HuaweiAPCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []
    for description in BUTTON_DESCRIPTIONS:
        if description.key == "save_config":
            entities.append(HuaweiAPSaveButton(coordinator, entry, description))
        elif description.key == "reboot":
            entities.append(HuaweiAPRebootButton(coordinator, entry, description))

    async_add_entities(entities)


class HuaweiAPButtonBase(CoordinatorEntity[HuaweiAPCoordinator], ButtonEntity):
    """Base class for Huawei AP buttons."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HuaweiAPCoordinator,
        entry: ConfigEntry,
        description: ButtonEntityDescription,
    ) -> None:
        """Initialize the button."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Huawei AP",
            "manufacturer": "Huawei",
            "model": "AirEngine 5760-51",
        }


class HuaweiAPSaveButton(HuaweiAPButtonBase):
    """Button to save configuration."""

    async def async_press(self) -> None:
        """Handle the button press."""
        await self.coordinator.async_save_config()


class HuaweiAPRebootButton(HuaweiAPButtonBase):
    """Button to reboot the AP."""

    async def async_press(self) -> None:
        """Handle the button press."""
        await self.coordinator.async_reboot()
