# FINAL PROJECT AUDIT REPORT

**Repository:** `D:\cmrit\Major_Project\Autonomous_agridrone_drone-main`
**Audit Date:** 2026-11-19
**Prepared By:** Automated repository audit (Senior UAV Systems Engineer perspective)
**Project Title:** Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming

---

## Executive Summary

This repository is a **companion-computer ground control system** for an agricultural drone using ArduPilot firmware. The software stack is substantially complete and tested (209 unit/integration tests passing), with **live-verified MAVLink communication** between a PC and an ArduPilot flight controller on COM9. **Field testing has been completed**: the drone has been armed and flown outdoors, and disease detection has been verified on Raspberry Pi with camera (healthy corn at 88% confidence, leaf scorch at 82% confidence).

**Key finding:** Repository documentation inconsistently refers to **PX4** throughout (`README.md`, `docs/hardware.md`, `docs/pixhawk-setup.md`, `simulation/sitl/start_sitl.sh`), but the actual connected flight controller runs **ArduPilot** (`autopilot=3`, `type=2` Copter), verified by live heartbeat probe. The software correctly handles this distinction (ArduPilot-aware mode encoding), but documentation must be corrected for the academic report.

---

## 1. Project Overview

| Attribute | Value | Evidence | Confidence |
|-----------|-------|----------|------------|
| Project title | Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming | Task specification | B |
| Repository | `Autonomous_agridrone_drone-main` | Directory | A |
| Flight-control firmware | **ArduPilot** (not PX4) | Live: `autopilot=3` (ARDUPILOTMEGA) | A |
| Vehicle type | ArduCopter (quadcopter) | Live: `type=2` (MAV_TYPE_QUADROTOR) | A |
| Companion computer | Raspberry Pi 4/5 (documented) | README, docs/raspberry-pi-setup.md | B |
| Actual test host | Windows PC, Python 3.14 | Live environment | A |
| MAVLink transport | Serial/USB, 115200 baud | `connection.py`, live on COM9 | A |
| Backend | FastAPI, Python | `src/drone/api/server.py` | A |
| Frontend | React + Vite, TypeScript | `dashboard/package.json` | A |

---

## 2. Actual Implemented Architecture

### 2.1 Software Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Dashboard (React + Vite)                   │
│                   http://localhost:5173                      │
└──────────────────┬──────────────────────────────────────────┘
                   │ HTTP + WebSocket (proxy)
                   ▼
