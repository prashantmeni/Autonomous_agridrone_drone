# Hardware

This project uses a Raspberry Pi companion computer paired with a Pixhawk 2.4.8 flight controller running ArduPilot firmware. The Pi runs the Python application and user-facing services; the flight controller runs ArduPilot and handles stabilization, attitude control, navigation, and motor control.

## Purpose

Use this page to confirm the hardware configuration. Hardware components are divided into three categories:

1. **Physical hardware** — components present on the drone.
2. **Software integration** — how each component connects to the software stack.
3. **Hardware testing** — what has been verified through testing.

## 1. Physical Hardware Specifications

| Component | Specification | Qty | Availability | Evidence | Confidence |
|-----------|--------------|-----|-------------|----------|------------|
| Flight Controller | Pixhawk 2.4.8, ArduPilot firmware | 1 | Physical | Live heartbeat on COM9: `autopilot=3` (ArduPilot), `type=2` (Copter), VID:PID `1209:5741` | A |
| Companion Computer | Raspberry Pi | 1 | Physical | Documented companion computer; runs Python app, FastAPI API, telemetry, mission logic | B |
| GPS Module | NEO-M8N | 1 | Physical | Used for position data and autonomous navigation | B |
| Brushless Motors | A2212 1000KV | 4 | Physical | Mounted on quadcopter frame; ESCs regulate motor speed per FC commands | B |
| ESCs | 30A Brushless ESC | 4 | Physical | Connected to motors; receive control signals from Pixhawk | B |
| Propellers | Matched to A2212 motors | 4 | Physical | Part of quadcopter propulsion system | B |
| Battery | 3S LiPo | 1 | Physical | Supplies propulsion power; monitored via SYS_STATUS for voltage/current/remaining | B |
| Power Distribution | Power distribution board + voltage regulation | 1 | Physical | Distributes battery power to FC, ESCs, Pi, and peripherals | B |
| Camera | Camera module with servo pan-tilt | 1 | Physical | Captures agricultural images; supports ArUco marker detection | B |
| Wi-Fi | Wi-Fi connectivity | 1 | Physical | API on port 8000; CORS allows `http://localhost:5173`; no 4G USB dongle | B |
| Charger | IMAX B6 3S LiPo balanced charger | 1 | Physical | External contact-based charger for battery charging after landing | B |
| Charging Dock | Copper contact pads, onboard electrodes | 1 | Physical | Conductive contact pads on landing platform; matching electrodes under drone | B |

**Important:** Hardware components are listed based on the physical drone build. Absence of a component's specifications in the GitHub repository does **not** mean the component is absent from the physical drone. Repository files document software integration, not a complete hardware bill of materials.

## 2. Software Integration

| Hardware Component | Software Interface | Config File | Status |
|-------------------|-------------------|-------------|--------|
| Pixhawk 2.4.8 (ArduPilot) | `mavutil.mavlink_connection('COM9', baud=115200)` | `connection: auto` | Implemented, live-tested |
| Raspberry Pi | Python app, FastAPI :8000 | `config/production.yaml` | Documented |
| NEO-M8N GPS | MAVLink `GPS_RAW_INT` parsing | `gps_required: true` | Code implemented |
| A2212 motors + 30A ESCs | FC handles motor output (not direct software control) | N/A | FC-managed |
| 3S LiPo Battery | `SYS_STATUS` battery monitoring | `minimum_battery_percent: 25` | Code implemented |
| Camera | `OpenCVCamera`, `CameraManager` | `camera.enabled: false` | Code implemented; hardware not connected in dev |
| Wi-Fi | TCP/IP stack, port 8000 | `API_HOST=0.0.0.0`, `API_PORT=8000` | Documented |
| IMAX B6 Charger | `WirelessChargingStation` voltage-trend inference | No config section | Software detection logic only; physical charger external |
| Charging Dock | Copper contact pads, onboard electrodes | No config section | Physical dock; software inference only |

## 3. Hardware Testing Matrix

