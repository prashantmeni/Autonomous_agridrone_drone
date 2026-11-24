# 01_PROJECT_OVERVIEW.md

# Project Overview — Audit Extract

**Project Title:** Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming

**Repository:** `D:\cmrit\Major_Project\Autonomous_agridrone_drone-main`

**Nature:** Independent college major project (VTU-style). Not a commercial product.

**Confidence Classification:**
- A = Directly verified from executable code or test evidence
- B = Supported by configuration or project documentation
- C = Inferred from implementation structure
- D = Planned or not implemented

---

## 1. Project Identity

| Attribute | Value | Source | Confidence |
|-----------|-------|--------|------------|
| Project title | Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming | Task specification / README | B |
| Flight-control firmware | **ArduPilot** (not PX4) | Live FC heartbeat: `autopilot=3` (MAV_AUTOPILOT_ARDUPILOTMEGA), `type=2` (Copter) | A |
| Vehicle type | ArduCopter (quadcopter) | Live heartbeat probe: `hb.type=2`, `mode_mapping()` returns Copter table | A |
| Companion computer | Raspberry Pi 4 or 5 (assumed, not verified physically) | README.md, docs/raspberry-pi-setup.md | B |
| Flight controller | Pixhawk-compatible (assumed) | README.md, docs/hardware.md | B |
| MAVLink transport | Serial over USB (PC: COM port; Pi: `/dev/ttyACM0`) | `connection.py`, config files, live test on COM9 | A |
| Dashboard | Vite + React (TypeScript) | `dashboard/package.json`, `dashboard/src/` | A |
| Backend | FastAPI (Python) | `src/drone/api/server.py` | A |
| Language | Python 3.14 (host), TypeScript (dashboard) | `pyproject.toml`, live environment | A |

---

## 2. What Has Been Implemented (Evidence-Based)

### 2.1 MAVLink Communication (A — Verified)
- `src/drone/mavlink/connection.py`: Auto-detects flight controller by USB identity (product string first, then VID:PID). Supports `auto`, explicit `COM<n>`, `/dev/ttyACM0`, and `udp:<host>:<port>`.
- `src/drone/mavlink/commands.py`: `set_mode`, `arm`, `disarm`, `takeoff`, `rtl`, `land`, `goto`, `wait_for` (command-ACK race-safe).
- `src/drone/mavlink/telemetry.py`: Parses HEARTBEAT, SYS_STATUS, GLOBAL_POSITION_INT, VFR_HUD, GPS_RAW_INT, ATTITUDE, ESTIMATOR_STATUS, RC_CHANNELS.
- `src/drone/mavlink/health.py`: Honest health evaluation (battery UNKNOWN when < 0, never fakes CRITICAL).
- Live test: FC connected on COM9, heartbeat confirmed, mode switches verified against FC heartbeat (`HOLD→LOITER`, `POSCTL→POSHOLD`, `AUTO→AUTO`, `ALTCTL→ALT_HOLD`).

### 2.2 ArduPilot Mode Encoding (A — Verified)
- `commands.py` branches on `conn.autopilot` from heartbeat: ArduPilot (3) → plain `custom_mode` from `mode_mapping()`; PX4 (12) → packed 32-bit main/sub.
- Aliases: `HOLD→LOITER`, `POSCTL→POSHOLD`, `ALTCTL→ALT_HOLD`, `STABILIZED→STABILIZE`, `MISSION→AUTO`.
- 15 unit tests in `tests/unit/test_mode_encoding.py` all pass.
- Live verification: `POST /api/drone/mode {"mode":"HOLD"}` → FC heartbeat reports `LOITER`.

### 2.3 Telemetry & Health (A — Verified)
- `TelemetryStore` snapshot with `connected`, `armed`, `mode`, `lat`, `lon`, `alt`, `battery_voltage_v`, `battery_current_a`, `battery_remaining_pct`, `gps_fix`, `satellites`, `hdop`, attitude, EKF flags.
- Health endpoint `/api/health` returns `status: DEGRADED/FAULT/READY` based on real checks.
- Live: `pixhawk: PASS`, `link: PASS`, `battery: UNKNOWN` (honest bench state, no battery telemetry on USB power).

