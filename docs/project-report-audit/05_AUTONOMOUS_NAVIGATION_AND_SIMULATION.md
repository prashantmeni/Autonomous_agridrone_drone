# 05_AUTONOMOUS_NAVIGATION_AND_SIMULATION.md

# Autonomous Navigation and Simulation Audit

**Confidence Classification:**
- A = Directly verified from executable code or test evidence
- B = Supported by configuration or project documentation
- C = Inferred from implementation structure
- D = Planned or not implemented

---

## 1. Autonomous Navigation Implementation

### 1.1 Mission Planning System

| Component | File | Purpose | Status | Evidence | Confidence |
|-----------|------|---------|--------|----------|------------|
| Mission manager | `autonomy/mission_manager.py` | Mission lifecycle: upload, start, abort, progress | Implemented | Unit-tested against fake FC | B |
| Waypoint manager | `autonomy/waypoint_manager.py` | Waypoint sequencing | Implemented | Code present | C |
| Return to home | `autonomy/return_to_home.py` | RTL logic | Implemented | Code present | C |
| Geofence | `autonomy/geofence.py` | Boundary enforcement | Implemented | Code present | C |
| Flight manager | `autonomy/flight_manager.py` | Flight phase management | Implemented | Code present | B |
| Survey planner | `mapping/survey_planner.py` | Coverage survey generation | Implemented | Code present | B |
| Boundary mapper | `mapping/boundary_mapper.py` | Field boundary handling | Implemented | Code present | B |
| Coverage planner | `mapping/coverage_planner.py` | Coverage path planning | Implemented | Code present | C |
| Waypoint generator | `mapping/waypoint_generator.py` | Waypoint generation | Implemented | Code present | C |

### 1.2 Mission Constraints (from `config/default.yaml`)

| Parameter | Value | Purpose | Tested |
|-----------|-------|---------|--------|
| `max_altitude_m` | `30.0` | Maximum flight altitude | Not flight-tested |
| `max_speed_mps` | `8.0` | Maximum speed | Not flight-tested |
| `default_takeoff_alt_m` | `15.0` | Default takeoff altitude | Not flight-tested |

### 1.3 Mode-to-Mission Mapping (`autonomy/modes.py`)

| Farm Mode | PX4/ArduPilot Target | Needs Airborne | FSM State |
|-----------|---------------------|----------------|-----------|
| SURVEY | AUTO | Yes | SURVEY |
| MAPPING | AUTO | Yes | SURVEY |
| MONITOR | HOLD | Yes | MISSION |
| RTL | RTL | Yes | RETURN_HOME |

### 1.4 Mission API Endpoints

| Endpoint | Method | Status | Evidence |
|----------|--------|--------|----------|
| `GET /api/missions` | GET | Implemented | `server.py` |
| `POST /api/missions` | POST | Implemented | `server.py` |
| `GET /api/missions/{mid}` | GET | Implemented | `server.py` |
| `POST /api/missions/{mid}/start` | POST | Implemented | `server.py` |
| `POST /api/missions/{mid}/abort` | POST | Implemented | `server.py` |
| `POST /api/boundaries` | POST | Implemented | `server.py` |
| `POST /api/boundaries/import-kml` | POST | Implemented | `server.py` |
| `POST /api/survey/generate` | POST | Implemented | `server.py` |

### 1.5 Sample Mission Data

File: `data/missions/example.yaml`
```yaml
mission:
  name: field_survey_001
  takeoff: {altitude_m: 20}
  waypoints:
    - {lat: 12.0, lon: 77.0, alt: 20}
    - {lat: 12.001, lon: 77.001, alt: 20}
  survey: {altitude_m: 20, overlap: 0.70, speed_mps: 5}
  return_to_home: true
  landing: {precision: false}
```

File: `data/boundaries/example.geojson` — Present (GeoJSON field boundary).

---

## 2. Simulation

### 2.1 SITL Configuration

| Item | Value | Source | Confidence |
|------|-------|--------|------------|
| SITL script | `simulation/sitl/start_sitl.sh` | Shell script | B |
| SITL command | `make px4_sitl gz_x500` (PX4, then Python app) | `start_sitl.sh:4` | B |
| SITL connection | `udp:127.0.0.1:14540` | `config/simulation.yaml` | A |
| SITL telemetry rate | `10 Hz` | `config/simulation.yaml` | A |
| SITL precision landing | `enabled: true` | `config/simulation.yaml` | A |
| SITL GPS required | `false` | `config/simulation.yaml` | A |
| SITL min battery | `20%` | `config/simulation.yaml` | A |

### 2.2 Critical Simulation Finding

**The SITL script references PX4, but this project's actual flight controller runs ArduPilot.**

