"""Data update coordinator for Huawei AP."""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import TYPE_CHECKING

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, DEFAULT_SCAN_INTERVAL
from .ssh_client import APStatus, HuaweiAPClient

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)


class HuaweiAPCoordinator(DataUpdateCoordinator[APStatus]):
    """Coordinator to manage data updates from the Huawei AP."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        client: HuaweiAPClient,
        scan_interval: int = DEFAULT_SCAN_INTERVAL,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.client = client

    async def _async_update_data(self) -> APStatus:
        """Fetch data from the AP."""
        try:
            status = await self.client.get_status()
            if not status.online:
                raise UpdateFailed("AP is not responding")
            return status
        except Exception as err:
            raise UpdateFailed(f"Error communicating with AP: {err}") from err

    async def async_set_wifi_5g(self, enabled: bool) -> bool:
        """Set 5GHz WiFi state."""
        result = await self.client.set_wifi_5g(enabled)
        if result:
            await self.async_request_refresh()
        return result

    async def async_set_wifi_2g(self, enabled: bool) -> bool:
        """Set 2.4GHz WiFi state."""
        result = await self.client.set_wifi_2g(enabled)
        if result:
            await self.async_request_refresh()
        return result

    async def async_set_power(self, eirp: int) -> bool:
        """Set transmit power."""
        result = await self.client.set_power(eirp)
        if result:
            await self.async_request_refresh()
        return result

    async def async_set_night_mode(
        self,
        enabled: bool,
        start: str | None = None,
        end: str | None = None,
    ) -> bool:
        """Set night mode schedule."""
        from datetime import time as dt_time

        start_time = None
        end_time = None

        if start:
            parts = start.split(":")
            start_time = dt_time(int(parts[0]), int(parts[1]))
        if end:
            parts = end.split(":")
            end_time = dt_time(int(parts[0]), int(parts[1]))

        result = await self.client.set_night_mode(enabled, start_time, end_time)
        if result:
            await self.async_request_refresh()
        return result

    async def async_set_ap_mode(self, mode: str) -> bool:
        """Set AP mode (fat/fit)."""
        result = await self.client.set_ap_mode(mode)
        if result:
            await self.async_request_refresh()
        return result

    async def async_save_config(self) -> bool:
        """Save configuration to flash."""
        return await self.client.save_config()

    async def async_reboot(self) -> bool:
        """Reboot the AP."""
        return await self.client.reboot()
