# MAVLink

The project communicates with a Pixhawk 2.4.8 flight controller running ArduPilot firmware through MAVLink. The connection is configured in `config/*.yaml` and can be overridden by environment variables.

## Purpose

This document is the authoritative reference for the MAVLink transport used by the project.

## Actual settings in the repo

The default and environment-specific config files show the following patterns:

```yaml
# config/default.yaml
mavlink:
  connection: ${MAVLINK_CONNECTION:/dev/ttyACM0}
  baud: 115200
  heartbeat_timeout_s: 5.0
  reconnect_delay_s: 2.0
```

```yaml
# config/simulation.yaml
mavlink:
  connection: udp:127.0.0.1:14540
  baud: 115200
```

```yaml
# config/development.yaml
mavlink:
  # auto-detects a Pixhawk on USB (COM5-style on a PC, /dev/ttyACM* on Linux)
  connection: auto
  baud: 115200
```

## Supported connection types

The repo expects a local serial device in production, auto-detection in
development, and a UDP SITL target in simulation:

- Auto-detect: `auto` (any attached flight controller, by USB identity, then
  any `/dev/ttyACM*`, `/dev/ttyUSB*`, `/dev/serial0` or `/dev/ttyAMA*` port)
- Serial: `/dev/ttyACM0` (Linux, FC over USB) or `COM5` (PC, FC over USB)
- Pi GPIO UART: `/dev/serial0` (a Pixhawk TELEM wire on GPIO14/15)
- SITL UDP: `udp:127.0.0.1:14540`

Note the pymavlink syntax is `udp:<host>:<port>` — the `udp://` URL form is
not valid pymavlink and fails with `getaddrinfo failed`.

## Raspberry Pi over the GPIO UART (telemetry wire)

A Pixhawk's **TELEM** port can drive the Pi's 40-pin UART directly, with no
USB adapter in between. Two things are needed.

**1. Enable the UART.** On a Pi 4 the PL011 UART on the GPIO header is handed
to Bluetooth and the mini-UART takes the serial console, so `/dev/ttyAMA0`
never appears. Free it:

```bash
sudo ./scripts/enable_pi_uart.sh
sudo reboot
ls -l /dev/serial0      # -> /dev/ttyAMA0
```

The script adds `dtoverlay=miniuart-bt` and `enable_uart=1` to
`/boot/firmware/config.txt` and drops `console=serial0` from
`/boot/firmware/cmdline.txt` (the kernel console must not hold the UART).
Backups are kept as `config.txt.bak.agridrone` / `cmdline.txt.bak.agridrone`.

**2. Wire the FC.** Pixhawk TELEM is 3.3 V logic, the same as the Pi's GPIO.

The Pi's UART is on **GPIO14 (TXD, physical pin 8)** and **GPIO15 (RXD,
physical pin 10)** — the fourth and fifth pins down on the right-hand column
of the header. GPIO8 (pin 24) and GPIO10 (pin 19) are ordinary GPIOs with no
UART function: wiring the FC there produces a silent port forever.

| FC TELEM | Pi header | Pi pin |
| --- | --- | --- |
| TX | GPIO15 (RXD) | 10 |
| RX | GPIO14 (TXD) | 8 |
| GND | GND | 6, 9, 20, 25, 30, 34, 39 |

Power the flight controller from its own battery and connect only TX, RX and
GND. Do **not** tie the FC's 5 V pin to the Pi's 5 V while the Pi is
USB-powered — that back-feeds the rail.

Then point the service at the port:

```dotenv
MAVLINK_CONNECTION=/dev/serial0
MAVLINK_BAUD=115200
```

### Confirming the link

```bash
curl -s http://agridrone.local/api/drone/status | head -c 120
# {"connected":true,"armed":false,"mode":"GUIDED",...
```

If `connected` stays `false` and the log keeps saying
`MAVLink: no heartbeat after 15s - re-resolving device`, the port is open but
nothing is talking on it. Check the wiring and that the FC is powered.

**A floating RX line is not a flight controller.** With nothing wired to
GPIO15, the pin picks up noise and pymavlink decodes it as `BAD_DATA`. The
link monitor ignores those frames, so the Pi correctly reports
`pixhawk: FAIL` rather than pretending a controller is attached.

## PC over USB

Running the stack on a Windows PC with the flight controller on USB needs no
extra configuration: `config/development.yaml` uses `connection: auto`, which
scans the serial ports for a Pixhawk (by product string first, then known USB
vendor:product ids such as `26AC:0011`, `2DAE:1002`, `0483:5740`). The log
line `MAVLink using COM5 (configured auto)` confirms the port that won.

- A specific port can be forced with `MAVLINK_CONNECTION=COM5`.
- If another application (QGroundControl, Mission Planner) already holds the
  port, opening fails and the app keeps retrying honestly — close the other
  application first.
- Replugging the FC into a different USB port is picked up automatically.

## Environment variables

```dotenv
MAVLINK_CONNECTION=auto
MAVLINK_BAUD=115200
```

Or for simulation:

```bash
export MAVLINK_CONNECTION=udp:127.0.0.1:14540
export MAVLINK_BAUD=115200
```

## Runtime verification

```bash
python3 scripts/check_mavlink.py
```

Expected behavior:

- `FOUND COM5 (configured auto)` (or `FOUND /dev/ttyACM0`, `FOUND udp:127.0.0.1:14540`)
- `HEARTBEAT OK` when the link is healthy
- non-zero exit if the heartbeat does not arrive in time

## Safety note

If MAVLink heartbeat fails, the app cannot confidently treat the drone as operational. Mission execution and takeoff flow should be treated as blocked unless the controller is actually reachable.

## Related docs

- [pixhawk-setup.md](pixhawk-setup.md)
- [flight-modes.md](flight-modes.md)
- [telemetry.md](telemetry.md)
