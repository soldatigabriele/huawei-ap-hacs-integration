# Huawei AirEngine 5760-51 Setup Guide

> **Note**: Replace all placeholder credentials (`YOUR_USERNAME`, `YOUR_PASSWORD`, `YOUR_AP_IP`) with your actual values.

## Device Information

| Property | Value |
|----------|-------|
| Model | AirEngine 5760-51 |
| Mode | Fat (standalone) |
| Firmware | V200R021C10SPC100 |
| MAC Address | ECA1-D153-2250 |
| Serial Number | 6R22600 15282 Y |
| Part Number | 02353GES-001 |
| Power Requirement | DC 48V/0.9A or PoE 802.3BT90 (90W) |

## Network Details

| Interface | IP Address | Notes |
|-----------|------------|-------|
| Vlanif1 (Management) | DHCP (check your router) | Main management interface |
| Vlanif100 | 169.254.2.1/24 | LeaderAP management |
| Loopback1023 | 192.168.254.254 | Internal |

## Credentials

### SSH/Web Access

| Username | Password | Privilege |
|----------|----------|-----------|
| YOUR_USERNAME | YOUR_PASSWORD | Level 15 (full admin) |
| admin | (original, may need reset) | Level 15 |

### WiFi Networks

| SSID | Security | Password | Visible | Radio |
|------|----------|----------|---------|-------|
| HuaweiAP | WPA2-PSK-AES | (set in security-profile) | Yes | 5GHz only |

**Note**: 
- 2.4GHz radio is disabled
- Management SSID (HUAWEI-LeaderAP-2250) is disabled
- Only 1 active VAP for maximum power savings

## Radio Configuration (Current Settings)

### Current Status

| Radio | Band | Status | Channel | Bandwidth | EIRP | Notes |
|-------|------|--------|---------|-----------|------|-------|
| 0 | 2.4GHz | **DISABLED** | - | - | - | No VAPs assigned |
| 1 | 5GHz | Active | 149 | 80MHz | 18 dBm | Primary radio |

### Why 2.4GHz is Disabled
- Only modern devices (MacBook M1, iPhones) connect to this AP
- All support 5GHz WiFi 6
- Main router handles IoT/legacy 2.4GHz devices
- Reduces power consumption and heat

### Power Settings (Optimized for Single Room)

| Radio | Default EIRP | Current EIRP | Power Reduction |
|-------|--------------|--------------|-----------------|
| 5GHz | 29 dBm (~800mW) | 18 dBm (~63mW) | ~12x less |
| 2.4GHz | 26 dBm (~400mW) | Disabled | N/A |

### Re-enable 2.4GHz Radio

If you need 2.4GHz back in the future:

```
system-view
wlan

# Add 2.4GHz back to main SSID
vap-profile name huawei-leaderap-business
  radio 0
  quit

# Add 2.4GHz back to management SSID (optional)
vap-profile name huawei-leaderap
  radio 0
  quit

quit
save
```

### Disable 2.4GHz Radio Again

```
system-view
wlan

vap-profile name huawei-leaderap-business
  undo radio 0
  quit

vap-profile name huawei-leaderap
  undo radio 0
  quit

quit
save
```

### Change 5GHz Channel and Bandwidth

```
system-view
wlan
ap-id 0
radio 1

# Disable auto-channel and auto-bandwidth first
calibrate auto-channel-select disable
calibrate auto-bandwidth disable

# Set channel (options: 36, 40, 44, 48, 149, 153, 157, 161, 165)
# Bandwidth options: 20mhz, 40mhz, 80mhz, 160mhz
channel 80mhz 149

quit
quit
quit
quit
save
```

### Adjust Transmit Power (EIRP)

```
system-view
wlan
ap-id 0
radio 1

# Disable auto power first
calibrate auto-txpower-select disable

# Set EIRP (in dBm, lower = less power/heat)
# 29 = max, 20 = medium, 15 = low, 10 = very low
eirp 18

quit
quit
quit
quit
save
```

