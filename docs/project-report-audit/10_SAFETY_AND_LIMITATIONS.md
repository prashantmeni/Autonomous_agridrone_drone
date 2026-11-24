# 10_SAFETY_AND_LIMITATIONS.md

# Safety and Limitations Audit

**Confidence Classification:**
- A = Directly verified from executable code or test evidence
- B = Supported by configuration or project documentation
- C = Inferred from implementation structure
- D = Planned or not implemented

---

## 1. Safety Architecture

### 1.1 Safety Hierarchy (Documented)

| Priority | Source | Responsibility | Evidence | Confidence |
|----------|--------|----------------|----------|------------|
| 1 | Flight controller (ArduPilot/PX4) | Real flight safety, stabilization, failsafes | `docs/safety.md:14`, `docs/architecture.md:55` | B |
| 2 | Companion computer (Pi app) | Mission and health rules | `docs/safety.md:15` | B |
| 3 | Dashboard/UI | Monitoring and control surface | `docs/safety.md:16` | B |

**Safety rule:** `FC safety > Pi autonomy > UI state` — documented in `docs/safety.md` and `docs/architecture.md`.

---

## 2. Configured Safety Features

| Feature | Configuration | Source | Value | Status | Confidence |
|---------|--------------|--------|-------|--------|------------|
| GPS required | `safety.gps_required` | `config/default.yaml` | `true` (dev/prod), `false` (sim) | Configured | B |
| Min satellites | `safety.min_satellites` | `config/default.yaml` | `8` | Configured | B |
| Max HDOP | `safety.max_hdop` | `config/default.yaml` | `1.5` | Configured | B |
| Min battery % | `safety.minimum_battery_percent` | `config/default.yaml` | `25` | Configured | B |
| Critical battery % | `safety.critical_battery_percent` | `config/default.yaml` | `15` | Configured | B |
| RTL battery % | `safety.rtl_battery_percent` | `config.py` | `25` | Configured | B |
| Land battery % | `safety.land_battery_percent` | `config.py` | `15` | Configured | B |
| Geofence required | `safety.geofence_required` | `config.py` | `false` | Configured | B |
| Geofence margin | `safety.geofence_margin_m` | `config/default.yaml` | `5.0 m` | Configured | B |
| Link timeout | `mavlink.heartbeat_timeout_s` | `config/default.yaml` | `5.0 s` | Configured | B |
| Reconnect delay | `mavlink.reconnect_delay_s` | `config/default.yaml` | `2.0 s` | Configured | B |
| Startup timeout | `mavlink.startup_timeout_s` | `config.py` | `15.0 s` | Configured | B |
| Max altitude | `mission.max_altitude_m` | `config/default.yaml` | `30.0 m` | Configured | B |
| Max speed | `mission.max_speed_mps` | `config/default.yaml` | `8.0 m/s` | Configured | B |
| Default takeoff alt | `mission.default_takeoff_alt_m` | `config/default.yaml` | `15.0 m` | Configured | B |
| Obstacle warning | `obstacle_avoidance.warning_distance_m` | `config/default.yaml` | `5.0 m` | Configured (disabled) | B |
| Obstacle critical | `obstacle_avoidance.critical_distance_m` | `config/default.yaml` | `2.0 m` | Configured (disabled) | B |
| Obstacle emergency | `obstacle_avoidance.emergency_distance_m` | `config/default.yaml` | `1.0 m` | Configured (disabled) | B |

---

## 3. Implemented Safety Mechanisms

### 3.1 Failsafe Supervisor (`src/drone/safety/failsafe_supervisor.py`)

| Function | Behavior | Status | Evidence | Confidence |
|----------|----------|--------|----------|------------|
| Low-battery RTL | Trigger RTL when battery < `rtl_battery_percent` (25%) | Implemented | `failsafe_supervisor.py:105-110` | B |
| Low-battery LAND | Trigger LAND when battery < `land_battery_percent` (15%) | Implemented | `failsafe_supervisor.py:108-110` | B |
| Streak-based triggering | Requires N consecutive ticks before acting | Implemented | `failsafe_supervisor.py:_streak()` | B |
| Health reporting | Broadcasts failsafe status over WebSocket | Implemented | `failsafe_supervisor.py:_report()` | B |

