# Huawei AirEngine AP Integration for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

Control and monitor your Huawei AirEngine 5760-51 Access Point from Home Assistant.

## Features

- **WiFi Control**: Turn 5GHz and 2.4GHz radios on/off
- **Power Control**: Adjust transmit power (EIRP) from 10-29 dBm
- **Night Mode**: Schedule automatic radio off times
- **Monitoring**: Temperature, CPU, memory, uptime, connected clients
- **AP Mode**: Switch between FAT (standalone) and FIT (managed) modes
- **Configuration**: Save config to flash, reboot

## Installation

### HACS (Recommended)

1. Open HACS in Home Assistant
2. Click the three dots menu → **Custom repositories**
3. Add this repository URL: `https://github.com/YOUR_USERNAME/huawei-ap-ha`
4. Select category: **Integration**
5. Click **Add**
6. Search for "Huawei AirEngine AP" and install
7. Restart Home Assistant

### Manual Installation

1. Download the `custom_components/huawei_ap` folder
2. Copy it to your Home Assistant `config/custom_components/` directory
3. Restart Home Assistant

## Configuration

1. Go to **Settings → Devices & Services**
2. Click **Add Integration**
3. Search for "Huawei AP"
4. Enter your AP details:
   - **IP Address**: Your AP's IP (e.g., `192.168.1.21`)
   - **Username**: SSH username (e.g., `cursor`)
   - **Password**: SSH password
   - **Scan Interval**: How often to poll status (default: 30 seconds)

## Entities

### Controls

| Entity | Type | Description |
|--------|------|-------------|
| 5GHz WiFi | Switch | Turn 5GHz radio on/off |
| 2.4GHz WiFi | Switch | Turn 2.4GHz radio on/off |
| Night Mode | Switch | Enable/disable scheduled radio off |
| Transmit Power | Number | EIRP slider (10-29 dBm) |
| Night Mode Start | Time | When to turn radio off |
| Night Mode End | Time | When to turn radio back on |
| AP Mode | Select | FAT (standalone) or FIT (managed) |
| Save Configuration | Button | Save config to flash |
| Reboot | Button | Reboot the AP |

### Sensors

| Entity | Type | Description |
|--------|------|-------------|
| Online | Binary Sensor | AP connectivity status |
| Temperature | Sensor | CPU temperature (°C) |
| CPU Usage | Sensor | CPU usage (%) |
| Memory Usage | Sensor | Memory usage (%) |
| Uptime | Sensor | Time since last boot |
| Channel | Sensor | Current 5GHz channel |
| Connected Clients | Sensor | Number of connected devices |
| Current Power | Sensor | Current EIRP setting (dBm) |

## Dashboard Example

```yaml
type: entities
title: Huawei AP
entities:
  - entity: binary_sensor.huawei_ap_online
  - entity: switch.huawei_ap_5ghz_wifi
  - entity: switch.huawei_ap_2_4ghz_wifi
  - entity: number.huawei_ap_transmit_power
  - entity: sensor.huawei_ap_temperature
  - entity: sensor.huawei_ap_cpu_usage
  - entity: sensor.huawei_ap_connected_clients
  - entity: button.huawei_ap_save_configuration
```

## Important Notes

- **Changes are temporary** unless you press "Save Configuration"
- **AP Mode change requires reboot** - switching to FIT mode requires an Access Controller
- The integration connects via SSH using the `asyncssh` library
- Polling interval can be adjusted during setup (default: 30 seconds)

## Tested On

- Huawei AirEngine 5760-51
- Firmware: V200R021C10SPC100
- Home Assistant 2024.1+

## License

MIT License
