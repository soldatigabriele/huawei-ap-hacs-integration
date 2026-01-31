"""Binary sensor entities for Huawei AP."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import HuaweiAPCoordinator


BINARY_SENSOR_DESCRIPTIONS = [
    BinarySensorEntityDescription(
        key="online",
        name="Online",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
    ),
    BinarySensorEntityDescription(
        key="power_supply_ok",
        name="Power Supply",
        device_class=BinarySensorDeviceClass.POWER,
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Huawei AP binary sensors."""
    coordinator: HuaweiAPCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []
    for description in BINARY_SENSOR_DESCRIPTIONS:
        if description.key == "online":
            entities.append(HuaweiAPOnlineSensor(coordinator, entry, description))
        elif description.key == "power_supply_ok":
            entities.append(HuaweiAPPowerSupplySensor(coordinator, entry, description))

    async_add_entities(entities)


class HuaweiAPBinarySensorBase(CoordinatorEntity[HuaweiAPCoordinator], BinarySensorEntity):
    """Base binary sensor for Huawei AP."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HuaweiAPCoordinator,
        entry: ConfigEntry,
        description: BinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Huawei AP",
            "manufacturer": "Huawei",
            "model": "AirEngine 5760-51",
        }


class HuaweiAPOnlineSensor(HuaweiAPBinarySensorBase):
    """Binary sensor for AP online status."""

    @property
    def is_on(self) -> bool:
        """Return true if the AP is online."""
        return self.coordinator.data.online if self.coordinator.data else False


class HuaweiAPPowerSupplySensor(HuaweiAPBinarySensorBase):
    """Binary sensor for power supply status."""

    @property
    def is_on(self) -> bool:
        """Return true if power supply is OK (sufficient PoE)."""
        return self.coordinator.data.power_supply_ok if self.coordinator.data else True

    @property
    def icon(self) -> str:
        """Return icon based on power status."""
        if self.coordinator.data and not self.coordinator.data.power_supply_ok:
            return "mdi:flash-alert"
        return "mdi:flash"
