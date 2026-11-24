# 11_ACADEMIC_REPORT_CONTENT.md

# Academic Report Content Extraction

**Source:** Repository audit of `Autonomous_agridrone_drone-main`
**Confidence Classification:** A = Verified from code/tests, B = From docs/config, C = Inferred, D = Not implemented

---

## Front Matter

### Project Title
**Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming**

*Note: The repository itself is titled "Autonomous Smart Farming Drone." The contact-based charging feature is in the project title but has no hardware implementation in the repository (see Section 08_CONTACT_CHARGING_AUDIT.md).*

### Abstract (Evidence-Based)
This project presents a companion-computer ground control system for an autonomous agricultural drone. The system comprises a Raspberry Pi (documented companion computer) running a Python FastAPI application that communicates with an ArduPilot flight controller over MAVLink via serial/USB. The system provides:

- MAVLink communication with auto-detection of the flight controller on serial ports (PC: COM ports; Pi: /dev/ttyACM0)
- ArduPilot-aware flight mode encoding (plain custom_mode vs PX4 packed layout)
- Telemetry monitoring (mode, armed, position, battery, GPS, EKF)
- Health evaluation with honest degraded states (never fakes sensor data)
- Mission planning and autonomous navigation logic (SURVEY, MONITOR, RTL)
- Web dashboard (Vite + React) for monitoring and control
- Disease detection AI module (code complete; no trained model weights)
- Contact-based charging detection (software inference only; no hardware)

**Current verification status:** The MAVLink link has been verified live on a PC with an ArduPilot flight controller (COM9). Mode switching (HOLD→LOITER, POSCTL→POSHOLD, AUTO, ALTCTL→ALT_HOLD) was confirmed against the FC's own heartbeat. The system is NOT flight-ready on the bench (no GPS fix, battery UNKNOWN, disarmed).

### Acknowledgement
*To be completed by the student — not in repository.*

### List of Abbreviations

| Abbreviation | Meaning | Source |
|--------------|---------|--------|
| ArduPilot | Open-source autopilot firmware | Live probe: `autopilot=3` |
| MAVLink | Micro Air Vehicle Link protocol | `connection.py`, `commands.py` |
| FC | Flight Controller | Live: Pixhawk-compatible on COM9 |
| Pi | Raspberry Pi (companion computer) | README, docs/raspberry-pi-setup.md |
| SITL | Software In The Loop | `simulation/sitl/start_sitl.sh` |
| GPS | Global Positioning System | `telemetry.py` GPS_RAW_INT parsing |
| EKF | Extended Kalman Filter | `telemetry.py` ESTIMATOR_STATUS parsing |
| FSM | Finite State Machine | `core/state.py` |
| API | Application Programming Interface | `api/server.py` |
| UI | User Interface | `dashboard/` Vite + React |
| ONNX | Open Neural Network Exchange | `ai_disease_detection/ai_disease/onnx_engine.py` |
| RTL | Return To Launch | `commands.py:rtl()`, `mode_mapping()` RTL=6 |
| AUTO | Autonomous mode | `mode_mapping()` AUTO=3 |
| LOITER | Hold position mode | `mode_mapping()` LOITER=5 |
| STABILIZE | Stabilized mode | `mode_mapping()` STABILIZE=0 |
| POSHOLD | Position hold mode | `mode_mapping()` POSHOLD=16 |
| ALT_HOLD | Altitude hold mode | `mode_mapping()` ALT_HOLD=2 |
| CAMERA_UNAVAILABLE | Honest degraded state | `perception/camera.py` |
| MODEL_NOT_FOUND | Honest AI model state | `crop_ai.py:150-153` |

### List of Figures (Recommended)
*Figures to be created by the student based on verified architecture:*
1. Overall system block diagram (PC/Pi ↔ FC ↔ Dashboard)
2. ArduPilot flight-control architecture (mode encoding branch)
3. Hardware connection diagram (FC on COM9, Pi on /dev/ttyACM0)
4. Power distribution diagram — NOT IN REPOSITORY (no power docs)
5. GPS and telemetry architecture
6. Pixhawk–Companion computer communication architecture
7. Autonomous mission flowchart
8. Contact charging dock architecture — NOT IN REPOSITORY (no hardware)
9. Charging interlock flowchart — NOT IN REPOSITORY (software only)
10. Complete system workflow

### List of Tables (Recommended)
*Tables extracted from this audit package (files 01-10).*

---

## Chapter 1 — Introduction

