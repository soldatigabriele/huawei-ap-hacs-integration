"""Time entities for Huawei AP."""
from __future__ import annotations

from datetime import time as dt_time

from homeassistant.components.time import TimeEntity, TimeEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import HuaweiAPCoordinator


TIME_DESCRIPTIONS = [
    TimeEntityDescription(
        key="night_start",
        name="Night Mode Start",
        icon="mdi:weather-night",
    ),
    TimeEntityDescription(
        key="night_end",
        name="Night Mode End",
        icon="mdi:weather-sunny",
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Huawei AP time entities."""
    coordinator: HuaweiAPCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []
    for description in TIME_DESCRIPTIONS:
        if description.key == "night_start":
            entities.append(HuaweiAPNightStartTime(coordinator, entry, description))
        elif description.key == "night_end":
            entities.append(HuaweiAPNightEndTime(coordinator, entry, description))

    async_add_entities(entities)


class HuaweiAPTimeBase(CoordinatorEntity[HuaweiAPCoordinator], TimeEntity):
    """Base class for Huawei AP time entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HuaweiAPCoordinator,
        entry: ConfigEntry,
        description: TimeEntityDescription,
    ) -> None:
        """Initialize the time entity."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Huawei AP",
            "manufacturer": "Huawei",
            "model": "AirEngine 5760-51",
        }


class HuaweiAPNightStartTime(HuaweiAPTimeBase):
    """Time entity for night mode start."""

    @property
    def native_value(self) -> dt_time | None:
        """Return the current start time."""
        if self.coordinator.data and self.coordinator.data.night_start:
            return self.coordinator.data.night_start
        return dt_time(0, 30)  # Default 00:30

    async def async_set_value(self, value: dt_time) -> None:
        """Set the night mode start time."""
        # Get current end time
        end = "08:00"
        if self.coordinator.data and self.coordinator.data.night_end:
            end = self.coordinator.data.night_end.strftime("%H:%M")

        await self.coordinator.async_set_night_mode(
            True,
            value.strftime("%H:%M"),
            end,
        )


class HuaweiAPNightEndTime(HuaweiAPTimeBase):
    """Time entity for night mode end."""

    @property
    def native_value(self) -> dt_time | None:
        """Return the current end time."""
        if self.coordinator.data and self.coordinator.data.night_end:
            return self.coordinator.data.night_end
        return dt_time(8, 0)  # Default 08:00

    async def async_set_value(self, value: dt_time) -> None:
        """Set the night mode end time."""
        # Get current start time
        start = "00:30"
        if self.coordinator.data and self.coordinator.data.night_start:
            start = self.coordinator.data.night_start.strftime("%H:%M")

        await self.coordinator.async_set_night_mode(
            True,
            start,
            value.strftime("%H:%M"),
        )
