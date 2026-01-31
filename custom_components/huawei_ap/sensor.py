"""Sensor entities for Huawei AP."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import HuaweiAPCoordinator


SENSOR_DESCRIPTIONS = [
    SensorEntityDescription(
        key="temperature",
        name="Temperature",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:thermometer",
    ),
    SensorEntityDescription(
        key="cpu_usage",
        name="CPU Usage",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:cpu-64-bit",
    ),
    SensorEntityDescription(
        key="memory_usage",
        name="Memory Usage",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:memory",
    ),
    SensorEntityDescription(
        key="uptime",
        name="Uptime",
        icon="mdi:clock-outline",
    ),
    SensorEntityDescription(
        key="channel",
        name="Channel",
        icon="mdi:radio-tower",
    ),
    SensorEntityDescription(
        key="bandwidth",
        name="Bandwidth",
        icon="mdi:speedometer",
    ),
    SensorEntityDescription(
        key="power",
        name="Current Power",
        native_unit_of_measurement="dBm",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:signal",
    ),
    SensorEntityDescription(
        key="clients",
        name="Connected Clients",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:devices",
    ),
    SensorEntityDescription(
        key="firmware_version",
        name="Firmware Version",
        icon="mdi:information-outline",
    ),
    SensorEntityDescription(
        key="channel_utilization",
        name="Channel Utilization",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:chart-line",
    ),
    SensorEntityDescription(
        key="max_power",
        name="Max Power",
        native_unit_of_measurement="dBm",
        icon="mdi:signal-variant",
    ),
    SensorEntityDescription(
        key="ssid",
        name="SSID",
        icon="mdi:wifi",
    ),
]


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Huawei AP sensors."""
    coordinator: HuaweiAPCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = [
        HuaweiAPSensor(coordinator, entry, description)
        for description in SENSOR_DESCRIPTIONS
    ]

    async_add_entities(entities)


class HuaweiAPSensor(CoordinatorEntity[HuaweiAPCoordinator], SensorEntity):
    """Sensor for Huawei AP."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HuaweiAPCoordinator,
        entry: ConfigEntry,
        description: SensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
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
    def native_value(self):
        """Return the sensor value."""
        if not self.coordinator.data:
            return None

        key = self.entity_description.key
        data = self.coordinator.data

        if key == "temperature":
            return data.temperature
        elif key == "cpu_usage":
            return data.cpu_usage
        elif key == "memory_usage":
            return data.memory_usage
        elif key == "uptime":
            return data.uptime
        elif key == "channel":
            return data.channel
        elif key == "bandwidth":
            return data.bandwidth
        elif key == "power":
            return data.power
        elif key == "clients":
            return data.clients
        elif key == "firmware_version":
            return data.firmware_version
        elif key == "channel_utilization":
            return data.channel_utilization
        elif key == "max_power":
            return data.max_power
        elif key == "ssid":
            return data.ssid

        return None

    @property
    def extra_state_attributes(self):
        """Return extra state attributes."""
        key = self.entity_description.key
        data = self.coordinator.data
        
        if not data:
            return None
            
        if key == "uptime":
            return {"uptime_seconds": data.uptime_seconds}
        elif key == "clients" and data.client_list:
            # Return detailed client info as attributes
            clients = []
            for client in data.client_list:
                clients.append({
                    "mac": client.mac,
                    "ip": client.ip,
                    "band": client.band,
                    "wifi_type": client.wifi_type,
                    "rssi": client.rssi,
                    "rx_rate_mbps": client.rx_rate,
                    "tx_rate_mbps": client.tx_rate,
                    "ssid": client.ssid,
                })
            return {"client_details": clients}
        return None