### 2.4 Dashboard (A — Verified)
- Vite + React app at `dashboard/`. Pages: LiveView, FlightHealth, MissionPlanner, PlantHealth, Logs.
- `npm run typecheck` and `npm run build` both pass.
- Mode chips updated to match ArduPilot spellings (`STABILIZE`, `LOITER`, `ALT_HOLD`, `POSHOLD`).

### 2.5 Disease Detection AI — Model Code Ready, Deployment Weights Verified (A — Verified)
- `ai_disease_detection/` standalone module: ONNX Runtime backend, 38 PlantVillage classes, preprocessing (`divide_255` / `imagenet` / `none`), image quality gates, tiled inference.
- `src/drone/perception/crop_ai.py`: Bridge from backend config to AI module.
- `src/drone/perception/crop_monitor.py`: In-flight monitor classifies live frames every `inference_interval_s`.
- `POST /api/disease/analyze`, `GET /api/disease/model` endpoints exist.
- Deployment model `ai_disease_detection/models/cropguard.static-int8.onnx` is present locally (23.8 MB, gitignored) and verified: 38 classes, input `3×224×224`, ~15.6 ms inference on this PC.
- The self-trained `output/disease_model.onnx` is still absent; `output/README.txt` says no training run has been performed.
- Default deployment references `cropguard.static-int8.onnx` from Hugging Face `AbhiCommits/cropguard-models` (third-party, not committed).
- Tests pass; mock-engine tests prove plumbing, while the present ONNX file proves real inference loads and runs.

### 2.6 Autonomous Navigation (B — Implemented, Not Flight-Tested)
- `autonomy/mission_manager.py`: Mission upload, AUTO hand-off, progress tracking.
- `autonomy/modes.py`: `_MODE_PLAN` maps SURVEY→AUTO, MONITOR→HOLD, RTL→RTL.
- `autonomy/geofence.py`, `autonomy/return_to_home.py`, `autonomy/waypoint_manager.py`, `autonomy/precision_landing.py`.
- `mapping/survey_planner.py`, `mapping/boundary_mapper.py`, `mapping/coverage_planner.py`, `mapping/waypoint_generator.py`.
- **Not flight-tested.** FC on bench reports `gps_fix=0`, `satellites=0`, `ekf: UNKNOWN` — preflight correctly blocks arming.

### 2.7 Contact-Based Charging (C — Software Logic Only, No Hardware)
- `src/drone/perception/charging.py`: `WirelessChargingStation` class. Detects charging from sustained battery-voltage rise while docked (disarmed, alt < 0.25m, FSM LANDED/DISARMED).
- **No circuit diagrams, CAD drawings, relay/MOSFET code, or hardware integration found.**
- `docs/` contains NO charging documentation.
- Charging detection is pure software inference from `SYS_STATUS` battery voltage — no physical charging circuit exists in repo.

### 2.8 Testing (A — Verified)
- 209 passed, 2 skipped (`pytest tests/unit tests/integration -q`).
- 2 skipped = SITL tests (require PX4 SITL simulator).
- ruff: clean on all added code; 9 pre-existing findings in untouched files (CI does not run ruff).

---

## 3. What Is Partially Implemented

| Feature | Implementation State | Evidence | Confidence |
|---------|---------------------|----------|------------|
| Disease detection | AI module code complete; **no model weights**; inference endpoint exists but returns `MODEL_NOT_FOUND` | `ai_disease_detection/models/PLACE_YOUR_MODEL_HERE.txt`; `output/README.txt` empty | B |
| Contact charging | Software detection logic only; no hardware/circuits | `charging.py`; no docs/circuits in repo | C |
| Precision landing | Config exists (`landing_marker.py`, `precision_landing.py`); `enabled: false` in dev/prod | `config/*.yaml`; `docs/precision-landing.md` | B |
| Obstacle avoidance | Config + supervisor exist; `enabled: false`; no sensors | `config/*.yaml`; `perception/avoidance.py`; `docs/obstacle-avoidance.md` | B |
| Camera | Abstraction exists; `enabled: false` in dev/prod; no camera verified | `perception/camera.py`; config | B |

---

## 4. What Is Configured But Not Tested

