# Pixhawk Setup (ArduPilot)

This page explains the expected Pixhawk 2.4.8 configuration for the project. The system depends on ArduPilot for flight-critical control.

## Purpose

Use this file to validate the airframe, telemetry, and failsafe setup before enabling missions or takeoff logic.

## Step-by-step

### 1. Flash ArduPilot

Use Mission Planner to flash the appropriate ArduPilot firmware for the selected airframe.

### 2. Calibrate the flight controller

Perform the standard calibration sequence:

- accelerometer
- compass
- gyroscope
- level/ground alignment

### 3. Configure the airframe

Set the vehicle to a quadrotor or the matching airframe used in your test hardware. The project assumes a multicopter configuration.

### 4. Configure failsafes

The project treats ArduPilot failsafes as authoritative. Examples include:

- low battery behavior
- return-to-launch actions
- RC loss behavior

### 5. Connect the telemetry link

Two wiring options. Both carry MAVLink at 115200 baud.

**Option A — TELEM straight to the Pi's GPIO UART** (no USB adapter):

```bash
sudo ./scripts/enable_pi_uart.sh
sudo reboot
ls -l /dev/serial0      # -> /dev/ttyAMA0
```

| FC TELEM | Pi header | Pi pin |
| --- | --- | --- |
| TX | GPIO15 (RXD) | 10 |
| RX | GPIO14 (TXD) | 8 |
| GND | GND | 6, 9, 20, 25, 30, 34, 39 |

The Pi's UART is on GPIO14 (TXD, pin 8) and GPIO15 (RXD, pin 10). GPIO8
(pin 24) and GPIO10 (pin 19) are plain GPIOs — a TELEM wire there gives a
permanently silent port.

Power the FC from its own battery; connect only TX, RX and GND. Do not tie
the FC's 5 V pin to the Pi's 5 V while the Pi is USB-powered.

```dotenv
MAVLINK_CONNECTION=/dev/serial0
MAVLINK_BAUD=115200
```

**Option B — USB adapter.** The Pixhawk's USB port appears as a virtual COM
port:

```bash
dmesg | grep ttyACM
ls -l /dev/ttyACM*
```

```dotenv
MAVLINK_CONNECTION=/dev/ttyACM0
MAVLINK_BAUD=115200
```

With either option, `MAVLINK_CONNECTION=auto` also works: it finds the USB
port by its identity, and falls back to the Pi's GPIO UART.

### 6. Verify heartbeat

```bash
python3 scripts/check_mavlink.py
```

Or over the API:

```bash
curl -s http://agridrone.local/api/drone/status | head -c 120
# {"connected":true,"armed":false,"mode":"GUIDED",...
```

The app requires a healthy MAVLink connection before it should proceed with operational workflows.

If `connected` stays `false` while the log says
`MAVLink: no heartbeat after 15s - re-resolving device`, the port is open but
silent — check the wiring and that the FC is powered. A floating RX line
produces only `BAD_DATA` noise, which the link monitor deliberately ignores
so that a missing flight controller cannot look like a connected one.

## Safety rule

ArduPilot remains responsible for stabilization, actuator control, and emergency behavior. The Pi only orchestrates inputs and health policy.

## Related docs

- [mavlink.md](mavlink.md)
- [safety.md](safety.md)
- [flight-modes.md](flight-modes.md)
- [troubleshooting.md](troubleshooting.md)