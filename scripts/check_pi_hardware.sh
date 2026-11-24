#!/usr/bin/env bash
# Read-only hardware check for the AgriDrone companion Pi.
#
# Answers the two questions that actually block bring-up: is a camera visible
# to the kernel and to libcamera, and is the flight controller talking on the
# telemetry UART. Nothing here changes state, restarts a unit, or opens the
# serial port, so it is safe to run while agridrone.service is live.
#
# Usage:  ./scripts/check_pi_hardware.sh
set -uo pipefail

APP="${APP:-/home/agridrone123/agridrone}"
API="${API:-http://127.0.0.1}"
PY="$APP/.venv/bin/python"

hdr()  { printf '\n== %s ==\n' "$*"; }
ok()   { printf '  [ OK ] %s\n' "$*"; }
bad()  { printf '  [FAIL] %s\n' "$*"; }
warn() { printf '  [WARN] %s\n' "$*"; }

camera_ok=0
link_ok=0

# ------------------------------------------------------------------- system
hdr "system"
printf '  %s\n' "$(uname -srm)"
printf '  %s\n' "$(tr -d '\0' < /proc/device-tree/model 2>/dev/null || echo 'model unknown')"
printf '  uptime: %s\n' "$(uptime -p 2>/dev/null || echo unknown)"

# ------------------------------------------------------------------- camera
hdr "camera: libcamera"
cams=""
if command -v rpicam-vid >/dev/null 2>&1; then
    cams="$(timeout 20 rpicam-vid --list-cameras 2>&1)"
    printf '%s\n' "$cams" | sed 's/^/  /'
else
    warn "rpicam-vid is not installed (run scripts/install_pi_camera.sh)"
fi
if printf '%s\n' "$cams" | grep -qE '^[[:space:]]*[0-9]+[[:space:]]*:'; then
    camera_ok=1
    ok "libcamera enumerates a sensor"
elif printf '%s\n' "$cams" | grep -qi 'no cameras available'; then
    bad "libcamera sees no sensor at all"
fi

hdr "camera: kernel"
csi=0
for n in /proc/device-tree/csi@7e800000 /proc/device-tree/csi@7e801000; do
    [ -e "$n" ] && csi=$((csi + 1))
done
if [ "$csi" -gt 0 ]; then
    ok "$csi CSI device-tree node(s) present"
else
    bad "no CSI device-tree node: the Pi does not detect a camera connector"
fi

echo "  capture nodes (pipeline stages are ignored by the service):"
capture=0
for v in /sys/class/video4linux/video*; do
    [ -e "$v" ] || continue
    name="$(cat "$v/name" 2>/dev/null || echo '?')"
    case "$name" in
        *codec*|*isp*|*hevc*|*stats*|*image_fx*) continue ;;
    esac
    printf '    /dev/%-8s %s\n' "$(basename "$v")" "$name"
    capture=$((capture + 1))
done
[ "$capture" -eq 0 ] && echo "    none"
[ "$capture" -gt 0 ] && camera_ok=1

if [ -e /dev/i2c-10 ]; then
    ok "camera I2C bus /dev/i2c-10 exists"
else
    warn "no /dev/i2c-10: consistent with no CSI sensor being probed"
fi

echo "  USB devices:"
usb="$(lsusb 2>/dev/null | grep -viE 'root hub|linux foundation')"
if [ -n "$usb" ]; then
    printf '%s\n' "$usb" | sed 's/^/    /'
    if printf '%s\n' "$usb" | grep -qiE 'camera|webcam|uvc|video'; then
        camera_ok=1
        ok "a USB camera is attached"
    fi
else
    echo "    only root hubs - no USB device behind them"
fi

hdr "camera: application"
if [ -x "$PY" ] && "$PY" -c "import picamera2" >/dev/null 2>&1; then
    ok "picamera2 imports from the project venv"
else
    warn "picamera2 does not import from $PY (scripts/install_pi_camera.sh fixes this)"
fi
cam_status="$(curl -s --max-time 15 "$API/api/camera/status" 2>/dev/null)"
if [ -n "$cam_status" ]; then
    printf '  %s\n' "$cam_status"
    case "$cam_status" in
        *'"status":"READY"'*) camera_ok=1 ;;
    esac
else
    warn "the API did not answer /api/camera/status"
fi

# --------------------------------------------------------------- flight ctl
hdr "flight controller: serial"
if [ -e /dev/serial0 ]; then
    target="$(readlink -f /dev/serial0 2>/dev/null || echo '?')"
    ok "/dev/serial0 -> $target"
    if [ "$target" = "/dev/ttyAMA0" ]; then
        ok "GPIO UART is mapped to ttyAMA0 (miniuart-bt overlay active)"
    else
        warn "expected /dev/ttyAMA0; Bluetooth may still own the UART"
    fi
else
    bad "/dev/serial0 is missing (run scripts/enable_pi_uart.sh, then reboot)"
fi
if id -nG 2>/dev/null | tr ' ' '\n' | grep -qx dialout; then
    ok "user $(id -un) is in the dialout group"
else
    warn "user $(id -un) is not in dialout; the port cannot be opened"
fi
if command -v fuser >/dev/null 2>&1; then
    holder="$(fuser /dev/serial0 2>/dev/null | tr -s ' ')"
    [ -n "$holder" ] && echo "  held open by pid(s):$holder (expected: the drone service)"
fi
echo "  UART in dmesg:"
dmesg 2>/dev/null | grep -iE 'ttyAMA|serial0' | tail -4 | sed 's/^/    /'
[ -z "$(dmesg 2>/dev/null | grep -iE 'ttyAMA|serial0')" ] && \
    echo "    nothing (dmesg may need sudo; not a failure by itself)"

hdr "flight controller: link"
drone_status="$(curl -s --max-time 15 "$API/api/drone/status" 2>/dev/null)"
if [ -n "$drone_status" ]; then
    printf '  %s\n' "$(printf '%s' "$drone_status" | head -c 400)"
    case "$drone_status" in
        *'"connected":true'*) link_ok=1 ;;
    esac
else
    warn "the API did not answer /api/drone/status"
fi

health="$(curl -s --max-time 15 "$API/api/health" 2>/dev/null)"
if [ -n "$health" ]; then
    for check in pixhawk link; do
        verdict="$(printf '%s' "$health" | grep -o "\"$check\":\"[A-Z]*\"" | head -1)"
        case "$verdict" in
            *PASS*) ok "$check: PASS" ;;
            *FAIL*) bad "$check: FAIL" ;;
            *)      warn "$check: ${verdict:-not reported}" ;;
        esac
    done
fi

# ------------------------------------------------------------------ verdict
hdr "verdict"
if [ "$camera_ok" -eq 1 ]; then
    ok "camera: a capture source exists"
else
    bad "camera: nothing to capture from"
    echo "         reseat the ribbon in the CAMERA connector with the Pi off,"
    echo "         or plug in a USB webcam. See docs/troubleshooting.md."
fi
if [ "$link_ok" -eq 1 ]; then
    ok "flight controller: MAVLink link is up"
else
    bad "flight controller: no link"
    echo "         FC TX -> Pi pin 10 (GPIO15/RXD), FC RX -> Pi pin 8 (GPIO14/TXD),"
    echo "         GND -> any GND. Power the FC from its own battery."
fi
echo
