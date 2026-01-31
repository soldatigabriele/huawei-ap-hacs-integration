"""Switch entities for Huawei AP."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import HuaweiAPCoordinator


SWITCH_DESCRIPTIONS = [
    SwitchEntityDescription(
        key="wifi_5g",
        name="5GHz WiFi",
        icon="mdi:wifi",
    ),
    SwitchEntityDescription(
        key="wifi_2g",
        name="2.4GHz WiFi",
        icon="mdi:wifi",
    ),
    SwitchEntityDescription(
        key="night_mode",
        name="Night Mode",
        icon="mdi:weather-night",
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Huawei AP switches."""
    coordinator: HuaweiAPCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []
    for description in SWITCH_DESCRIPTIONS:
        if description.key == "wifi_5g":
            entities.append(HuaweiAP5GSwitch(coordinator, entry, description))
        elif description.key == "wifi_2g":
            entities.append(HuaweiAP2GSwitch(coordinator, entry, description))
        elif description.key == "night_mode":
            entities.append(HuaweiAPNightModeSwitch(coordinator, entry, description))

    async_add_entities(entities)


class HuaweiAPSwitchBase(CoordinatorEntity[HuaweiAPCoordinator], SwitchEntity):
    """Base class for Huawei AP switches."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HuaweiAPCoordinator,
        entry: ConfigEntry,
        description: SwitchEntityDescription,
    ) -> None:
        """Initialize the switch."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Huawei AP",
            "manufacturer": "Huawei",
            "model": "AirEngine 5760-51",
        }


class HuaweiAP5GSwitch(HuaweiAPSwitchBase):
    """Switch for 5GHz WiFi."""

    @property
    def is_on(self) -> bool:
        """Return true if 5GHz is on."""
        return self.coordinator.data.wifi_5g_on if self.coordinator.data else False

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on 5GHz WiFi."""
        await self.coordinator.async_set_wifi_5g(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off 5GHz WiFi."""
        await self.coordinator.async_set_wifi_5g(False)


class HuaweiAP2GSwitch(HuaweiAPSwitchBase):
    """Switch for 2.4GHz WiFi."""

    @property
    def is_on(self) -> bool:
        """Return true if 2.4GHz is on."""
        return self.coordinator.data.wifi_2g_on if self.coordinator.data else False

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on 2.4GHz WiFi."""
        await self.coordinator.async_set_wifi_2g(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off 2.4GHz WiFi."""
        await self.coordinator.async_set_wifi_2g(False)


class HuaweiAPNightModeSwitch(HuaweiAPSwitchBase):
    """Switch for night mode."""

    @property
    def is_on(self) -> bool:
        """Return true if night mode is enabled."""
        return self.coordinator.data.night_mode_enabled if self.coordinator.data else False

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes."""
        if not self.coordinator.data:
            return {}
        return {
            "start_time": (
                self.coordinator.data.night_start.strftime("%H:%M")
                if self.coordinator.data.night_start
                else None
            ),
            "end_time": (
                self.coordinator.data.night_end.strftime("%H:%M")
                if self.coordinator.data.night_end
                else None
            ),
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on night mode with default times."""
        # Use existing times or defaults
        start = "00:30"
        end = "08:00"
        if self.coordinator.data and self.coordinator.data.night_start:
            start = self.coordinator.data.night_start.strftime("%H:%M")
        if self.coordinator.data and self.coordinator.data.night_end:
            end = self.coordinator.data.night_end.strftime("%H:%M")
        await self.coordinator.async_set_night_mode(True, start, end)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off night mode."""
        await self.coordinator.async_set_night_mode(False)
