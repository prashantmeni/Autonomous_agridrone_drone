# 15_MISSING_INFORMATION_CHECKLIST.md

# Missing Information Checklist

**Rule applied:** Every item below is genuinely absent from the repository. None are assumed or invented.

---

## 1. Critical Missing Information (Blocks Academic Claims)

| # | Missing Item | Why Needed | Where Searched | Impact on Report |
|---|-------------|------------|----------------|------------------|
| 1 | ArduPilot firmware version | To state exact firmware running on FC | Repository root, `docs/`, `firmware/`, `.bin`, `.parm`, `.param` files | Cannot state firmware version |
| 2 | Pixhawk board revision | To identify exact flight controller hardware | `docs/hardware.md`, `docs/pixhawk-setup.md`, repo root | Cannot state board model/revision |
| 3 | Raspberry Pi hardware | To document companion computer | `docs/raspberry-pi-setup.md`, repo root | Pi documented but not physically present |
| 4 | Camera hardware | To document image acquisition | `config/*.yaml` (disabled), `perception/camera.py` | Connected on Raspberry Pi (field test verified) |
| 5 | Trained AI model (.onnx) | `cropguard.static-int8.onnx` (23.8 MB) | `ai_disease_detection/models/` | PRESENT - verified, inference tested on PC |
| 6 | Training dataset | To document model training | `ai_disease_training/config.yaml` (path doesn't exist) | No dataset in repo |
| 7 | Formal accuracy metrics (precision, recall, F1, confusion matrix) | To claim rigorous AI accuracy | `ai_disease_training/output/` (empty) | Field test results (88%, 82%) available but not formal metrics |
| 8 | Contact charging hardware | Project title feature | `docs/` (zero charging files), `perception/charging.py` (software only) | Contact charging NOT operational |
| 9 | Charging circuit diagrams | To document charging electronics | Repository root, `docs/` | No circuits exist |
| 10 | GPS fix data | To claim autonomous navigation | Live telemetry: `gps_fix=0`, `satellites=0` | Cannot fly autonomously on bench |
| 11 | Battery telemetry | To claim battery monitoring | Live telemetry: `battery_remaining_pct=-1` | USB bench power, no battery |
| 12 | Flight logs (.tlog, .bin) | To evidence real flight | `data/logs/` (JSONL only, no MAVLink logs) | No flight evidence |

---

## 2. Important Missing Information (Degrades Report Quality)

| # | Missing Item | Why Needed | Where Searched | Impact |
|---|-------------|------------|----------------|--------|
| 13 | ArduPilot parameter file (.param) | To document FC configuration | Repository root, `firmware/`, `config/` | Cannot document FC parameters |
| 14 | Sensor calibration data | To document sensor setup | Repository root, `docs/` | Cannot claim calibrated sensors |
| 15 | ESC/motor specifications | To document propulsion | `docs/hardware.md` (no specs) | Propulsion system undocumented |
| 16 | Airframe specifications | To document physical drone | Repository root | Airframe undocumented |
| 17 | Power distribution diagram | To document electrical system | `docs/` | No power docs |
| 18 | Charging efficiency measurements | To claim charging performance | `perception/charging.py` (inference only) | No measurements |
| 19 | Contact resistance data | To document charging contacts | Repository root | No contact data |
| 20 | Pi OS version/kernel | To document Pi environment | `docs/raspberry-pi-setup.md` (recommends Pi OS) | Not verified on actual Pi |
| 21 | Python package versions | To document dependencies | `pyproject.toml` (no exact pins) | Versions not pinned |

---

## 3. Documentation Inconsistencies (Must Be Corrected in Report)

| # | Document | Claim | Reality | Correction Needed |
|---|----------|-------|---------|-------------------|
| 22 | `README.md` | "PX4/Pixhawk flight controller" | FC is **ArduPilot** (`autopilot=3`) | Change to ArduPilot/Pixhawk-compatible |
| 23 | `docs/hardware.md` | "Pixhawk-compatible controller runs PX4" | FC runs ArduPilot | Change to ArduPilot |
| 24 | `docs/pixhawk-setup.md` | "Flash PX4 using QGroundControl" | FC is ArduPilot, not PX4 | Change to ArduPilot flashing (Mission Planner) |
| 25 | `simulation/sitl/start_sitl.sh` | "Start PX4 SITL (e.g. make px4_sitl gz_x500)" | Project uses ArduPilot; ArduPilot SITL not referenced | Add ArduPilot SITL (`sim_vehicle.py`) reference |
| 26 | `simulation/README.md` | "Run PX4 SITL (Gazebo)" | ArduPilot project | Change to ArduPilot SITL |
| 27 | Project title | "Contact-Based Charging" | No charging hardware in repo | Clarify that charging is software-only |

---

## 4. Items Present but Unverified

| # | Item | Present As | Verification Status |
|---|------|-----------|---------------------|
| 28 | Raspberry Pi | Documented in `docs/raspberry-pi-setup.md` | NOT physically present |
| 29 | Pixhawk FC | Documented as expected hardware | Physically present on COM9 (ArduPilot) |
| 30 | GPS | Documented as expected | Present on FC but no fix on bench |
| 31 | Camera | Documented as optional USB/CSI | Connected on Raspberry Pi (field test) |
| 32 | Obstacle sensors | Documented as configurable | NOT connected |
| 33 | SITL simulator | Referenced in scripts | NOT provided in repo |
| 34 | Trained AI model | `cropguard.static-int8.onnx` (23.8 MB) | PRESENT - verified, inference tested on PC |

---

## 5. How to Close Each Gap (For Student)

| # | Action Required |
|---|-----------------|
| 1-2 | Connect FC to Mission Planner/QGroundControl, read firmware version and board ID |
| 3 | Obtain Raspberry Pi 4/5, install project, connect Pixhawk to /dev/ttyACM0 |
| 4 | Connect USB/CSI camera, set `camera.enabled: true` |
| 5 | Train EfficientNetB0 on PlantVillage, export to ONNX, place at `models/disease_model.onnx` |
| 6 | Download PlantVillage dataset from Kaggle (`vipoooool/new-plant-diseases-dataset`) |
| 7 | Run `ai_disease_training/train.py` on GPU machine, then `evaluate.py` |
| 8-9 | Design and build contact charging dock with contacts, relay/MOSFET, charger circuit |
| 10-11 | Take drone outdoors with GPS sky view; connect actual battery |
| 12 | Connect telemetry radio or USB, record `.tlog` or `.bin` flight log |
| 13 | Use Mission Planner to read/save `.param` file from FC |
| 14-15 | Perform accelerometer, compass, gyro calibration; document ESC/motor specs |
| 16-21 | Document airframe, power system, charging measurements, Pi environment, pinned dependencies |

---

## 6. Statements That CANNOT Be Made in the Report

| # | Statement | Reason |
|---|-----------|--------|
| A | "Firmware version X.Y.Z is running" | Version not in repo, not probed |
| B | "Pixhawk X model is used" | Board revision unknown |
| C | "Raspberry Pi 4 is the companion computer" | Documented but not physically present/verified |
| D | "Camera captures crop images" | No camera connected |
| E | "Disease detection achieves X% accuracy" | No model, no evaluation |
| F | "Contact charging charges the battery" | No hardware, no measurements |
| G | "Autonomous flight was demonstrated" | No GPS fix, not armed, preflight blocks |
| H | "Precision landing was tested" | No camera, no marker, disabled |
| I | "Obstacle avoidance works in flight" | No sensors, disabled |
| J | "SITL simulation was run" | No SITL instance, tests skipped |
| K | "PX4 firmware is used" | Live FC is ArduPilot (`autopilot=3`) |

---

## 7. Statements That CAN Be Made (Evidence-Based)

| # | Statement | Evidence |
|---|-----------|----------|
| 1 | MAVLink link established with ArduPilot FC on PC USB (COM9) | Live: heartbeat received, port scan |
| 2 | Flight mode switching works for ArduPilot (HOLD→LOITER, etc.) | Live: FC heartbeat confirms each mode |
| 3 | Mode encoding distinguishes ArduPilot (plain) vs PX4 (packed) | Code: `commands.py` branches on `autopilot=3` |
| 4 | Health reporting is honest (battery UNKNOWN, never fakes CRITICAL) | Live: `/api/health` returns `battery: UNKNOWN` |
| 5 | Link liveness uses any frame (not heartbeat-only) | Code: `connection.py:last_rx` |
| 6 | Auto-reconnect works on FC replug | Live: observed reconnect after replug |
| 7 | 209 unit/integration tests pass | `pytest` result |
| 8 | Dashboard builds and typechecks | `npm run typecheck`, `npm run build` |
| 9 | GPS is not available on bench (`gps_fix=0`) | Live telemetry |
| 10 | Battery telemetry is unavailable on bench (`-1`) | Live telemetry |