### Power Reference Table

| EIRP (dBm) | Power (mW) | Use Case |
|------------|------------|----------|
| 29 | ~800 | Large area, multiple rooms |
| 23 | ~200 | Medium office |
| 20 | ~100 | Large room |
| 18 | ~63 | Medium room (current) |
| 15 | ~32 | Small room |
| 10 | ~10 | Very small space |

## Connecting via CLI

### SSH Connection (macOS/Linux)

```bash
# Simple connection
ssh YOUR_USERNAME@YOUR_AP_IP

# With sshpass for scripting
sshpass -p 'YOUR_PASSWORD' ssh YOUR_USERNAME@YOUR_AP_IP
```

### Expect Script for Automation

```bash
expect << 'EOF'
set timeout 60
spawn sshpass -p "YOUR_PASSWORD" ssh -o StrictHostKeyChecking=no YOUR_USERNAME@YOUR_AP_IP

expect -re {<[^>]+>}
send "screen-length 0 temporary\r"

expect -re {<[^>]+>}
send "display current-configuration\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
```

### Web Interface

**CURRENTLY DISABLED** - HTTP server is off for power savings.

To re-enable:
```
system-view
http server enable
quit
save
```

When enabled:
- URL: https://YOUR_AP_IP
- Username: YOUR_USERNAME
- Password: YOUR_PASSWORD

## Essential Commands

### View Configuration

```
# Disable pagination (do this first!)
screen-length 0 temporary

# Show running config
display current-configuration

# Show saved config
display saved-configuration

# Show version info
display version

# Show startup files
display startup

# Show interface status
display interface brief

# Show WLAN status
display vap all
display ssid-profile all
display security-profile all
```

### Save Configuration (CRITICAL!)

```
save
# Then press 'y' to confirm
```

**WARNING**: Changes are NOT saved automatically. Always run `save` after making changes or they will be lost on reboot!

### Enter Configuration Mode

```
system-view
# Prompt changes from <hostname> to [hostname]
```

### WLAN Configuration

```
system-view
wlan

# View profiles
display ssid-profile all
display security-profile all
display vap-profile all

# Modify SSID
ssid-profile name huawei-leaderap-business
  ssid NewSSIDName
  quit

# Modify password
security-profile name huawei-leaderap-business
  security wpa2 psk pass-phrase YourNewPassword aes
  quit

# Don't forget to save!
quit
save
```

### User Management

```
system-view
aaa

# Create new user
local-user newuser password irreversible-cipher YourPassword
local-user newuser privilege level 15
local-user newuser service-type terminal ssh http

quit
save
```

### Set Country Code

```
system-view
wlan
regulatory-domain-profile name default
  country-code IT  # or your country code
  quit
quit
save
```

## Temperature Monitoring

### Check Temperature

```
display temperature all
```

### Normal Operating Temperatures

| Sensor | Normal Range | Max Allowed |
|--------|--------------|-------------|
| CPU0-CPU4 | 30-50°C | 110°C |
| IRF0/IRF3 | 30-50°C | 110°C |
| LM750 | 30-50°C | 100°C |

**Note**: Enterprise APs run warmer than consumer devices. 35-45°C is completely normal. The metal chassis acts as a heatsink - feeling warm to touch is expected and healthy.

### If Running Hot (>60°C)
1. Check ventilation - don't mount in enclosed spaces
2. Reduce EIRP (transmit power)
3. Disable unused radios (2.4GHz)
4. Check for high CPU usage: `display cpu-usage`

## Troubleshooting

### AP Resets After Reboot
**Cause**: Configuration not saved
**Fix**: Run `save` command after any changes

### "Permission denied" on SSH
**Cause**: Wrong credentials or user not configured for SSH
**Fix**: Check username/password, ensure `service-type ssh` is set