### 1.1 Introduction
Agricultural drones enable precision farming through crop monitoring, field surveying, and targeted intervention. This project develops a companion-computer ground control system that provides MAVLink communication, telemetry monitoring, mission planning, and health evaluation for an ArduPilot-based agricultural drone.

### 1.2 Background of Agricultural UAVs
UAVs in precision agriculture enable crop health monitoring, field boundary mapping, and autonomous survey missions. The companion computer pattern (Pi + flight controller) separates flight-critical control (FC) from autonomy and mission logic (Pi).

### 1.3 Problem Statement
Commercial drone systems are often closed and expensive. An open-source companion computer stack using ArduPilot, pymavlink, and FastAPI provides a transparent, auditable alternative for agricultural automation. However, honest state reporting (no fake sensor data) is critical for safety.

### 1.4 Objectives
1. Implement MAVLink communication with auto-detection of flight controller on serial ports.
2. Implement ArduPilot-aware flight mode encoding.
3. Provide honest telemetry and health monitoring (no faked data).
4. Implement mission planning and autonomous navigation logic.
5. Provide a web dashboard for monitoring and control.
6. Provide disease detection AI module infrastructure (model not included).
7. Provide contact-based charging detection logic (hardware not included).

### 1.5 Scope of the Project
**In scope:** Companion computer software, MAVLink link, telemetry, health API, dashboard, mission planning, AI module code, charging detection code.
**Out of scope:** Flight controller firmware, airframe construction, charging hardware, trained AI model, real flight testing.

### 1.6 Applications
- Crop health monitoring
- Field boundary mapping
- Autonomous survey missions
- Precision agriculture data collection

### 1.7 Significance
Provides an open, auditable drone control stack with honest degraded-state reporting for agricultural automation education and research.

### 1.8 Organization of the Report
Chapter 1: Introduction | Chapter 2: Literature Survey | Chapter 3: Methodology | Chapter 4: System Design | Chapter 5: Implementation | Chapter 6: Results | Chapter 7: Conclusion

---

## Chapter 2 — Literature Survey

### 2.1 Introduction
*To be completed by the student with actual references.*

### 2.2 UAVs in Precision Agriculture
*Reference-based content to be added by student.*

### 2.3 Autonomous Multirotor Navigation
*Reference-based content to be added by student.*

### 2.4 ArduPilot Flight-Control Architecture
The project uses ArduPilot firmware (verified: `autopilot=3`, `type=2` Copter). Flight modes are plain custom_mode numbers from the vehicle's `mode_mapping()` table.

### 2.5 GPS-Based Navigation
GPS data parsed from `GPS_RAW_INT` MAVLink messages. Health evaluation requires `fix_type >= 3` and `satellites >= 8`.

### 2.6 Companion Computer and MAVLink
The Pi (documented) or PC (verified) runs pymavlink over serial at 115200 baud. The companion computer is NOT the flight authority — the FC remains authoritative.

### 2.7 Camera-Based Crop Monitoring
Camera abstraction exists (`perception/camera.py`) but no camera is connected. Disease detection AI module is code-complete with no trained model.

### 2.8 AI-Based Agricultural Image Analysis
38-class PlantVillage classifier (EfficientNet backbone, ONNX Runtime). No model weights in repository; no independent accuracy verification.

### 2.9 Automated Landing and Docking
Precision landing logic exists (`precision_landing.py`, `landing_marker.py`) with ArUco marker support, but is disabled in dev/prod config and not camera-tested.

### 2.10 Contact-Based Charging
Charging detection software exists (`charging.py`) using battery-voltage trend inference. No hardware, circuits, or CAD in repository.

### 2.11 Research Gap
Honest degraded-state reporting in drone companion computer systems — never faking sensor data (battery UNKNOWN instead of CRITICAL, link FAIL instead of stale connected=True).

### 2.12 Summary
The project implements a complete companion computer software stack with verified MAVLink communication. Hardware integration (camera, charging, GPS on bench) remains pending.

---

## Chapter 3 — Proposed Methodology

### 3.1 Introduction
The methodology follows a companion-computer pattern: FC handles flight stabilization; Pi/PC handles autonomy, telemetry, and user interface.

### 3.2 Overall System Architecture
```
Dashboard (React/Vite) ↔ FastAPI (:8000) ↔ DroneApp ↔ MavlinkConnection ↔ ArduPilot FC (serial/USB)
```

