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