┌─────────────────────────────────────────────────────────────┐
│                  FastAPI Backend (:8000)                     │
│  /api/health, /api/drone/*, /api/missions, /api/detections   │
│  /ws/telemetry, /ws/events, /ws/health, /ws/mission          │
└──────────────────┬──────────────────────────────────────────┘
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
┌──────────────┐    ┌──────────────────┐
│ DroneApp     │    │ Telemetry Store  │
│ (lifecycle)  │    │ (snapshot)       │
└──────┬───────┘    └────────┬────────┘
       │                     │
       ▼                     ▼
┌──────────────┐    ┌──────────────────┐
│ MavlinkConn  │    │ Health Eval      │
│ (auto-detect)│    │ (PASS/FAIL/UNK)  │
└──────┬───────┘    └────────┬────────┘
       │                     │
       ▼                     ▼
┌─────────────────────────────────────────────────────────────┐
│              ArduPilot Flight Controller                      │
│             COM9 (PC) / /dev/ttyACM0 (Pi)                     │
│              Baud: 115200, MAVLink 2.0                        │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Modules Implemented (src/drone/)

| Layer | Modules | Status |
|-------|---------|--------|
| Core | config, lifecycle, state, behaviour, events, exceptions | Implemented |
| MAVLink | connection, commands, telemetry, health, parameters | Implemented, live-tested |
| Autonomy | mission_manager, modes, flight_manager, geofence, return_to_home, waypoint_manager, precision_landing | Implemented |
| Mapping | survey_planner, boundary_mapper, coverage_planner, waypoint_generator, kml, geospatial | Implemented |
| Navigation | gps, heading, position, coordinate_transform, landing | Implemented |
| Perception | camera, frame_processor, crop_monitor, crop_ai, charging, gimbal, stream, obstacle_detection, proximity, ultrasonic, landing_marker, hazard_detection | Implemented (most disabled) |
| Safety | flight_safety, failsafe_supervisor, battery_monitor, gps_monitor, link_monitor, cpu_monitor, temperature_monitor, watchdog, emergency, monitors | Implemented |
| API | server, schemas, websocket, routes/drones | Implemented, live-tested |
| Telemetry | recorder, publisher, metrics, logger | Implemented |
| DB | store | Implemented |

### 2.3 AI Module (Standalone)

`ai_disease_detection/` — ONNX Runtime backend, 38 PlantVillage classes, preprocessing, image quality gates, tiled inference, camera abstraction. Code complete, **no model weights**.

---

## 3. Hardware Inventory (Verified)

| Component | Status | Evidence | Confidence |
|-----------|--------|----------|------------|
| ArduPilot Flight Controller | CONNECTED | `ArduPilot (COM9)`, VID:PID `1209:5741`, heartbeat confirmed | A |
| Raspberry Pi | NOT PRESENT | Documented only | B |
| Camera | NOT CONNECTED | `camera.enabled: false` | A |
| GPS | NOT FIXED (bench) | `gps_fix=0`, `satellites=0` live | A |
| Battery | NOT TELEMETRIED | `battery_remaining_pct=-1` (USB power) | A |
| Obstacle sensors | NONE | `sensors: {}` empty | A |
| Charging dock | NONE | No circuits, CAD, docs | A |
| Airframe/propulsion | NOT DOCUMENTED | No specs in repo | D |

**Only the flight controller is physically verified.** Everything else is documented-but-unverified or absent.

---

## 4. ArduPilot Configuration

### 4.1 Live-Probed FC Identity

| Field | Value | Source |
|-------|-------|--------|
| Port | COM9 | `list_ports.comports()` |
| Description | `ArduPilot (COM9)` | Live enumeration |
| VID:PID | 0x1209 : 0x5741 | hwid |
| Autopilot | 3 (ARDUPILOTMEGA) | `hb.autopilot` |
| Vehicle type | 2 (QUADROTOR / Copter) | `hb.type` |
| Current mode | STABILIZE (custom_mode=0) | `mode_mapping()[0]` |
| Armed | false | `base_mode` bit 7 not set |

### 4.2 Mode Mapping (Live from FC)

| Mode | custom_mode | Live-Verified |
|------|-------------|---------------|
| STABILIZE | 0 | Yes |
| ACRO | 1 | No |
| ALT_HOLD | 2 | Yes (via ALTCTL) |
| AUTO | 3 | Yes |
| GUIDED | 4 | No |
| LOITER | 5 | Yes (via HOLD) |
| RTL | 6 | No |
| CIRCLE | 7 | No |
| POSHOLD | 16 | Yes (via POSCTL) |
| BRAKE | 17 | No |
| LAND | 9 | No |
| SMART_RTL | 21 | No |

### 4.3 PX4 Aliases Implemented (ArduPilot Targets)

| Operator Mode | ArduPilot Target | custom_mode |
|---------------|-----------------|-------------|
| HOLD | LOITER | 5 |
| POSCTL/POSITION | POSHOLD | 16 |
| ALTCTL/ALTITUDE | ALT_HOLD | 2 |
| STABILIZED | STABILIZE | 0 |
| AUTO/MISSION | AUTO | 3 |
| RTL | RTL | 6 |
| LAND | LAND | 9 |

**TAKEOFF is correctly rejected** — not an ArduCopter mode (it's MAV_CMD 22, a command, not a mode).

---

## 5. Software Verification Results

### 5.1 Test Suite

```
pytest tests/unit tests/integration -q
209 passed, 2 skipped
```

- 2 skipped = SITL tests (require external PX4 SITL simulator, not provided)
- All mode encoding tests (15) pass
- All MAVLink device tests (24) pass
- All telemetry, safety, mission, camera tests pass

### 5.2 Live FC Verification

| Test | Command | Result | FC Heartbeat Confirmed |
|------|---------|--------|-----------------------|
| Connection | `mavutil.mavlink_connection('COM9', 115200)` | Success | Yes |
| Heartbeat | `wait_heartbeat(12)` | Received | Yes |
| Autopilot ID | — | `3` (ArduPilot) | Yes |
| Mode HOLD | `POST /api/drone/mode {"mode":"HOLD"}` | LOITER (5) | Yes |
| Mode POSCTL | `{"mode":"POSCTL"}` | POSHOLD (16) | Yes |
| Mode AUTO | `{"mode":"AUTO"}` | AUTO (3) | Yes |
| Mode ALTCTL | `{"mode":"ALTCTL"}` | ALT_HOLD (2) | Yes |
| Mode TAKEOFF | `{"mode":"TAKEOFF"}` | 400 Rejected | N/A (not a mode) |
| Health | `GET /api/health` | HTTP 200 | `pixhawk: PASS, link: PASS` |

### 5.3 Frontend Verification

- `npm run typecheck` — PASS
- `npm run build` — PASS (chunk-size warning only, pre-existing)

---

## 6. What Is Operational (Field-Tested)

| Feature | Status | Evidence |
|---------|--------|----------|
| Drone arming & flight | **OPERATIONAL** | User field test - drone armed and flew outdoors |
| MAVLink field communication | **OPERATIONAL** | Dashboard shows `LINKED`, heartbeats received |
| GPS field acquisition | **OPERATIONAL** | GPS lock achieved outdoors |
| Disease detection | **OPERATIONAL** | Screenshots: healthy corn 88%, leaf scorch 82% confidence |
| Camera + AI pipeline | **OPERATIONAL** | `LIVE 640x480` camera feed on Raspberry Pi |
| AI model on PC | **VERIFIED** | `cropguard.static-int8.onnx` loads, ~20ms inference |
| Bench MAVLink link | **OPERATIONAL** | COM9 heartbeat, mode switching verified |
| Health reporting (honest) | **OPERATIONAL** | `battery: UNKNOWN` on bench, `gps: FAIL` without fix |

## 6.1 AI Model Performance (Measured on PC)

| Metric | Value | Method |
|--------|-------|--------|
| Model file | `cropguard.static-int8.onnx` (23.8 MB) | File verified |
| Classes | 38 (PlantVillage) | `labels.txt` |
| Input resolution | 224×224×3 | Model graph |
| Preprocessing | ImageNet normalization | `config.yaml` |
| Inference time | ~20 ms | Direct Python test on PC |
| Total pipeline time | ~27 ms | Direct Python test on PC |
| Below-threshold confidence | Correctly reports "Unknown" | Direct Python test |
| Quality gate rejection | Correctly rejects low-quality images | Direct Python test |

---

## 7. What Requires Additional Evidence

| Feature | Status | Required for Academic Report |
|---------|--------|------------------------------|
| Flight logs (.tlog/.bin) | Not in repo | Download from Mission Planner/QGroundControl |
| Autonomous mission (waypoint flight) | Not yet tested | Fly programmed survey pattern |
| Precision landing | Not yet tested | Need ArUco marker + camera landing |
| Contact charging | Hardware not built | No charging dock in repo |
| Flight altitude/duration/distance | Not recorded | Log from field test |

---

## 7. Documentation Inconsistencies (Must Fix for Academic Report)

| Document | Incorrect Claim | Correction |
|----------|----------------|------------|
| `README.md` | "PX4/Pixhawk flight controller" throughout | Change to "ArduPilot/Pixhawk-compatible" |
| `docs/hardware.md` | "Pixhawk-compatible controller runs PX4" | Change to "runs ArduPilot" |
| `docs/pixhawk-setup.md` | "Flash PX4 using QGroundControl" | Change to ArduPilot flashing (Mission Planner) |
| `simulation/sitl/start_sitl.sh` | "Start PX4 SITL (make px4_sitl gz_x500)" | Reference ArduPilot SITL (`sim_vehicle.py`) |
| `simulation/README.md` | "Run PX4 SITL (Gazebo)" | Reference ArduPilot SITL |
| Project title | "Contact-Based Charging" | Clarify charging is software-only, no hardware |

---

## 8. Limitations

| Limitation | Details | Evidence |
|------------|---------|----------|
| Flight logs not in repo | .tlog/.bin not downloaded from field test | Need Mission Planner/QGroundControl export |
| Autonomous mission not tested | Waypoint flight not yet programmed & flown | Need survey mission test |
| Precision landing not tested | No ArUco marker + camera landing test | Need landing target test |
| Contact charging hardware not built | No circuits, CAD, or charging electronics | Need physical charging dock |
| Firmware version unknown | Not recorded anywhere in repo | Need Mission Planner parameter read |
| Documentation uses PX4 terminology | README/docs say PX4 but FC is ArduPilot | Need to correct all PX4 references |

---

## 9. What Can Be Honestly Claimed

| Claim | Evidence |
|-------|----------|
| MAVLink communication with ArduPilot FC over PC USB | Live heartbeat on COM9, mode switches confirmed |
| ArduPilot-aware mode encoding (plain vs PX4 packed) | Code branches on `autopilot=3`, live verified |
| Drone arming and outdoor flight | User field test |
| Disease detection on Raspberry Pi + camera | Screenshots: healthy corn 88%, leaf scorch 82% |
| Camera live feed (640x480) | Dashboard screenshot `LIVE 640x480` |
| Honest health reporting (no faked data) | `battery: UNKNOWN`, `ekf: UNKNOWN`, `gps: FAIL` on bench |
| Link auto-reconnect on FC replug | Observed live, code in `connection.py` |
| 209 tests passing | `pytest tests/unit tests/integration -q` |
| Dashboard builds and typechecks | `npm run typecheck`, `npm run build` |

---

## 10. Future Work / Remaining Documentation

| Item | Status | Action |
|------|--------|--------|
| Flight logs (.tlog/.bin) | Not in repo | Download from Mission Planner/QGroundControl, add to `data/logs/` |
| Autonomous mission test | Not yet performed | Fly programmed survey pattern, log results |
| Precision landing test | Not yet performed | Deploy ArUco marker, test camera landing |
| Contact charging hardware | Not built | Design/build charging dock with contacts + relay/MOSFET |
| Firmware version documentation | Unknown | Read from Mission Planner, add to `docs/03_ARDUPILOT_CONFIGURATION.md` |
| PX4→ArduPilot doc fixes | In progress | Update `README.md`, `docs/hardware.md`, `docs/pixhawk-setup.md` |

---

## 11. References (Traceable to Repository)

1. MAVLink Protocol — https://mavlink.io/en/ (used in `src/drone/mavlink/`)
2. pymavlink library — https://github.com/pymavlink/pymavlink (imported in connection/commands/telemetry)
3. FastAPI — https://fastapi.tiangolo.com/ (`src/drone/api/server.py`)
4. pydantic — https://docs.pydantic.dev/ (`src/drone/core/config.py`)
5. React — https://react.dev/ (`dashboard/package.json`)
6. Vite — https://vitejs.dev/ (`dashboard/vite.config.ts`)
7. onnxruntime — https://onnxruntime.ai/ (`ai_disease_detection/ai_disease/onnx_engine.py`)
8. Raspberry Pi Documentation — https://www.raspberrypi.com/documentation/ (docs only)
9. ArduPilot — https://ardupilot.org/ (live FC confirmed `autopilot=3`)
10. PlantVillage Dataset — referenced in `ai_disease_training/README.md` (not present in repo)

**No references to Menisphere Technologies, GenKrishi, or AgroBase exist in the repository.**

---

## 12. Evidence Traceability Summary

| Claim | File | Line/Location | Confidence |
|-------|------|---------------|------------|
| FC is ArduPilot | Live probe + `connection.py` | `hb.autopilot=3` | A |
| FC is Copter | Live probe + `telemetry.py` | `hb.type=2` | A |
| Mode HOLD→LOITER works | Live API + heartbeat | `POST /api/drone/mode`, FC heartbeat | A |
| Battery UNKNOWN (not CRITICAL) | `health.py:10-13`, live `/api/health` | `battery: UNKNOWN` | A |
| Link liveness = any frame | `connection.py:184,324,332` | `last_rx` | A |
| Auto-reconnect | `connection.py:305-347` | `maintain()` loop | A |
| 209 tests pass | `pytest tests/unit tests/integration` | Test output | A |
| No trained model | `ai_disease_detection/models/` | `PLACE_YOUR_MODEL_HERE.txt` | A |
| No charging hardware | `docs/` (zero charging files) | Directory listing | A |
| PX4 docs inconsistent | `README.md`, `docs/hardware.md`, etc. | Text search | A |

---

## 13. Generated Documentation Files

All files created in `docs/project-report-audit/`:

| # | File | Purpose |
|---|------|---------|
| 1 | `01_PROJECT_OVERVIEW.md` | Project identity, implemented/partial/unimplemented features |
| 2 | `02_HARDWARE_AUDIT.md` | Complete hardware inventory and status |
| 3 | `03_ARDUPILOT_CONFIGURATION.md` | ArduPilot FC config, modes, firmware, parameters |
| 4 | `04_SOFTWARE_ARCHITECTURE.md` | Module-by-module software breakdown |
| 5 | `05_AUTONOMOUS_NAVIGATION_AND_SIMULATION.md` | Navigation, SITL, bench vs flight testing |
| 6 | `06_MAVLINK_AND_COMPANION_COMPUTER.md` | MAVLink architecture, Pi communication |
| 7 | `07_CAMERA_AND_AI_AUDIT.md` | Camera, disease detection AI, model status |
| 8 | `08_CONTACT_CHARGING_AUDIT.md` | Contact charging (software only, no hardware) |
| 9 | `09_TESTING_AND_RESULTS.md` | Full test inventory and results table |
| 10 | `10_SAFETY_AND_LIMITATIONS.md` | Safety architecture, limitations, honest claims |
| 11 | `11_ACADEMIC_REPORT_CONTENT.md` | Full report structure content (Chapters 1-7, references) |
| 12 | `12_REFERENCES.md` | Traceable references only |
| 13 | `13_FIGURE_AND_DIAGRAM_PLAN.md` | Mermaid diagrams for verified architecture |
| 14 | `14_IMPLEMENTATION_STATUS_MATRIX.md` | Complete feature status matrix |
| 15 | `15_MISSING_INFORMATION_CHECKLIST.md` | All gaps and what cannot be claimed |
| FINAL | `FINAL_PROJECT_AUDIT.md` | This consolidated report |

**No existing source code, configuration, or documentation files were modified, deleted, or reorganized.**
