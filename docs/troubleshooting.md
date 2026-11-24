# Troubleshooting

This page focuses on the practical checks that match the project’s scripts and runtime structure.

## Purpose

Use these checks when the app, MAVLink link, or dashboard does not respond as expected.

## Basic commands

### MAVLink health

```bash
python3 scripts/check_mavlink.py
```

### API health

```bash
curl -sf http://localhost:8000/api/health
```

### Serial device check

```bash
ls -l /dev/ttyACM*
dmesg | grep ttyACM
```

For a Pixhawk TELEM wire on the Pi's GPIO UART:

```bash
ls -l /dev/serial0 /dev/ttyAMA0
```

If `/dev/serial0` is missing, the GPIO UART is still held by Bluetooth — run
`sudo ./scripts/enable_pi_uart.sh` and reboot. See
[docs/mavlink.md](mavlink.md#raspberry-pi-over-the-gpio-uart-telemetry-wire).

### Local service start

```bash
python -m drone.main --config config/development.yaml
```

### One-shot hardware check (Pi)

```bash
./scripts/check_pi_hardware.sh
```

Read-only: it reports whether libcamera and the kernel see a camera, whether
`/dev/serial0` is mapped to `ttyAMA0` and held by the service, and what the API
says about the MAVLink link, then prints a verdict. Safe to run while the drone
service is live.

## Common issues

### No heartbeat on MAVLink

Possible causes:

- wrong serial device path
- wrong baud rate
- PX4 not running or not connected
- SITL not running on `udp:127.0.0.1:14540`
- **on the Pi with a TELEM wire**: nothing connected to GPIO15 (RXD, physical
  pin 10), so the line floats and the port only ever produces `BAD_DATA`
  noise — or, if the FC is wired to GPIO8/GPIO10 (pins 24/19) instead, the
  port stays completely silent. Either way the link monitor reports
  `connected: false`, which is correct. Check the wiring
  (FC TX -> Pi pin 10, FC RX -> Pi pin 8, GND) and that the FC is powered.

### API not responding

Check:

- Python process is running
- port 8000 is not blocked
- environment file is valid

### Dashboard is blank or stale

Check:

- backend is reachable
- websocket endpoint `ws://localhost:8000/ws/telemetry` is available
- `npm run dev` is running in `dashboard/`

### Camera not detected

The dashboard shows `CAMERA_UNAVAILABLE` and `rpicam-vid --list-cameras` says
`No cameras available!`. Work down this list — the first three are hardware:

```bash
rpicam-vid --list-cameras     # authoritative: must list a sensor
vcgencmd get_camera            # secondary; legacy stack only
ls /proc/device-tree/csi@7e800000 /proc/device-tree/csi@7e801000
ls /dev/video*                 # a CSI module gives /dev/video0 (unicam)
dmesg | grep -iE 'unicam|csi|imx|ov5'
```

`rpicam-vid --list-cameras` is the check that matters. `vcgencmd get_camera`
reports on the legacy camera stack, so it can print `supported=0 detected=0`
on a perfectly working libcamera sensor — do not rely on it alone.

- **`No cameras available!` and no `csi@...` nodes**: the Pi sees no sensor at
  all. Power the Pi off and reseat the ribbon — it must be in the connector
  labelled **CAMERA** (not **DISPLAY**), fully inserted, clip closed. A ribbon
  that worked before and stopped after a reboot was disturbed, not broken
  software.
- **Only `bcm2835-isp*` / `bcm2835-codec*` nodes, no `unicam` node**: same
  cause. Those nodes exist without a sensor and cannot produce frames.
- **A USB webcam**: `lsusb` must list it as a device, not just the root hubs.
  `type: picamera2` is still fine — libcamera is tried first, then the service
  sweeps `/dev/video*` and uses the webcam.
- **Sensor visible but the app still fails**: the virtualenv cannot import
  `picamera2`. Run `sudo ./scripts/install_pi_camera.sh` and check
  `.venv/bin/python -c "import picamera2"`. `import cv2; cv2.VideoCapture(0)`
  failing on its own is not conclusive: OpenCV 5 needs an index, not a
  `/dev/videoN` path, and the service already converts.
- **A reseat needs a reboot**: the firmware probes the connectors during
  boot, so a camera that was just plugged in or re-seated is invisible until
  the Pi restarts. `sudo reboot`, then check again.
- **Do not set `camera_auto_detect=0`**: with it off, this firmware never
  instantiates the CSI receiver at all - `/proc/device-tree/csi@7e800000`
  stays absent and `rpicam-vid --list-cameras` reports no cameras even with a
  perfectly good module attached. The setting must stay `1`.

The module fitted here is an **OV5647** (Camera Module v1). It is supported:
libcamera lists it as `ov5647 [2592x1944 10-bit GBRG]` on the 640x480, 1296x972,
1920x1080 and 2592x1944 modes, and the service streams it through picamera2 at
640x480.

Never set `camera.enabled: true` to silence a warning — a camera that is
configured but absent makes preflight report WARN, which is the honest answer.

### Mission fails to start

Check:

- the mission ID exists
- health checks are passing
- no critical safety gate is active
- the drone is not in a blocked state

## Safety reminder

Do not continue autonomous operations on uncertain health. If the system cannot verify the link or safety state, stop and investigate.

## Related docs

- [mavlink.md](mavlink.md)
- [safety.md](safety.md)
