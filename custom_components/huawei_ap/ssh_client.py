"""SSH client for Huawei AP communication."""
from __future__ import annotations

import asyncio
import logging
import re
from dataclasses import dataclass
from datetime import time
from typing import Any

import asyncssh

from .const import (
    RADIO_5G_PROFILE,
    VAP_PROFILE_BUSINESS,
    RADIO_2G,
    RADIO_5G,
)

_LOGGER = logging.getLogger(__name__)

# Timeouts
CONNECT_TIMEOUT = 10
COMMAND_TIMEOUT = 30


@dataclass
class ClientInfo:
    """Data class for connected client information."""
    mac: str
    ip: str | None = None
    band: str | None = None
    wifi_type: str | None = None
    rssi: int | None = None
    rx_rate: int | None = None
    tx_rate: int | None = None
    ssid: str | None = None


@dataclass
class APStatus:
    """Data class holding AP status information."""

    online: bool = False
    temperature: float | None = None
    cpu_usage: float | None = None
    memory_usage: float | None = None
    uptime: str | None = None
    uptime_seconds: int = 0
    channel: int | None = None
    bandwidth: str | None = None
    power: int | None = None
    max_power: int | None = None
    clients: int = 0
    wifi_5g_on: bool = False
    wifi_2g_on: bool = False
    night_mode_enabled: bool = False
    night_start: time | None = None
    night_end: time | None = None
    ap_mode: str = "fat"
    # New fields
    power_supply_ok: bool = True
    firmware_version: str | None = None
    channel_utilization: int | None = None
    ssid: str | None = None
    client_list: list[ClientInfo] | None = None