### Power Warning on Login
```
Warning: The required power supply mode for the device is 802.3BT90.
The current power supply is insufficient (Limited)
```
**Cause**: AP needs 90W PoE but getting less
**Impact**: Some features may be limited (e.g., maximum radio power)
**Fix**: Use 802.3bt compatible PoE switch or injector, or DC power adapter

### SSH Connection Hangs
**Cause**: Huawei CLI needs interactive terminal
**Fix**: Use expect scripts or `-tt` flag for pseudo-terminal

## Factory Reset (if needed)

Hold the reset button for 10+ seconds during boot to restore factory defaults.

Default IP after reset: 169.254.1.1

## Important Notes

1. **Always save after changes** - This is the #1 cause of "lost configuration"
2. **Password change prompt** - New users may be forced to change password on first login
3. **Session timeout** - CLI sessions timeout after inactivity, unsaved changes are lost
4. **Firmware location** - `flash:/AirEngineX760-V200R021C10SPC100.cc`
5. **Config file** - Saved to `flash:/vrpcfg.zip`
6. **2.4GHz is disabled** - Only 5GHz radio active
7. **Management SSID disabled** - Only "HuaweiAP" broadcasts
8. **Power is reduced** - EIRP set to 18 dBm for single-room coverage
9. **Night mode active** - Radio OFF from 00:30 to 08:00
10. **Beacon interval increased** - 200 TUs (from default 100)
11. **HTTP server disabled** - SSH-only access
12. **LED is disabled** - Use `undo led off` to re-enable
13. **BLE/Bluetooth inactive** - No profile bound, effectively powered off
14. **PoE limitation** - AP wants 90W but likely getting less; runs in "Limited" mode

## Quick Health Check Script

```bash
#!/bin/bash
expect << 'EOF'
set timeout 30
spawn sshpass -p "YOUR_PASSWORD" ssh -o StrictHostKeyChecking=no YOUR_USERNAME@YOUR_AP_IP

expect -re {<[^>]+>}
send "screen-length 0 temporary\r"

expect -re {<[^>]+>}
send "display version | include uptime\r"

expect -re {<[^>]+>}
send "display vap all\r"

expect -re {<[^>]+>}
send "display interface brief\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
```

## Power Saving Features (Current Settings)

### Active Power-Saving Configurations

| Feature | Status | Effect |
|---------|--------|--------|
| 2.4GHz Radio | Disabled | ~30% radio power saved |
| Management SSID | Disabled | Less overhead |
| EIRP Reduced | 18 dBm (from 29) | ~12x less TX power |
| Beacon Interval | 200 TUs (from 100) | Half the beacons |
| Night Mode | 00:30-08:00 | Radio completely off |
| HTTP Server | Disabled | SSH-only access |
| LED | Off | Minor savings |
| BLE/Bluetooth | Not active | No power used |

### Manual WiFi On/Off Toggle

You can turn WiFi on/off instantly via CLI or script.

**Turn WiFi OFF:**
```
system-view
wlan
vap-profile name huawei-leaderap-business
undo radio 1
# Press Y to confirm
quit
quit
quit
# Don't save if you want it to restore on reboot
```

**Turn WiFi ON:**
```
system-view
wlan
vap-profile name huawei-leaderap-business
radio 1
quit
quit
quit
```

**Using the helper script:**
```bash
./ap_cli.sh wifi-off   # Turn off
./ap_cli.sh wifi-on    # Turn on
./ap_cli.sh save       # Make permanent (optional)
```

**Note:** Changes are temporary unless you run `save`. On reboot, the saved configuration is restored.

### Night Mode (Scheduled Radio Off)

The 5GHz radio automatically turns OFF from 00:30 to 08:00.

**Configure Night Mode:**
```
system-view
wlan
radio-5g-profile name default
auto-off service start-time 00:30:00 end-time 08:00:00
quit
quit
quit
save
```

**Disable Night Mode:**
```
system-view
wlan
radio-5g-profile name default
undo auto-off service
quit
quit
quit
save
```

