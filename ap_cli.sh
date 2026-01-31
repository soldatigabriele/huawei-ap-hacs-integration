#!/bin/bash
# Huawei AirEngine 5760-51 CLI Helper
# Usage: ./ap_cli.sh [command]

# Load credentials from .env file
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -f "$SCRIPT_DIR/.env" ]; then
    source "$SCRIPT_DIR/.env"
else
    echo "Error: .env file not found!"
    echo "Copy .env.example to .env and fill in your credentials:"
    echo "  cp .env.example .env"
    exit 1
fi

# Validate required variables
if [ -z "$AP_IP" ] || [ -z "$AP_USER" ] || [ -z "$AP_PASS" ]; then
    echo "Error: Missing required credentials in .env file"
    echo "Required: AP_IP, AP_USER, AP_PASS"
    exit 1
fi

run_command() {
    local cmd="$1"
    expect << EOF
set timeout 60
log_user 1
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "screen-length 0 temporary\r"

expect -re {<[^>]+>}
send "$cmd\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
}

case "$1" in
    config)
        echo "=== Current Configuration ==="
        run_command "display current-configuration"
        ;;
    version)
        echo "=== Version Info ==="
        run_command "display version"
        ;;
    status)
        echo "=== AP Status ==="
        run_command "display vap all"
        ;;
    interfaces)
        echo "=== Interface Status ==="
        run_command "display interface brief"
        ;;
    save)
        echo "=== Saving Configuration ==="
        expect << EOF
set timeout 90
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "save\r"

expect "*y/n*"
send "y\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
        echo "Configuration saved!"
        ;;
    shell)
        echo "=== Interactive Shell ==="
        sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no $AP_USER@$AP_IP
        ;;
    ping)
        echo "=== Ping Test ==="
        ping -c 3 $AP_IP
        ;;
    temp)
        echo "=== Temperature ==="
        run_command "display temperature all"
        ;;
    radio)
        echo "=== Radio Status ==="
        run_command "display radio all"
        ;;
    enable-2g)
        echo "=== Enabling 2.4GHz Radio ==="
        expect << EOF
set timeout 90
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "system-view\r"

expect -re {\[.*\]}
send "wlan\r"

expect -re {\[.*\]}
send "vap-profile name huawei-leaderap-business\r"

expect -re {\[.*\]}
send "radio 0\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {<[^>]+>}
send "save\r"

expect "*y/n*"
send "y\r"

expect -re {<[^>]+>}
send "display radio all\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
        echo "2.4GHz enabled!"
        ;;
    disable-2g)
        echo "=== Disabling 2.4GHz Radio ==="
        expect << EOF
set timeout 90
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "system-view\r"

expect -re {\[.*\]}
send "wlan\r"

expect -re {\[.*\]}
send "vap-profile name huawei-leaderap-business\r"

expect -re {\[.*\]}
send "undo radio 0\r"

expect {
    "*Y/N*" { send "Y\r"; exp_continue }
    -re {\[.*\]} {}
}

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {<[^>]+>}
send "save\r"

expect "*y/n*"
send "y\r"

expect -re {<[^>]+>}
send "display radio all\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
        echo "2.4GHz disabled!"
        ;;
    wifi-off)
        echo "=== Turning WiFi OFF ==="
        expect << EOF
set timeout 90
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "system-view\r"

expect -re {\[.*\]}
send "wlan\r"

expect -re {\[.*\]}
send "vap-profile name huawei-leaderap-business\r"

expect -re {\[.*\]}
send "undo radio 1\r"

expect "*Y/N*"
send "Y\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {<[^>]+>}
send "display vap all\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
        echo ""
        echo "WiFi is now OFF (not saved - will restore on reboot)"
        echo "Run './ap_cli.sh save' to make permanent"
        ;;
    wifi-on)
        echo "=== Turning WiFi ON ==="
        expect << EOF
set timeout 90
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "system-view\r"

expect -re {\[.*\]}
send "wlan\r"

expect -re {\[.*\]}
send "vap-profile name huawei-leaderap-business\r"

expect -re {\[.*\]}
send "radio 1\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {<[^>]+>}
send "display vap all\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
        echo ""
        echo "WiFi is now ON (not saved - will restore on reboot)"
        echo "Run './ap_cli.sh save' to make permanent"
        ;;
    power)
        if [ -z "$2" ]; then
            echo "Usage: $0 power <eirp_dbm>"
            echo ""
            echo "EIRP values (dBm):"
            echo "  29  - Maximum (~800mW)"
            echo "  23  - High (~200mW)"
            echo "  20  - Medium (~100mW)"
            echo "  18  - Current setting (~63mW)"
            echo "  15  - Low (~32mW)"
            echo "  12  - Very low (~16mW)"
            echo "  10  - Minimum (~10mW)"
            echo ""
            echo "Example: $0 power 15"
            exit 1
        fi
        EIRP="$2"
        echo "=== Setting 5GHz EIRP to $EIRP dBm ==="
        expect << EOF
set timeout 90
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "system-view\r"

expect -re {\[.*\]}
send "wlan\r"

expect -re {\[.*\]}
send "ap-id 0\r"

