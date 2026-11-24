# Physical Hardware Specifications

This document lists the physical hardware components of the Autonomous Smart Farming Drone. Components are listed based on the physical drone build. Absence of a component's specifications in the GitHub repository does **not** mean the component is absent from the physical drone.

## Component Inventory

| # | Component | Specification | Qty | Status | Evidence | Confidence |
|---|-----------|--------------|-----|--------|----------|------------|
| 1 | Flight Controller | Pixhawk 2.4.8, ArduPilot firmware | 1 | Physical | Live heartbeat on COM9: `autopilot=3` (ArduPilot), `type=2` (Copter), VID:PID `1209:5741` | A |
| 2 | Companion Computer | Raspberry Pi | 1 | Physical | Documented companion computer; runs Python app, FastAPI API, telemetry, mission logic | B |
| 3 | GPS Module | NEO-M8N | 1 | Physical | Used for position data and autonomous navigation | B |
| 4 | Brushless Motors | A2212 1000KV | 4 | Physical | Mounted on quadcopter frame; ESCs regulate motor speed per FC commands | B |
| 5 | ESCs | 30A Brushless ESC | 4 | Physical | Connected to motors; receive control signals from Pixhawk | B |
| 6 | Propellers | Matched to A2212 motors | 4 | Physical | Part of quadcopter propulsion system | B |
| 7 | Battery | 3S LiPo | 1 | Physical | Supplies propulsion power; monitored via SYS_STATUS for voltage/current/remaining | B |
| 8 | Power Distribution | Power distribution board + voltage regulation | 1 | Physical | Distributes battery power to FC, ESCs, Pi, and peripherals | B |
| 9 | Camera | Camera module with servo pan-tilt | 1 | Physical | Captures agricultural images; supports ArUco marker detection | B |
| 10 | Wi-Fi | Wi-Fi connectivity | 1 | Physical | API on port 8000; CORS allows `http://localhost:5173`; no 4G USB dongle | B |
| 11 | Charger | IMAX B6 3S LiPo balanced charger | 1 | Physical | External contact-based charger for battery charging after landing | B |
| 12 | Charging Dock | Copper contact pads, onboard electrodes | 1 | Physical | Conductive contact pads on landing platform; matching electrodes under drone | B |

## Important Notes

- **Repository absence ≠ physical absence:** Components not mentioned in repository source code or configuration files may still be present on the physical drone. Repository files document software integration, not a complete hardware bill of materials.
- **Firmware vs. Board:** Pixhawk 2.4.8 is the hardware board revision. ArduPilot is the firmware running on it. These are distinct and have been verified separately (board via physical identification, firmware via live MAVLink heartbeat).
- **Charger:** IMAX B6 3S LiPo balanced charger is an external physical device. It is not controlled by software; the software only infers charging status from battery voltage trends.