### 3.3 Working Principle
1. Auto-detect FC on serial port (USB identity match)
2. Establish MAVLink link, receive heartbeat
3. Parse telemetry into snapshot
4. Evaluate health (PASS/FAIL/UNKNOWN)
5. Expose via REST API and WebSocket
6. Dashboard displays telemetry and accepts commands

### 3.4 ArduPilot Flight-Control Method
- Heartbeat declares `autopilot=3` (ArduPilot), `type=2` (Copter)
- `set_mode` branches on autopilot ID: ArduPilot → plain custom_mode; PX4 → packed 32-bit
- Aliases: HOLD→LOITER, POSCTL→POSHOLD, ALTCTL→ALT_HOLD, STABILIZED→STABILIZE

### 3.5 Autonomous Mission Planning
Mission waypoints uploaded via MAVLink MISSION_COUNT/MISSION_ITEM_INT. AUTO mode hands off to FC. Progress tracked via MISSION_CURRENT/MISSION_ITEM_REACHED.

### 3.6 GPS Navigation
GPS_RAW_INT parsed for fix_type, satellites, HDOP. Health gate requires fix >= 3 and satellites >= 8.

### 3.7 Companion-Computer Communication
Serial MAVLink at 115200 baud. PC: auto-detect COM port. Pi: /dev/ttyACM0 (documented, not verified).

### 3.8 Camera and AI Methodology
Camera abstraction (OpenCV V4L2, picamera2). AI: ONNX Runtime, 38 PlantVillage classes, preprocessing divide_255/imagenet, quality gates, tiled inference. **No model weights.**

### 3.9 Contact-Based Charging Method
Software inference: docked (disarmed, alt < 0.25m) + 10s settle + 30s voltage trend >= 0.02V → charging. **No hardware.**

### 3.10 Safety and Failsafe Method
Honest health checks: link FAIL after 5s silence, battery UNKNOWN when < 0, GPS FAIL when no fix. Preflight blocks arming when unhealthy.

### 3.11 Summary
Software stack complete and tested. Hardware integration pending.

---

## Chapter 4 — System Design and Architecture

### 4.1 Introduction
*See file 04_SOFTWARE_ARCHITECTURE.md for complete module-by-module breakdown.*

### 4.2 Hardware Requirements
*See file 02_HARDWARE_AUDIT.md. Only FC verified; Pi, camera, GPS, charging dock not present.*

### 4.3 Flight Controller and ArduPilot
*See file 03_ARDUPILOT_CONFIGURATION.md. ArduPilot Copter on COM9, firmware version unknown.*

### 4.4 Propulsion System
**NOT IN REPOSITORY.** No motor, ESC, propeller, or airframe documentation.

### 4.5 GPS and Compass
GPS parsing implemented. No fix on bench. Compass not documented.

### 4.6 Battery and Power Distribution
Battery monitoring from SYS_STATUS. No battery on bench (USB power only, UNKNOWN).

### 4.7 Companion Computer
Raspberry Pi 4/5 documented. Not present in repository.

### 4.8 Camera and Gimbal
Camera abstraction exists. No camera connected. No gimbal documented.

### 4.9 Contact Charging Dock
**NOT IN REPOSITORY.** Software detection only, no hardware.

### 4.10 Software Requirements
Python 3.11+, FastAPI, pymavlink, pydantic, React 18, Vite, onnxruntime (AI module).

### 4.11 Functional Requirements
*See API endpoints in file 06_MAVLINK_AND_COMPANION_COMPUTER.md.*

### 4.12 Non-Functional Requirements
Honest state reporting, degraded modes, no faked data, auto-reconnect.

### 4.13 Circuit and Communication Architecture
Serial MAVLink 115200 baud. No circuit diagrams in repository.

### 4.14 Summary
Software architecture complete. Hardware largely undocumented.

---

## Chapter 5 — Implementation

### 5.1 Introduction
*Implementation status per file 01_PROJECT_OVERVIEW.md.*

### 5.2 Mechanical Assembly
**NOT IN REPOSITORY.** No airframe docs.

### 5.3 Propulsion and Electrical Wiring
**NOT IN REPOSITORY.** No wiring docs.

### 5.4 ArduPilot Installation and Configuration
**NOT IN REPOSITORY.** Firmware already on FC; version unknown.

### 5.5 GPS and Mission Planning
GPS parsing implemented. Mission manager unit-tested against fake FC.

### 5.6 Telemetry Setup
Telemetry loop implemented and live-tested on COM9.

### 5.7 Companion Computer Setup
Pi setup documented (`scripts/install_pi.sh`, `docs/raspberry-pi-setup.md`). Not run on Pi.