| Item | Configuration | Test Status | Evidence |
|------|--------------|-------------|----------|
| SITL UDP | `config/simulation.yaml`: `udp:127.0.0.1:14540` | `test_sitl.py` skips (requires PX4 SITL) | `tests/simulation/test_sitl.py` |
| Precision landing | `enabled: true` in simulation only | Not tested on hardware | `config/simulation.yaml` |
| Disease detection | `enabled: true` in production only | No model, no camera | `config/production.yaml` |
| Camera on Pi | `type: picamera2` in production | Not verified (no Pi in repo) | `config/production.yaml` |

---

## 5. What Is Only Simulated

- **PX4 SITL**: `simulation/sitl/start_sitl.sh` — "Start PX4 SITL first (e.g. `make px4_sitl gz_x500`)". No Gazebo worlds, no vehicle models, no `.world` files in repo. SITL is **referenced but not provided**.
- All simulation test assertions are against fake FC masters, not a real simulator.

---

## 6. What Is Planned But Not Implemented

| Feature | Status | Evidence |
|---------|--------|----------|
| Trained disease model | `disease_model.onnx` absent; `PLACE_YOUR_MODEL_HERE.txt` placeholder | `ai_disease_detection/models/`, `output/README.txt` |
| Camera hardware integration | `camera.enabled: false` in dev/prod; no `/dev/video0` tested | config files |
| Obstacle sensors | `obstacle_avoidance.enabled: false`; empty `sensors` map | `config.py` ObstacleConfig |
| Contact charging hardware | No circuits, CAD, relay code | `docs/` has no charging docs; `charging.py` is software-only |
| Real flight | Not attempted; bench blocks arming (no GPS, no EKF) | Live health: `gps: FAIL`, `ekf: UNKNOWN` |

---

## 7. Hardware Actually Integrated

| Component | Status | Evidence | Confidence |
|-----------|--------|----------|------------|
| Pixhawk/ArduPilot FC | Connected on COM9 (PC), VID:PID `1209:5741` | Live port scan, heartbeat confirmed | A |
| Raspberry Pi | Documented only; not in repo | README, docs/raspberry-pi-setup.md | B |
| GPS | Not verified on bench | `gps_fix=0`, `satellites=0` live | A |
| Camera | Not connected | `camera.enabled: false` | A |
| Obstacle sensors | None | `sensors: {}` default | A |
| Charging dock | None | No circuits/CAD found | A |

---

## 8. Software Actually Operational

| Component | Status | Evidence |
|-----------|--------|----------|
| FastAPI backend | Running on :8000 | Live `curl /api/health` = 200 |
| Vite dashboard | Running on :5173 | `npm run build` passes; proxy to :8000 |
| MAVLink link | Active on COM9 | Live heartbeat, mode switches verified |
| Telemetry loop | Streaming | Live WebSocket: `connected=true`, `mode=STABILIZE` |
| 209 unit/integration tests | All pass | `pytest tests/unit tests/integration -q` |

---

## 9. Test Evidence Summary

| Test Category | Count | Result | Evidence |
|--------------|-------|--------|----------|
| Unit tests | ~200 | PASS | `pytest tests/unit` |
| Integration tests | ~9 | PASS | `pytest tests/integration` |
| SITL tests | 1 | SKIPPED | `tests/simulation/test_sitl.py` |
| Live FC mode switching | 5 modes | PASS | Live `/api/drone/mode` + heartbeat confirm |
| `npm run typecheck` | — | PASS | Dashboard `tsc --noEmit` |
| `npm run build` | — | PASS | Dashboard `vite build` |

---

## 10. Known Inconsistencies (Documentation vs. Reality)

1. **README says "PX4/Pixhawk" everywhere** but the actual connected FC is **ArduPilot** (autopilot=3, Copter). Docs `pixhawk-setup.md` says "Flash PX4 using QGroundControl" — incorrect for this project's actual FC.
2. **`docs/hardware.md`** lists "Pixhawk-compatible controller runs PX4" — the live FC runs ArduPilot.
3. **`simulation/sitl/start_sitl.sh`** references PX4 SITL (`make px4_sitl gz_x500`) — but the repo's FC is ArduPilot; ArduPilot SITL (`sim_vehicle.py`) is not referenced.
4. **Contact-based charging** is in the project title but **zero hardware documentation exists** in `docs/` or anywhere in the repo.
5. **Disease detection** references `cropguard.static-int8.onnx` from Hugging Face as default deployment — the file is present locally but not committed (`*.onnx` is gitignored); `models/` also contains `labels.txt`.