### 3.2 Flight Safety (`src/drone/safety/flight_safety.py`)

| Function | Behavior | Status | Evidence | Confidence |
|----------|----------|--------|----------|------------|
| Preflight check | `if not snap.connected: actions.append("WAIT_RECONNECT")` | Implemented | `flight_safety.py:10` | B |
| Health gating | Blocks arming/mission when unhealthy | Implemented | `flight_safety.py` | B |

### 3.3 Link Monitoring

| Mechanism | Behavior | Status | Evidence | Confidence |
|-----------|----------|--------|----------|------------|
| `last_rx` liveness | Any frame updates `last_rx`; link lost after 5s silence | Implemented | `connection.py:184,324,332` | A |
| Startup timeout | Drop port if no heartbeat in 15s | Implemented | `connection.py:336-343` | A |
| Auto re-resolve | Re-scan ports on reconnect | Implemented | `connection.py:resolve_device()` | A |
| Connected flag sync | `tstore.snap.connected = conn.connected` every tick | Implemented | `lifecycle.py:82` | A |

### 3.4 Health Evaluation (`src/drone/mavlink/health.py`)

| Check | Condition | Honest Behavior | Evidence | Confidence |
|-------|-----------|-----------------|----------|------------|
| Pixhawk | `snap.connected` | PASS/FAIL | `health.py:7` | A |
| GPS | `fix >= 3` AND `satellites >= 8` | PASS/FAIL/WARN | `health.py:8-9` | A |
| Battery | `pct < 0` → UNKNOWN | Never fakes CRITICAL | `health.py:10-13` | A |
| EKF | Not yet parsed | UNKNOWN | `health.py:17` | A |
| Link | `updated_at < 5s` | PASS/FAIL | `health.py:18` | A |
| RC | `rc_status()` | PASS/WARN/UNKNOWN | `health.py:19-25` | A |
| Pi CPU | `< 90%` | PASS/FAIL | `health.py:26` | B |
| Pi temp | `< 75°C` | PASS/FAIL | `health.py:27` | B |
| Pi disk | `> 10% free` | PASS/FAIL | `health.py:28` | B |

---

## 4. Tested Safety Features (Live Verification)

| Safety Feature | Live Test Result | Evidence | Confidence |
|----------------|------------------|----------|------------|
| MAVLink link detection | `link: PASS` when heartbeat present | `/api/health` live | A |
| Link loss detection | `link: FAIL` after 5s silence | `connection.py` logic, tested in unit tests | A |
| Battery UNKNOWN (not CRITICAL) | `battery: UNKNOWN` on bench USB power | `/api/health` live | A |
| GPS fail blocks preflight | `gps: FAIL`, status DEGRADED | `/api/health` live | A |
| Mode rejection (TAKEOFF) | 400: ArduCopter has no TAKEOFF mode | Live `/api/drone/mode` | A |
| Armed state | `armed: false` on bench | Live telemetry | A |
| FSM state | `DISARMED` | `/api/health` live | A |

---

## 5. Safety Features NOT Tested

| Safety Feature | Reason Not Tested | Evidence |
|---------------|-------------------|----------|
| Low-battery RTL | Battery UNKNOWN on bench, can't trigger | `health.py` logic only |
| Low-battery LAND | Same | `health.py` logic only |
| Geofence enforcement | `geofence_required: false`, no boundary | `config.py` |
| RC loss handling | `rc: UNKNOWN` (no RC stream on bench) | Live health |
| EKF-based navigation hold | `ekf: UNKNOWN` (no ESTIMATOR_STATUS yet) | Live telemetry |
| Obstacle avoidance braking | `obstacle_avoidance.enabled: false` | Config |
| Emergency disarm | Not triggered on bench | `safety/emergency.py` exists |
| Watchdog restart | Not tested | `safety/watchdog.py` exists |
| Camera failsafe | Camera disabled | `camera.enabled: false` |

---

## 6. Limitations

### 5.1 Hardware Limitations