- `simulation/sitl/start_sitl.sh:4`: `echo "Start PX4 SITL first (e.g. make px4_sitl gz_x500), then:"`
- `simulation/README.md`: "Run PX4 SITL (Gazebo) then: python -m drone.main --config config/simulation.yaml"

**No ArduPilot SITL (`sim_vehicle.py`) is referenced anywhere in the repository.**
**No Gazebo world files, vehicle models, or `.world` files exist in the repository.**
**No `.plan`, `.waypoints`, or mission files for simulation exist.**

### 2.3 SITL Test Status

| Test | File | Status | Reason |
|------|------|--------|--------|
| SITL connection test | `tests/simulation/test_sitl.py` | SKIPPED | "requires PX4 SITL on udp:127.0.0.1:14540" |

### 2.4 Simulation Workflow (Documented, Not Verified)

```
1. Start PX4 SITL externally: make px4_sitl gz_x500
2. Run: python -m drone.main --config config/simulation.yaml
3. App connects via UDP to 127.0.0.1:14540
4. Mission upload and AUTO mode tested against simulated FC
```

**This workflow has NOT been executed** — SITL tests are skipped because no PX4 SITL instance is running.

---

## 3. Testing Categories (Separated Per Rules)

### 3.1 SITL Testing
- **Status:** NOT PERFORMED
- **Reason:** `tests/simulation/test_sitl.py` skips with "requires PX4 SITL on udp:127.0.0.1:14540"
- **No SITL instance** is provided or configured in the repository
- **No ArduPilot SITL** (`sim_vehicle.py`) is referenced

### 3.2 Hardware-in-the-Loop (HIL) Testing
- **Status:** NOT FOUND
- **Reason:** No HIL test scripts, no simulator-in-the-loop configuration, no hardware-in-the-loop evidence

### 3.3 Bench Testing
- **Status:** PARTIALLY PERFORMED
- **Evidence:**
  - FC connected on COM9 (PC), heartbeat confirmed
  - Mode switches verified against FC heartbeat (`HOLD→LOITER`, `POSCTL→POSHOLD`, `AUTO→AUTO`, `ALTCTL→ALT_HOLD`)
  - `TAKEOFF` mode correctly rejected (not an ArduCopter mode)
  - Telemetry streaming: `connected=true`, `mode=STABILIZE`, `gps_fix=0`, `satellites=0`
  - **Blocking:** Bench state has no GPS fix and no EKF — preflight correctly blocks arming

### 3.4 Real-World Flight Testing
- **Status:** NOT PERFORMED
- **Reason:** FC on bench has no GPS fix (`gps_fix=0`), `ekf: UNKNOWN`, disarmed — preflight fails
- **No flight logs** exist (no `.tlog`, `.bin`, `.log` MAVLink files)
- **No arming, takeoff, or flight** has been attempted or documented

---

## 4. GPS and Navigation Status

| Item | Value | Source | Confidence |
|------|-------|--------|------------|
| GPS fix type | `0` (NO GPS) | Live telemetry | A |
| Satellites visible | `0` | Live telemetry | A |
| HDOP | `99.9` (invalid sentinel) | Live telemetry | A |
| Latitude/Longitude | `null` | Live telemetry | A |
| Relative altitude | `0.0 m` | Live telemetry | A |
| Barometric altitude | `0.0 m` | Live telemetry | A |
| Ground speed | `0.0 m/s` | Live telemetry | A |
| Heading | `0.0°` | Live telemetry | A |

**Finding:** No GPS fix on bench. Autonomous navigation cannot be flight-tested until GPS acquires fix (typically requires outdoor sky view).

---

## 5. What Is NOT Implemented in Navigation

| Item | Status | Evidence |
|------|--------|----------|
| GPS waypoint following (actual flight) | NOT TESTED | No GPS fix, not armed |
| Obstacle avoidance in flight | NOT TESTED | `obstacle_avoidance.enabled: false`, no sensors |
| Precision landing (actual) | NOT TESTED | `precision_landing.enabled: false` in dev/prod, no camera |
| Return-to-launch (actual flight) | NOT TESTED | Not armed, no GPS |
| Geofence enforcement (actual) | NOT TESTED | No boundary loaded, not armed |
| Terrain following | NOT FOUND | No terrain data or code |
| Dynamic obstacle replanning | NOT FOUND | No replanning logic |

---

## 6. Simulation vs. Reality Separation

| Claim | Simulation Status | Reality Status |
|-------|------------------|----------------|
| SITL connection works | Script exists but not executed | N/A (no SITL instance) |
| Autonomous mission in simulation | Config exists, not tested | N/A |
| Precision landing in simulation | `enabled: true` in sim config only | Not tested on hardware |
| GPS navigation | Not available on bench | `gps_fix=0`, blocked |
| Real flight | NOT ATTEMPTED | Preflight fails on bench |