### Beacon Interval

Increased from 100 to 200 TUs (less frequent transmissions).

**Set Beacon Interval:**
```
system-view
wlan
radio-5g-profile name default
beacon-interval 200
quit
quit
quit
save
```

### Disable Management SSID

Removes the hidden HUAWEI-LeaderAP-2250 network.

**Disable:**
```
system-view
wlan
vap-profile name huawei-leaderap
undo radio 1
quit
quit
quit
save
```

**Re-enable:**
```
system-view
wlan
vap-profile name huawei-leaderap
radio 1
quit
quit
quit
save
```

### Disable HTTP Server (SSH-Only Access)

**Disable HTTP:**
```
system-view
undo http server enable
# Press Y to confirm
quit
save
```

**Re-enable HTTP:**
```
system-view
http server enable
quit
save
```

### BLE/Bluetooth Status

**Current Status: NOT ACTIVE (no power used)**

The AP has built-in BLE 5.2 hardware, but it's only activated when:
1. A BLE profile is created AND bound to the AP
2. The radio-mode is set to 3radio

Since neither condition is met, BLE is effectively off.

**Check BLE status:**
```
display ble all
# Shows 0 = BLE not active

system-view
wlan
ap-id 0
radio 2
# Warning about "does not take effect" = BLE radio off
```

**If you ever need BLE (for IoT beacons, location tracking, etc.):**
```
system-view
wlan

# Create BLE profile
ble-profile name my-ble
broadcaster enable
tx-power 0
quit

# Bind to AP
ap-id 0
ble-profile my-ble

# Set 3-radio mode (optional, enables dedicated BLE radio)
quit
ap-system-profile name default
radio-mode 3radio

quit
quit
quit
save
```

**Disable BLE again:**
```
system-view
wlan
ap-id 0
undo ble-profile
quit
quit
quit
save
```

## LED Control

### Current Status: OFF

### Turn LED Off

```
system-view
wlan
ap-system-profile name default
led off
quit
quit
quit
save
```

### Turn LED Back On

```
system-view
wlan
ap-system-profile name default
undo led off
quit
quit
quit
save
```

## Diagnostic Commands

```
# Radio status (channel, power, clients)
display radio all

# Active SSIDs and connected clients
display vap all

# Temperature sensors
display temperature all

# CPU and memory
display cpu-usage
display memory-usage

# Full configuration
display current-configuration
```

## Time and NTP Configuration

### Set Timezone

**Important:** Run from user view (`<hostname>` prompt), NOT system-view!

```
clock timezone CET add 01:00:00
save
```

Common timezones:
- `CET add 01:00:00` - Central European Time (Italy, Germany, France)
- `GMT add 00:00:00` - UK/Ireland
- `EST minus 05:00:00` - US Eastern
- `PST minus 08:00:00` - US Pacific

### Set Date/Time Manually

```
clock datetime HH:MM:SS YYYY-MM-DD
```

Example:
```
clock datetime 22:42:00 2026-01-31
save
```

### Enable NTP (Automatic Time Sync)

```
system-view
ntp-service enable
ntp-service unicast-server 216.239.35.0
ntp-service unicast-server 216.239.35.4
quit
save
```

**Note:** NTP requires IP addresses, not hostnames. Above are Google's NTP servers.

### Check NTP Status

```
display ntp-service status
display ntp-service sessions
```

---

*Last updated: 2026-01-31*
*Configuration saved: Yes (flash:/vrpcfg.zip)*

**Current Config Summary:**
- 5GHz: Channel 149 / 80MHz / 18 dBm
- 2.4GHz: Channel 1 / 20MHz / 15 dBm
- Night mode: **Disabled**
- Timezone: CET (UTC+1)
- NTP: Enabled (Google time servers)
- Beacon interval: 200 TUs
- HTTP disabled (SSH only)
- LED off
- BLE inactive (no profile bound)
- Only 1 SSID active (HuaweiAP)