| Limitation | Impact | Evidence | Confidence |
|------------|--------|----------|------------|
| No GPS fix on bench | Preflight blocks arming; no autonomous navigation | Live: `gps_fix=0`, `satellites=0` | A |
| No battery telemetry | `battery: UNKNOWN`; cannot test low-battery failsafe | Live: `battery_remaining_pct=-1` | A |
| No camera | Disease detection and precision landing unavailable | `camera.enabled: false` | A |
| No obstacle sensors | Obstacle avoidance disabled | `obstacle_avoidance.enabled: false` | A |
| No Raspberry Pi | Pi↔Pixhawk communication not verified | No Pi in repository | A |
| No charging hardware | Contact charging not operational | No circuits/CAD found | A |
| No trained AI model | Disease detection cannot run | `models/` empty | A |
| No flight logs | No evidence of real flight | No `.tlog`, `.bin` files | A |

### 5.2 Software Limitations

| Limitation | Impact | Evidence | Confidence |
|------------|--------|----------|------------|
| SITL not provided | Cannot test autonomous mission in simulation | `test_sitl.py` skips | A |
| PX4 terminology in docs | Documentation inconsistent with ArduPilot FC | `README.md`, `docs/pixhawk-setup.md` | A |
| No ArduPilot SITL reference | Only PX4 SITL (`make px4_sitl`) referenced | `simulation/sitl/start_sitl.sh` | A |
| No parameter files | Cannot verify ArduPilot parameter configuration | No `.param`, `.parm` files | A |
| No calibration data | Cannot verify sensor calibration | No cal files | A |
| Disease detection not operational | No model, no camera | `output/README.txt` empty | A |
| Contact charging not operational | No hardware | No charging docs/circuits | A |

### 5.3 Documentation Limitations

| Issue | Location | Impact | Confidence |
|-------|----------|--------|------------|
| PX4 mentioned instead of ArduPilot | `README.md`, `docs/hardware.md`, `docs/pixhawk-setup.md` | Misleading for ArduPilot developers | A |
| No charging documentation | `docs/` directory | Cannot document contact charging feature | A |
| No ArduPilot SITL docs | `simulation/README.md` | Only PX4 SITL referenced | A |
| Third-party AI accuracy claims | `ai_disease_training/README.md` | Not independently verified | B |

---

## 6. What Cannot Be Claimed (Evidence-Based)

| Claim | Status | Reason |
|-------|--------|--------|
| "Autonomous flight" | NOT CLAIMED | No GPS fix, not armed, preflight blocks |
| "Precision landing" | NOT CLAIMED | No camera, no marker, disabled in config |
| "Contact charging" | NOT CLAIMED | No hardware, no circuits |
| "Disease detection working" | NOT CLAIMED | No model, no camera input |
| "Obstacle avoidance working" | NOT CLAIMED | No sensors, disabled in config |
| "99.1% AI accuracy" | NOT CLAIMED BY THIS PROJECT | Third-party claim, not independently verified |
| "Real flight tested" | NOT CLAIMED | No flight logs, no arming |

---

## 7. What CAN Be Claimed (Evidence-Based)

| Claim | Evidence | Confidence |
|-------|----------|------------|
| MAVLink communication with ArduPilot FC on PC USB | Live: heartbeat on COM9, mode switches confirmed | A |
| ArduPilot mode encoding (HOLD→LOITER, etc.) | Live: FC heartbeat confirms each mode change | A |
| Honest health reporting (UNKNOWN, not faked) | Live: `battery: UNKNOWN`, `ekf: UNKNOWN` | A |
| 209 unit/integration tests pass | `pytest` result | A |
| Dashboard builds and typechecks | `npm run typecheck` + `npm run build` | A |
| Link auto-reconnect on replug | `connection.py` logic, observed live | A |
| Battery UNKNOWN prevents false CRITICAL | `health.py:10-13`, live verified | A |

---

## 8. Future Safety Work Required

| Item | Required Before Flight |
|------|----------------------|
| GPS fix verification | Outdoor test with sky view |
| Battery monitoring | Connect actual battery with voltage/current sensors |
| Preflight pass | All required checks PASS |
| RC calibration | Verify RC receiver |
| ESC/motor test | Bench motor spin test (with props OFF) |
| Arming test | Verify prearm checks pass |
| Hover test | Tethered hover in controlled area |
| Autonomous mission | Waypoint flight with safety pilot |
| RTL test | Verify RTL from altitude |
| Failsafe test | Verify low-battery RTL/LAND triggers |
