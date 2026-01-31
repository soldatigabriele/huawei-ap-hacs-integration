"""Constants for the Huawei AP integration."""

DOMAIN = "huawei_ap"

# Default values
DEFAULT_PORT = 22
DEFAULT_SCAN_INTERVAL = 30
DEFAULT_HOST = ""
DEFAULT_USERNAME = ""

# VAP profile name
VAP_PROFILE_BUSINESS = "huawei-leaderap-business"
VAP_PROFILE_MGMT = "huawei-leaderap"
RADIO_5G_PROFILE = "default"

# Power limits (EIRP in dBm)
MIN_POWER = 10
MAX_POWER = 29
DEFAULT_POWER = 18

# AP Modes
AP_MODE_FAT = "fat"
AP_MODE_FIT = "fit"

# Radio IDs
RADIO_2G = 0
RADIO_5G = 1

# Attributes
ATTR_TEMPERATURE = "temperature"
ATTR_CPU_USAGE = "cpu_usage"
ATTR_MEMORY_USAGE = "memory_usage"
ATTR_UPTIME = "uptime"
ATTR_UPTIME_SECONDS = "uptime_seconds"
ATTR_CHANNEL = "channel"
ATTR_BANDWIDTH = "bandwidth"
ATTR_POWER = "power"
ATTR_CLIENTS = "clients"
ATTR_WIFI_5G_ON = "wifi_5g_on"
ATTR_WIFI_2G_ON = "wifi_2g_on"
ATTR_NIGHT_MODE_ENABLED = "night_mode_enabled"
ATTR_NIGHT_START = "night_start"
ATTR_NIGHT_END = "night_end"
ATTR_AP_MODE = "ap_mode"
ATTR_ONLINE = "online"

# Config keys
CONF_HOST = "host"
CONF_PORT = "port"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"
CONF_SCAN_INTERVAL = "scan_interval"