class HuaweiAPClient:
    """SSH client for communicating with Huawei AP."""

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int = 22,
    ) -> None:
        """Initialize the client."""
        self.host = host
        self.username = username
        self.password = password
        self.port = port
        self._lock = asyncio.Lock()

    async def test_connection(self) -> bool:
        """Test if we can connect to the AP."""
        try:
            async with asyncssh.connect(**self._get_ssh_options()) as conn:
                # Huawei requires interactive PTY session
                async with conn.create_process(
                    term_type="vt100",
                    term_size=(200, 50),
                ) as process:
                    # Wait for initial prompt
                    output = ""
                    try:
                        while True:
                            chunk = await asyncio.wait_for(
                                process.stdout.read(4096),
                                timeout=10,
                            )
                            if not chunk:
                                break
                            output += chunk
                            # Check for Huawei prompt
                            if re.search(r"[<\[][\w-]+[>\]]", output):
                                break
                            # Check for password change prompt
                            if "change" in output.lower() and "password" in output.lower():
                                break
                    except asyncio.TimeoutError:
                        pass

                    # Send quit to close cleanly
                    process.stdin.write("quit\n")
                    
                    # Check if we got a valid Huawei prompt
                    return bool(re.search(r"[<\[][\w-]+[>\]]", output))
        except Exception as err:
            _LOGGER.error("Connection test failed: %s", err)
            return False

    def _get_ssh_options(self) -> dict:
        """Get SSH connection options for Huawei compatibility."""
        return {
            "host": self.host,
            "port": self.port,
            "username": self.username,
            "password": self.password,
            "known_hosts": None,
            "connect_timeout": CONNECT_TIMEOUT,
            # Huawei devices may need older algorithms
            "kex_algs": ["diffie-hellman-group14-sha1", "diffie-hellman-group1-sha1",
                        "diffie-hellman-group-exchange-sha256", "diffie-hellman-group-exchange-sha1",
                        "ecdh-sha2-nistp256", "ecdh-sha2-nistp384", "ecdh-sha2-nistp521"],
            "encryption_algs": ["aes128-ctr", "aes192-ctr", "aes256-ctr", "aes128-cbc", "aes256-cbc", "3des-cbc"],
            "server_host_key_algs": ["ssh-rsa", "rsa-sha2-256", "rsa-sha2-512", "ecdsa-sha2-nistp256"],
        }

    async def _run_commands(self, commands: list[str]) -> str:
        """Run multiple commands in a single SSH session."""
        async with self._lock:
            try:
                async with asyncssh.connect(**self._get_ssh_options()) as conn:
                    # Huawei CLI needs interactive session
                    async with conn.create_process(
                        term_type="vt100",
                        term_size=(200, 50),
                    ) as process:
                        output = ""

                        # Wait for prompt
                        await self._wait_for_prompt(process)

                        # Disable pagination
                        process.stdin.write("screen-length 0 temporary\n")
                        await self._wait_for_prompt(process)

                        # Execute each command
                        for cmd in commands:
                            process.stdin.write(f"{cmd}\n")
                            cmd_output = await self._wait_for_prompt(process)
                            output += cmd_output

                        # Exit cleanly
                        process.stdin.write("quit\n")

                        return output

            except asyncio.TimeoutError:
                _LOGGER.error("Command timeout")
                raise
            except Exception as err:
                _LOGGER.error("SSH command failed: %s", err)
                raise

    async def _wait_for_prompt(self, process: Any, timeout: float = COMMAND_TIMEOUT) -> str:
        """Wait for CLI prompt and return output."""
        output = ""
        try:
            while True:
                chunk = await asyncio.wait_for(
                    process.stdout.read(4096),
                    timeout=timeout,
                )
                if not chunk:
                    break
                output += chunk
                # Check for Huawei prompt patterns
                if re.search(r"[<\[][\w-]+[>\]]$", output.strip()):
                    break
                # Check for confirmation prompts
                if output.strip().endswith(("[Y/N]:", "[y/n]:", "Y/N]", "y/n]")):
                    break
        except asyncio.TimeoutError:
            pass
        return output

    async def _run_config_commands(self, commands: list[str], save: bool = False) -> str:
        """Run configuration commands (enters system-view automatically)."""
        full_commands = ["system-view"] + commands
        # Exit config modes
        for _ in range(len(commands) + 1):
            full_commands.append("quit")
        if save:
            full_commands.append("save")
            full_commands.append("y")
        return await self._run_commands(full_commands)

    async def get_status(self) -> APStatus:
        """Get full AP status."""
        status = APStatus()

        try:
            # Run all status commands
            output = await self._run_commands([
                "display temperature all",
                "display cpu-usage",
                "display memory-usage",
                "display version",
                "display vap all",
                "display radio all",
                "display station all",
                "display current-configuration | include auto-off",
            ])

            status.online = True
            _LOGGER.debug("AP output: %s", output[:2000])

            # Parse temperature - format: "AirEngine5760-51-CPU0       NORMAL    110    -15    54"
            # Get the last number on lines containing CPU and NORMAL
            temp_matches = re.findall(
                r"CPU\d?\s+NORMAL\s+\d+\s+-?\d+\s+(\d+)",
                output,
            )
            if temp_matches:
                # Use the first CPU temperature
                status.temperature = float(temp_matches[0])

            # Parse CPU usage - format: "CPU   Usage:  7.1%   Max: 62.3%"
            cpu_match = re.search(r"CPU\s+Usage:\s*(\d+(?:\.\d+)?)\s*%", output)
            if cpu_match:
                status.cpu_usage = float(cpu_match.group(1))

            # Parse memory usage - format: "Memory Using Percentage Is: 50%"
            mem_match = re.search(r"Memory\s+Using\s+Percentage\s+Is:\s*(\d+)\s*%", output)
            if mem_match:
                status.memory_usage = float(mem_match.group(1))

            # Parse uptime - format: "uptime is 0 week, 0 day, 3 hours, 55 minutes"
            uptime_match = re.search(
                r"uptime\s+is\s+(\d+)\s+week[s]?,\s*(\d+)\s+day[s]?,\s*(\d+)\s+hour[s]?,\s*(\d+)\s+minute",
                output,
                re.IGNORECASE,
            )
            if uptime_match:
                weeks = int(uptime_match.group(1))
                days = int(uptime_match.group(2))
                hours = int(uptime_match.group(3))
                minutes = int(uptime_match.group(4))
                total_days = weeks * 7 + days
                if total_days > 0:
                    status.uptime = f"{total_days}d {hours}h {minutes}m"
                else:
                    status.uptime = f"{hours}h {minutes}m"
                status.uptime_seconds = total_days * 86400 + hours * 3600 + minutes * 60

            # Parse radio table - format:
            # AP ID Name            RfID  Band  Type    ST  CH/BW          CE/ME   STA    CU    WM
            # 0     eca1-d153-2250  1     5G    11ax    on  149/80M        15/29   2      0%    normal
            
            # Find 5GHz radio line (RfID 1, Band 5G)
            radio_5g_match = re.search(
                r"^\s*\d+\s+\S+\s+1\s+5G\s+\S+\s+(\w+)\s+(\d+|-)/([\d\w]+|-)\s+(\d+|-)/(\d+|-)\s+(\d+)",
                output,
                re.MULTILINE,
            )
            if radio_5g_match:
                radio_status = radio_5g_match.group(1).lower()
                channel = radio_5g_match.group(2)
                bandwidth = radio_5g_match.group(3)
                eirp = radio_5g_match.group(4)
                sta_count = radio_5g_match.group(6)
                
                # WiFi is on if status is "on" and has a valid channel
                status.wifi_5g_on = radio_status == "on" and channel != "-"
                
                if channel != "-":
                    status.channel = int(channel)
                if bandwidth != "-":
                    status.bandwidth = bandwidth
                if eirp != "-":
                    status.power = int(eirp)
                status.clients = int(sta_count)

            # Find 2.4GHz radio line (RfID 0, Band 2.4G)
            radio_2g_match = re.search(
                r"^\s*\d+\s+\S+\s+0\s+2\.4G\s+\S+\s+(\w+)\s+(\d+|-)/([\d\w]+|-)",
                output,
                re.MULTILINE,
            )
            if radio_2g_match:
                radio_status = radio_2g_match.group(1).lower()
                channel = radio_2g_match.group(2)
                # 2.4GHz is on if status is "on" and has a valid channel
                status.wifi_2g_on = radio_status == "on" and channel != "-"

            # Parse night mode from config
            night_match = re.search(
                r"auto-off\s+service\s+start-time\s+(\d{2}):(\d{2}):\d{2}\s+end-time\s+(\d{2}):(\d{2}):\d{2}",
                output,
            )
            if night_match:
                status.night_mode_enabled = True
                status.night_start = time(int(night_match.group(1)), int(night_match.group(2)))
                status.night_end = time(int(night_match.group(3)), int(night_match.group(4)))
            else:
                status.night_mode_enabled = False

            # Parse AP mode - from login banner "Current mode: Fat"
            if "current mode: fat" in output.lower():
                status.ap_mode = "fat"
            elif "current mode: fit" in output.lower():
                status.ap_mode = "fit"

            # Parse power supply status - "power supply is insufficient (Limited)"
            if "insufficient" in output.lower() or "limited" in output.lower():
                status.power_supply_ok = False
            else:
                status.power_supply_ok = True

            # Parse firmware version - "V200R021C10SPC100"
            firmware_match = re.search(r"V\d{3}R\d{3}C\d{2}(?:SPC\d+)?", output)
            if firmware_match:
                status.firmware_version = firmware_match.group(0)

            # Parse channel utilization from radio table - "CU" column shows "0%"
            cu_match = re.search(
                r"^\s*\d+\s+\S+\s+1\s+5G\s+\S+\s+\w+\s+[\d-]+/[\d\w-]+\s+[\d-]+/[\d-]+\s+\d+\s+(\d+)%",
                output,
                re.MULTILINE,
            )
            if cu_match:
                status.channel_utilization = int(cu_match.group(1))

            # Parse max EIRP from radio table - "CE/ME" shows "15/29"
            max_eirp_match = re.search(
                r"^\s*\d+\s+\S+\s+1\s+5G\s+\S+\s+\w+\s+[\d-]+/[\d\w-]+\s+\d+/(\d+)",
                output,
                re.MULTILINE,
            )
            if max_eirp_match:
                status.max_power = int(max_eirp_match.group(1))

            # Parse SSID from VAP table - "SSID" column
            ssid_match = re.search(
                r"WPA.*?PSK\s+\d+\s+(\S+)\s*$",
                output,
                re.MULTILINE,
            )
            if ssid_match:
                status.ssid = ssid_match.group(1)

            # Parse connected clients from "display station all"
            # Format: MAC          AP ID Ap name        Rf/WLAN  Band  Type  Rx/Tx      RSSI  VLAN  IP address       SSID
            # 6284-0aa2-0dab   0     eca1-d153-2250 1/2      5G    11ax  108/72     -80   1     192.168.1.15     HuaweiAP
            client_list = []
            client_pattern = re.compile(
                r"^([0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4})\s+"  # MAC
                r"\d+\s+\S+\s+"  # AP ID, AP name
                r"\d+/\d+\s+"  # Rf/WLAN
                r"(\S+)\s+"  # Band (5G, 2.4G)
                r"(\S+)\s+"  # Type (11ax, 11ac, etc)
                r"(\d+)/(\d+)\s+"  # Rx/Tx rates
                r"(-?\d+)\s+"  # RSSI
                r"\d+\s+"  # VLAN
                r"(\S+)\s+"  # IP address
                r"(\S+)",  # SSID
                re.MULTILINE,
            )
            for match in client_pattern.finditer(output):
                client = ClientInfo(
                    mac=match.group(1),
                    band=match.group(2),
                    wifi_type=match.group(3),
                    rx_rate=int(match.group(4)),
                    tx_rate=int(match.group(5)),
                    rssi=int(match.group(6)),
                    ip=match.group(7),
                    ssid=match.group(8),
                )
                client_list.append(client)
            
            if client_list:
                status.client_list = client_list
                # Also get SSID from first client if not found earlier
                if not status.ssid and client_list[0].ssid:
                    status.ssid = client_list[0].ssid

        except Exception as err:
            _LOGGER.error("Failed to get AP status: %s", err)
            status.online = False

        return status

    async def set_wifi_5g(self, enabled: bool) -> bool:
        """Enable or disable 5GHz WiFi."""
        try:
            if enabled:
                cmd = "radio 1"
            else:
                cmd = "undo radio 1"

            commands = [
                "wlan",
                f"vap-profile name {VAP_PROFILE_BUSINESS}",
                cmd,
            ]

            # Handle confirmation prompt for undo
            if not enabled:
                output = await self._run_commands([
                    "system-view",
                    "wlan",
                    f"vap-profile name {VAP_PROFILE_BUSINESS}",
                    "undo radio 1",
                    "Y",
                    "quit",
                    "quit",
                    "quit",
                ])
            else:
                await self._run_config_commands(commands)

            return True
        except Exception as err:
            _LOGGER.error("Failed to set 5GHz WiFi: %s", err)
            return False

    async def set_wifi_2g(self, enabled: bool) -> bool:
        """Enable or disable 2.4GHz WiFi."""
        try:
            if enabled:
                cmd = "radio 0"
            else:
                cmd = "undo radio 0"

            commands = [
                "wlan",
                f"vap-profile name {VAP_PROFILE_BUSINESS}",
                cmd,
            ]

            if not enabled:
                output = await self._run_commands([
                    "system-view",
                    "wlan",
                    f"vap-profile name {VAP_PROFILE_BUSINESS}",
                    "undo radio 0",
                    "Y",
                    "quit",
                    "quit",
                    "quit",
                ])
            else:
                await self._run_config_commands(commands)

            return True
        except Exception as err:
            _LOGGER.error("Failed to set 2.4GHz WiFi: %s", err)
            return False

    async def set_power(self, eirp: int) -> bool:
        """Set transmit power (EIRP in dBm)."""
        try:
            commands = [
                "wlan",
                "ap-id 0",
                "radio 1",
                f"eirp {eirp}",
            ]
            await self._run_config_commands(commands)
            return True
        except Exception as err:
            _LOGGER.error("Failed to set power: %s", err)
            return False

    async def set_night_mode(
        self,
        enabled: bool,
        start: time | None = None,
        end: time | None = None,
    ) -> bool:
        """Set night mode schedule."""
        try:
            commands = [
                "wlan",
                f"radio-5g-profile name {RADIO_5G_PROFILE}",
            ]

            if enabled and start and end:
                commands.append(
                    f"auto-off service start-time {start.strftime('%H:%M')}:00 "
                    f"end-time {end.strftime('%H:%M')}:00"
                )
            else:
                commands.append("undo auto-off service start-time")

            await self._run_config_commands(commands)
            return True
        except Exception as err:
            _LOGGER.error("Failed to set night mode: %s", err)
            return False

    async def set_ap_mode(self, mode: str) -> bool:
        """Set AP mode (fat/fit). Requires reboot!"""
        try:
            if mode not in ("fat", "fit"):
                _LOGGER.error("Invalid AP mode: %s", mode)
                return False

            await self._run_commands([
                "system-view",
                f"ap-mode {mode}",
                "Y",  # Confirm
                "quit",
            ])
            return True
        except Exception as err:
            _LOGGER.error("Failed to set AP mode: %s", err)
            return False

    async def save_config(self) -> bool:
        """Save configuration to flash."""
        try:
            await self._run_commands(["save", "y"])
            return True
        except Exception as err:
            _LOGGER.error("Failed to save config: %s", err)
            return False

    async def reboot(self) -> bool:
        """Reboot the AP."""
        try:
            await self._run_commands(["reboot", "y"])
            return True
        except Exception as err:
            _LOGGER.error("Failed to reboot: %s", err)
            return False
