# Software Integration

This document maps each physical hardware component to its software interface in the Autonomous Smart Farming Drone project.

## Integration Matrix

| Hardware Component | Software Interface | Config File | Status | Evidence |
|-------------------|-------------------|-------------|--------|----------|
| Pixhawk 2.4.8 (ArduPilot) | `mavutil.mavlink_connection('COM9', baud=115200)` | `connection: auto` | Implemented, live-tested | Live heartbeat on COM9, mode switching verified |
| Raspberry Pi | Python app, FastAPI :8000 | `config/production.yaml` | Documented | `docs/raspberry-pi-setup.md`, `scripts/install_pi.sh` |
| NEO-M8N GPS | MAVLink `GPS_RAW_INT` parsing | `gps_required: true` | Code implemented | `src/drone/mavlink/telemetry.py` parses GPS_RAW_INT |
| A2212 motors + 30A ESCs | FC handles motor output (not direct software control) | N/A | FC-managed | Pixhawk firmware handles motor control |
| 3S LiPo Battery | `SYS_STATUS` battery monitoring | `minimum_battery_percent: 25` | Code implemented | `src/drone/mavlink/telemetry.py` parses SYS_STATUS |
| Camera | `OpenCVCamera`, `CameraManager` | `camera.enabled: false` | Code implemented; hardware not connected in dev | `src/drone/perception/camera.py` |
| Wi-Fi | TCP/IP stack, port 8000 | `API_HOST=0.0.0.0`, `API_PORT=8000` | Documented | FastAPI on port 8000 |
| IMAX B6 Charger | `WirelessChargingStation` voltage-trend inference | No config section | Software detection logic only | `src/drone/perception/charging.py` |
| Charging Dock | Copper contact pads, onboard electrodes | No config section | Physical dock; software inference only | `src/drone/perception/charging.py` |

## MAVLink Connection Details

The Pixhawk 2.4.8 running ArduPilot connects via serial/USB:

- **PC (Windows):** COM9, 115200 baud, auto-detected via USB identity
- **Raspberry Pi (Linux):** `/dev/ttyACM0`, 115200 baud
- **SITL:** `udp:127.0.0.1:14540` (pymavlink syntax, not `udp://`)

Connection resolution order:
1. `auto` — scans serial ports for flight controller by USB identity
2. Network targets (`udp:`, `tcp:`, etc.) — used verbatim
3. `serial:` prefix — stripped before opening
4. Explicit `COM<n>` — matched case-insensitively
5. Configured path verbatim, when it exists
6. by-id prefix matching
7. `/dev/ttyACM*`, `/dev/ttyUSB*`
8. Windows USB scan (fallback)

## Software Components by Hardware Domain

| Domain | Components | Files |
|--------|-----------|-------|
| Flight Control | MAVLink connection, commands, telemetry, health | `src/drone/mavlink/` |
| Companion Computer | FastAPI API, WebSocket, lifecycle | `src/drone/api/`, `src/drone/core/lifecycle.py` |
| GPS Navigation | GPS_RAW_INT parsing, position tracking | `src/drone/mavlink/telemetry.py`, `src/drone/navigation/` |
| Camera/AI | OpenCV capture, ONNX inference | `src/drone/perception/camera.py`, `src/drone/perception/crop_ai.py`, `ai_disease_detection/` |
| Charging | Voltage-trend inference | `src/drone/perception/charging.py` |
| Safety | Preflight, failsafe, battery, GPS, link monitors | `src/drone/safety/` |

## Configuration Files

| File | Purpose | Environment |
|------|---------|-------------|
| `config/default.yaml` | Base configuration (all defaults) | All |
| `config/development.yaml` | Development overrides (`connection: auto`) | PC development |
| `config/simulation.yaml` | Simulation overrides (UDP SITL) | SITL testing |
| `config/production.yaml` | Production overrides (Pi deployment) | Raspberry Pi |