### 5.8 MAVLink Communication
Implemented and live-verified on PC (COM9).

### 5.9 Camera Implementation
Camera abstraction exists. `enabled: false` in dev/prod. Not connected.

### 5.10 AI Implementation
AI module code complete. **No model weights.** No real inference performed.

### 5.11 Charging Dock Implementation
**NOT IN REPOSITORY.** Software detection only.

### 5.12 Software Implementation
Complete backend (FastAPI), frontend (React/Vite), tests (209 passing).

### 5.13 System Integration
Backend + frontend integrated via API/WebSocket. FC link integrated on PC.

### 5.14 Summary
Software integrated and tested. Hardware integration pending.

---

## Chapter 6 — Results and Discussion

### 6.1 Introduction
Results based on live PC testing and unit test suite.

### 6.2 Firmware Verification
FC identified as ArduPilot (autopilot=3), Copter (type=2). Firmware version unknown (not in repo).

### 6.3 Hardware Verification
FC on COM9 verified. No other hardware present.

### 6.4 Autonomous Navigation Results
Mission logic unit-tested. Not flight-tested (no GPS fix, not armed).

### 6.5 Simulation Results
SITL tests skipped (no simulator). Not performed.

### 6.6 GPS and Telemetry Results
GPS: no fix on bench (`gps_fix=0`). Telemetry streaming live on WebSocket.

### 6.7 Companion Computer Results
PC host verified. Pi not present.

### 6.8 Camera and AI Results
Camera not connected. AI module tested with mock engine only. No model weights.

### 6.9 Contact Charging Results
Software detection logic exists. No hardware. Not verifiable.

### 6.10 Overall System Evaluation
**Software: Complete and tested (209 tests passing). Hardware: Largely absent.**

### 6.11 Limitations
See file 10_SAFETY_AND_LIMITATIONS.md.

### 6.12 Discussion
The system provides honest degraded-state reporting, which is critical for safety. The FC link works on PC USB. Flight is blocked on bench due to missing GPS and battery.

### 6.13 Summary
Verified MAVLink link and mode switching. All other features require hardware.

---

## Chapter 7 — Conclusion and Future Scope

### 7.1 Conclusion
The companion computer software stack is complete and tested for MAVLink communication, telemetry, health, and mission planning. Live verification on PC with ArduPilot FC succeeded. Hardware integration (camera, GPS fix, battery, charging dock, AI model) remains for future work.

### 7.2 Project Contributions
- ArduPilot-aware mode encoding (honest for ArduPilot, not assuming PX4)
- Honest health evaluation (battery UNKNOWN, never fakes CRITICAL)
- Link liveness via any frame (not heartbeat-only, prevents flapping)
- Auto-reconnect on FC replug
- 209 passing tests

### 7.3 Limitations
No real flight, no camera, no trained AI model, no charging hardware, no Pi verification, documentation uses PX4 terminology for ArduPilot project.

### 7.4 Future Scope
- Connect camera and enable disease detection
- Train or obtain ONNX model
- Outdoor GPS test and arming
- Build contact charging hardware
- Deploy on Raspberry Pi
- SITL testing with ArduPilot simulator

---

## References (Verified from Repository)

1. **MAVLink Protocol** — https://mavlink.io/en/ (Referenced by `connection.py`, `commands.py`, `telemetry.py`)
2. **ArduPilot Documentation** — https://ardupilot.org/ (FC firmware; live probe confirms `autopilot=3`)
3. **pymavlink library** — https://github.com/pymavlink/pymavlink (Used in `src/drone/mavlink/`)
4. **FastAPI** — https://fastapi.tiangolo.com/ (Used in `src/drone/api/server.py`)
5. **Raspberry Pi Documentation** — https://www.raspberrypi.com/documentation/ (Companion computer, documented only)
6. **Pixhawk Hardware** — https://pixhawk.org/ (Flight controller hardware, compatible only)
7. **PlantVillage Dataset** — https://www.plantvillage.org/ (38-class disease dataset, referenced in `ai_disease_training/README.md`)
8. **ONNX Runtime** — https://onnxruntime.ai/ (AI inference backend, `onnx_engine.py`)
9. **React** — https://react.dev/ (Dashboard frontend, `dashboard/package.json`)
10. **Vite** — https://vitejs.dev/ (Dashboard build tool, `dashboard/vite.config.ts`)

*No references to Menisphere Technologies, GenKrishi, or AgroBase appear in the repository.*
