"""Number entities for Huawei AP."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberEntityDescription, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MIN_POWER, MAX_POWER, DEFAULT_POWER
from .coordinator import HuaweiAPCoordinator


NUMBER_DESCRIPTIONS = [
    NumberEntityDescription(
        key="power",
        name="Transmit Power",
        native_min_value=MIN_POWER,
        native_max_value=MAX_POWER,
        native_step=1,
        native_unit_of_measurement="dBm",
        icon="mdi:signal-variant",
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Huawei AP number entities."""
    coordinator: HuaweiAPCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = [
        HuaweiAPPowerNumber(coordinator, entry, description)
        for description in NUMBER_DESCRIPTIONS
    ]

    async_add_entities(entities)


class HuaweiAPPowerNumber(CoordinatorEntity[HuaweiAPCoordinator], NumberEntity):
    """Number entity for transmit power (EIRP)."""

    _attr_has_entity_name = True
    _attr_mode = NumberMode.SLIDER

    def __init__(
        self,
        coordinator: HuaweiAPCoordinator,
        entry: ConfigEntry,
        description: NumberEntityDescription,
    ) -> None:
        """Initialize the number entity."""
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
    def native_value(self) -> float | None:
        """Return the current power value."""
        if self.coordinator.data and self.coordinator.data.power is not None:
            return float(self.coordinator.data.power)
        return float(DEFAULT_POWER)

    async def async_set_native_value(self, value: float) -> None:
        """Set the transmit power."""
        await self.coordinator.async_set_power(int(value))