| Component | Test Performed | Result | Evidence | Status |
|-----------|--------------|--------|----------|--------|
| Pixhawk 2.4.8 (ArduPilot) | Heartbeat detection on COM9 | PASS | Live probe: `autopilot=3`, `type=2` | PASS |
| Pixhawk 2.4.8 (ArduPilot) | Mode switching (HOLD→LOITER, POSCTL→POSHOLD, AUTO→AUTO, ALTCTL→ALT_HOLD) | PASS | Live API + FC heartbeat confirm | PASS |
| MAVLink link | Auto-detect, reconnect on replug | PASS | Live log: `heartbeat restored` | PASS |
| Disease detection model | PC inference (~20ms) | PASS | Direct Python test on `cropguard.static-int8.onnx` | PASS |
| Disease detection (field) | Healthy corn 88%, leaf scorch 82% | PASS | User field test screenshots | PASS |
| Camera | Live feed 640×480 | PASS | User field test screenshot | PASS |
| GPS | Field acquisition | PASS | User field test | PASS |
| Battery | Field telemetry | PASS | User field test | PASS |
| Charging (IMAX B6) | Physical charging test | NOT TESTED | No charging test data in repo | NOT TESTED |
| Wi-Fi connectivity | Network connectivity | NOT TESTED | No Wi-Fi test data in repo | NOT TESTED |
| Servo pan-tilt | Camera gimbal control | NOT TESTED | No gimbal test data in repo | NOT TESTED |

## 4. Firmware vs. Board Revision

- **Flight Controller Board:** Pixhawk 2.4.8 (hardware board, physical)
- **Firmware:** ArduPilot (verified via MAVLink heartbeat: `autopilot=3`, `MAV_AUTOPILOT_ARDUPILOTMEGA`)
- **Firmware Version:** Not recorded in repository; read from Mission Planner parameter `FIRMWARE_VER` for final documentation
- **Board Revision:** Pixhawk 2.4.8 (physical hardware marking)

The board revision (Pixhawk 2.4.8) and firmware (ArduPilot) are distinct. The firmware has been verified via live heartbeat; the board revision is based on physical hardware identification.

## 5. Charging System

The contact-based charging system uses an external **IMAX B6 3S LiPo balanced charger** with conductive contact charging (not inductive wireless charging).

| Component | Description | Status |
|-----------|-------------|--------|
| External Charger | IMAX B6 3S LiPo balanced charger | Physical hardware, external to drone |
| Contact Pads | Copper contact pads on landing platform | Physical hardware |
| Onboard Electrodes | Corresponding electrodes under drone | Physical hardware |
| Touchdown Detection | Software inference from flight state (disarmed, alt < 0.25m, FSM LANDED/DISARMED) | Implemented in `perception/charging.py` |
| Charging Detection | Voltage-trend inference (30s median-of-halves, 10s settle, 0.02V rise threshold) | Implemented in `perception/charging.py` |
| Safety Interlock | Touchdown verification before charging enable | Software logic only; physical interlock not in repo |

**Important:** The software charging detection logic is implemented and tested. The physical charging dock, copper contact pads, onboard electrodes, relay/MOSFET switching, and IMAX B6 charger integration have **not** been physically tested in this repository. Automatic charging is **not** claimed as operational without physical test evidence.

## 6. Connectivity

- **Wi-Fi:** Used for API communication (port 8000). No 4G USB dongle.
- **MAVLink Serial:** COM9 on PC (Windows), `/dev/ttyACM0` on Raspberry Pi (Linux), 115200 baud.

## Safety Note

A missing camera, missing obstacle sensor, or unavailable model should not be hidden behind a "ready" claim. Use degraded status reporting instead.

Examples from the project safety model:

- `CAMERA_UNAVAILABLE`
- `OBSTACLE_SENSOR_UNAVAILABLE`
- `MODEL_NOT_AVAILABLE`
- `DEGRADED`

## Related Docs

- [raspberry-pi-setup.md](raspberry-pi-setup.md)
- [pixhawk-setup.md](pixhawk-setup.md)
- [mavlink.md](mavlink.md)
- [safety.md](safety.md)
- [hardware/physical-hardware.md](hardware/physical-hardware.md)
- [hardware/software-integration.md](hardware/software-integration.md)
- [hardware/hardware-testing.md](hardware/hardware-testing.md)
- [hardware/charging-hardware.md](hardware/charging-hardware.md)