expect -re {\[.*\]}
send "radio 1\r"

expect -re {\[.*\]}
send "eirp $EIRP\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {\[.*\]}
send "quit\r"

expect -re {<[^>]+>}
send "display radio all\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
        echo ""
        echo "Power set to $EIRP dBm (not saved - will restore on reboot)"
        echo ""
        echo "Test signal on Mac: Option+click WiFi icon, check RSSI"
        echo "  -50 to -65 dBm = Good target for single room"
        echo ""
        echo "Run './ap_cli.sh save' to make permanent"
        ;;
    signal)
        echo "=== Checking WiFi Signal on this Mac ==="
        echo ""
        /System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport -I 2>/dev/null | grep -E "SSID|RSSI|lastTxRate|channel|MCS" || echo "Run this on your Mac (not available here)"
        echo ""
        echo "RSSI Guide:"
        echo "  -30 to -50: Excellent (overkill)"
        echo "  -50 to -65: Good (ideal target)"
        echo "  -65 to -75: Fair (still usable)"
        echo "  -75 to -85: Weak (may have issues)"
        ;;
    backup)
        BACKUP_DIR="$(dirname "$0")/backups"
        mkdir -p "$BACKUP_DIR"
        TIMESTAMP=$(date +%Y%m%d_%H%M%S)
        BACKUP_FILE="$BACKUP_DIR/config_$TIMESTAMP.txt"
        echo "=== Backing up configuration to $BACKUP_FILE ==="
        expect << EOF | grep -v "^spawn\|^Warning:\|^\*\*\|^Info:\|^$" | sed '1,/screen-length/d' | sed '/^<.*>quit/,$d' > "$BACKUP_FILE"
set timeout 120
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "screen-length 0 temporary\r"

expect -re {<[^>]+>}
send "display current-configuration\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
        if [ -s "$BACKUP_FILE" ]; then
            echo ""
            echo "Backup saved: $BACKUP_FILE"
            echo "Size: $(wc -l < "$BACKUP_FILE") lines"
            ls -la "$BACKUP_FILE"
        else
            echo "Backup may have failed - check $BACKUP_FILE"
        fi
        ;;
    backups)
        BACKUP_DIR="$(dirname "$0")/backups"
        echo "=== Available Backups ==="
        if [ -d "$BACKUP_DIR" ]; then
            ls -la "$BACKUP_DIR"/*.txt 2>/dev/null || echo "No backups found"
        else
            echo "No backups directory"
        fi
        ;;
    diff)
        if [ -z "$2" ]; then
            echo "Usage: $0 diff <backup_file>"
            echo ""
            echo "Compares current config with a backup file"
            echo "Example: $0 diff backups/config_20260131_120000.txt"
            exit 1
        fi
        BACKUP_FILE="$2"
        if [ ! -f "$BACKUP_FILE" ]; then
            echo "File not found: $BACKUP_FILE"
            exit 1
        fi
        echo "=== Comparing current config with $BACKUP_FILE ==="
        TEMP_FILE=$(mktemp)
        expect << EOF | grep -v "^spawn\|^Warning:\|^\*\*\|^Info:\|^$" | sed '1,/screen-length/d' | sed '/^<.*>quit/,$d' > "$TEMP_FILE"
set timeout 120
spawn sshpass -p "$AP_PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null $AP_USER@$AP_IP

expect -re {<[^>]+>}
send "screen-length 0 temporary\r"

expect -re {<[^>]+>}
send "display current-configuration\r"

expect -re {<[^>]+>}
send "quit\r"

expect eof
EOF
        diff -u "$BACKUP_FILE" "$TEMP_FILE" || echo "(no differences)"
        rm -f "$TEMP_FILE"
        ;;
    *)
        echo "Huawei AP CLI Helper"
        echo ""
        echo "Usage: $0 <command>"
        echo ""
        echo "Commands:"
        echo "  config      - Show current configuration"
        echo "  version     - Show firmware version"
        echo "  status      - Show VAP/WLAN status"
        echo "  interfaces  - Show interface status"
        echo "  radio       - Show radio status (channels, power)"
        echo "  temp        - Show temperature sensors"
        echo "  save        - Save configuration to flash"
        echo "  shell       - Open interactive SSH session"
        echo "  ping        - Test connectivity"
        echo "  enable-2g   - Enable 2.4GHz radio"
        echo "  disable-2g  - Disable 2.4GHz radio"
        echo "  wifi-on     - Turn WiFi ON (5GHz)"
        echo "  wifi-off    - Turn WiFi OFF (5GHz)"
        echo "  power <dbm> - Set transmit power (e.g., power 15)"
        echo "  signal      - Check WiFi signal on this Mac"
        echo "  backup      - Backup current config to file"
        echo "  backups     - List available backups"
        echo "  diff <file> - Compare current config with backup"
        echo ""
        echo "AP Details:"
        echo "  IP: $AP_IP"
        echo "  User: $AP_USER"
        echo ""
        echo "Current config: 5GHz only, Ch 149/80MHz, 18 dBm"
        echo ""
        echo "Note: wifi-on/off changes are temporary unless you run 'save'"
        ;;
esac
