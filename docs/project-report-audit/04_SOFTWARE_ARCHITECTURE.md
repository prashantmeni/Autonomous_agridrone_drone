# 04_SOFTWARE_ARCHITECTURE.md

# Software Architecture Audit

**Confidence Classification:**
- A = Directly verified from executable code or test evidence
- B = Supported by configuration or project documentation
- C = Inferred from implementation structure
- D = Planned or not implemented

---

## 1. Technology Stack

| Layer | Technology | Version | Source | Confidence |
|-------|-----------|---------|--------|------------|
| Backend language | Python | 3.14 (host); 3.11+ (Pi docs) | Live environment, `docs/raspberry-pi-setup.md` | A |
| Backend framework | FastAPI | Not pinned | `src/drone/api/server.py` imports | A |
| API server | Uvicorn | Not pinned | `src/drone/main.py` imports uvicorn | A |
| MAVLink library | pymavlink | Not pinned | `src/drone/mavlink/` imports | A |
| Config validation | pydantic | Not pinned | `config.py:5` `from pydantic import BaseModel` | A |
| Database | SQLite | Not pinned | `src/drone/db/store.py`, `data/drone.db` | A |
| Frontend | React + TypeScript | React 18.3.1 | `dashboard/package.json` | A |
| Frontend build | Vite | Not pinned | `dashboard/vite.config.ts` | A |
| Frontend UI | Custom CSS (design system) | — | `dashboard/src/index.css` | A |
| Maps | Leaflet | 1.9.4 | `dashboard/index.html` CDN link | A |
| 3D visualization | React Three Fiber | — | `dashboard/src/components/Drone3D.tsx` | A |
| Icons | lucide-react | — | `dashboard/src/pages/FlightHealth.tsx` imports | A |
| Testing | pytest | 9.2.0 | `__pycache__` timestamps | A |
| Linting | ruff | Not pinned | `pyproject.toml`, README | B |
| Type checking | tsc | — | `npm run typecheck` script | A |

---

## 2. Application Entry Points

| Entry Point | File | Purpose | Status | Confidence |
|-------------|------|---------|--------|------------|
| Backend main | `src/drone/main.py` | `python -m drone.main --config <yaml>` | Operational | A |
| CLI | `src/drone/cli/main.py` | Typer-based CLI commands | Present | B |
| Frontend dev | `dashboard/src/main.tsx` | Vite React entry | Operational | A |
| Pi installer | `scripts/install_pi.sh` | Pi environment setup | Script exists, not run on Pi | B |
| Start script | `scripts/start_drone.sh` | Starts drone service | Script exists | B |
| Health check | `scripts/health_check.sh` | API health check | Script exists | B |
| MAVLink check | `scripts/check_mavlink.py` | Serial + heartbeat verification | Operational on PC | A |
| Hardware check | `scripts/check_hardware.py` | Hardware presence check | Script exists | B |

---

## 3. Module-by-Module Breakdown

### 3.1 Core Layer

| Module | File | Purpose | Inputs | Outputs | Dependencies | Status | Confidence |
|--------|------|---------|--------|---------|--------------|--------|------------|
| Config | `src/drone/core/config.py` | YAML + env config loader with pydantic validation | YAML files, env vars | `AppConfig` object | pydantic, yaml | Implemented, tested | A |
| Lifecycle | `src/drone/core/lifecycle.py` | `DroneApp` — wires all subsystems, starts background loops | `AppConfig` | Running application | All subsystems | Implemented, tested | A |
| State machine | `src/drone/core/state.py` | `FlightStateMachine` — flight phase tracking | Internal events | FSM state | None | Implemented | B |
| Behaviour | `src/drone/core/behaviour.py` | Behaviour rules loading | Config files | `BehaviourRules` | None | Implemented | B |
| Events | `src/drone/core/events.py` | Event system | — | — | — | Present | C |
| Exceptions | `src/drone/core/exceptions.py` | Custom exception classes | — | — | — | Present | C |

### 3.2 MAVLink Layer

| Module | File | Purpose | Inputs | Outputs | Dependencies | Status | Confidence |
|--------|------|---------|--------|---------|--------------|--------|------------|
| Connection | `src/drone/mavlink/connection.py` | MAVLink connection, auto-detect, reconnect, `last_rx` liveness | Connection string, baud | `mavutil` master, telemetry frames | pymavlink, pyserial | Implemented, live-tested | A |
| Commands | `src/drone/mavlink/commands.py` | `set_mode`, `arm`, `disarm`, `takeoff`, `rtl`, `land`, `goto` | Connection, parameters | MAVLink commands, ACK results | pymavlink | Implemented, live-tested | A |
| Telemetry | `src/drone/mavlink/telemetry.py` | Parse MAVLink messages into `TelemetrySnapshot` | MAVLink messages | Snapshot dict | None | Implemented, live-tested | A |
| Health | `src/drone/mavlink/health.py` | Evaluate flight health (PASS/FAIL/UNKNOWN) | Snapshot, config | Health check dict | None | Implemented, live-tested | A |
| Parameters | `src/drone/mavlink/parameters.py` | Parameter read/write | — | — | pymavlink | Present | C |

### 3.3 Autonomy Layer

| Module | File | Purpose | Inputs | Outputs | Dependencies | Status | Confidence |
|--------|------|---------|--------|---------|--------------|--------|------------|
| Mission manager | `src/drone/autonomy/mission_manager.py` | Mission upload, AUTO hand-off, progress | Mission waypoints | MAVLink mission commands | pymavlink | Implemented, unit-tested | B |
| Modes | `src/drone/autonomy/modes.py` | Farm mode entry (SURVEY/MONITOR/RTL) | Mode name, altitude | `set_mode` calls | commands.py | Implemented, unit-tested | B |
| Flight manager | `src/drone/autonomy/flight_manager.py` | Flight phase management | FSM, telemetry | Phase transitions | state.py | Implemented | B |
| Geofence | `src/drone/autonomy/geofence.py` | Boundary enforcement | Boundary polygon, position | Allow/reject | None | Implemented | B |
| Return to home | `src/drone/autonomy/return_to_home.py` | RTL logic | Home position, battery | RTL command | commands.py | Implemented | B |
| Waypoint manager | `src/drone/autonomy/waypoint_manager.py` | Waypoint sequencing | Waypoint list | Next waypoint | None | Implemented | C |
| Precision landing | `src/drone/autonomy/precision_landing.py` | Precision landing logic | Marker detection | Landing adjustments | camera.py | Implemented (not camera-tested) | C |

### 3.4 Mapping Layer

| Module | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| Survey planner | `src/drone/mapping/survey_planner.py` | Coverage survey path generation | Implemented | B |
| Boundary mapper | `src/drone/mapping/boundary_mapper.py` | Field boundary handling | Implemented | B |
| Coverage planner | `src/drone/mapping/coverage_planner.py` | Coverage path planning | Implemented | C |
| Waypoint generator | `src/drone/mapping/waypoint_generator.py` | Waypoint generation from boundaries | Implemented | C |
| KML converter | `src/drone/mapping/kml.py` | KML import/export | Implemented | C |
| Geospatial utils | `src/drone/mapping/geospatial.py` | Coordinate transforms | Implemented | C |

### 3.5 Navigation Layer

| Module | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| GPS | `src/drone/navigation/gps.py` | GPS utilities | Implemented | C |
| Heading | `src/drone/navigation/heading.py` | Heading calculations | Implemented | C |
| Position | `src/drone/navigation/position.py` | Position tracking | Implemented | C |
| Coordinate transform | `src/drone/navigation/coordinate_transform.py` | Lat/lon <-> local coordinates | Implemented | C |
| Landing | `src/drone/navigation/landing.py` | Landing logic | Implemented | C |

### 3.6 Perception Layer

| Module | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| Camera | `src/drone/perception/camera.py` | Camera abstraction (OpenCV, picamera2) | Code exists, `enabled: false` | B |
| Frame processor | `src/drone/perception/frame_processor.py` | Frame preprocessing | Present | C |
| Crop monitor | `src/drone/perception/crop_monitor.py` | In-flight disease monitoring | Code exists, `enabled: false` | B |
| Crop AI | `src/drone/perception/crop_ai.py` | Backend↔AI module bridge | Code exists, no model | B |
| Charging | `src/drone/perception/charging.py` | Charging detection from voltage trend | Implemented (software only) | C |
| Gimbal | `src/drone/perception/gimbal.py` | Gimbal control | Present | C |
| Stream | `src/drone/perception/stream.py` | Video stream | Present | C |
| Obstacle detection | `src/drone/perception/obstacle_detection.py` | Obstacle detection | `enabled: false` | C |
| Proximity | `src/drone/perception/proximity.py` | Proximity sensing | `enabled: false` | C |
| Ultrasonic | `src/drone/perception/ultrasonic.py` | Ultrasonic sensor | `enabled: false` | C |
| Landing marker | `src/drone/perception/landing_marker.py` | ArUco marker detection | `enabled: false` | C |
| Hazard detection | `src/drone/perception/hazard_detection.py` | Camera hazard detection | `enabled: false` | C |

### 3.7 Safety Layer

| Module | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| Flight safety | `src/drone/safety/flight_safety.py` | Preflight safety checks | Implemented | B |
| Failsafe supervisor | `src/drone/safety/failsafe_supervisor.py` | Low-battery RTL/LAND triggers | Implemented | B |
| Battery monitor | `src/drone/safety/battery_monitor.py` | Battery level monitoring | Implemented | B |
| GPS monitor | `src/drone/safety/gps_monitor.py` | GPS quality monitoring | Implemented | B |
| Link monitor | `src/drone/safety/link_monitor.py` | MAVLink link monitoring | Implemented | B |
| CPU monitor | `src/drone/safety/cpu_monitor.py` | Pi CPU monitoring | Implemented | B |
| Temperature monitor | `src/drone/safety/temperature_monitor.py` | Pi temperature monitoring | Implemented | B |
| Watchdog | `src/drone/safety/watchdog.py` | Process watchdog | Implemented | C |
| Watchdog runner | `src/drone/safety/watchdog_runner.py` | Watchdog task runner | Implemented | C |
| Monitors | `src/drone/safety/monitors.py` | Monitor base classes | Implemented | C |
| Emergency | `src/drone/safety/emergency.py` | Emergency handling | Implemented | C |

### 3.8 API Layer

| Module | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| Server | `src/drone/api/server.py` | FastAPI app, all HTTP endpoints | Implemented, live-tested | A |
| Schemas | `src/drone/api/schemas.py` | Pydantic request/response schemas | Implemented | A |
| Websocket | `src/drone/api/websocket.py` | WebSocket endpoints (telemetry, events, health, mission) | Implemented | A |
| Routes | `src/drone/api/routes/drones.py` | Drone-specific routes | Implemented | A |

### 3.9 Telemetry Layer

| Module | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| Recorder | `src/drone/telemetry/recorder.py` | Telemetry logging to JSONL | Implemented | B |
| Publisher | `src/drone/telemetry/publisher.py` | WebSocket broadcast | Implemented | B |
| Metrics | `src/drone/telemetry/metrics.py` | Pi system metrics (CPU, temp, disk) | Implemented | B |
| Logger | `src/drone/telemetry/logger.py` | Logging setup | Implemented | B |

### 3.10 Database Layer

| Module | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| Store | `src/drone/db/store.py` | SQLite database operations | Implemented | B |

### 3.11 AI Disease Detection Module (Standalone)

| Module | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| Config | `ai_disease_detection/ai_disease/config.py` | YAML config → dataclasses | Implemented | B |
| Preprocessing | `ai_disease_detection/ai_disease/preprocessing.py` | BGR→RGB, resize, normalize, NCHW | Implemented | B |
| Inference | `ai_disease_detection/ai_disease/inference.py` | Engine ABC, factory, errors | Implemented | B |
| ONNX engine | `ai_disease_detection/ai_disease/onnx_engine.py` | ONNX Runtime backend | Implemented, no model | B |
| TFLite engine | `ai_disease_detection/ai_disease/tflite_engine.py` | Stub, not wired | Not implemented | D |
| Mock engine | `ai_disease_detection/ai_disease/mock_engine.py` | Deterministic engine for tests | Test-only | B |
| Pipeline | `ai_disease_detection/ai_disease/pipeline.py` | Labels→engine→result path | Implemented | B |
| Tiling | `ai_disease_detection/ai_disease/tiling.py` | Sliding-window scan | Implemented | B |
| Camera | `ai_disease_detection/ai_disease/camera.py` | USB/file/picamera2 backends | Implemented | B |
| Results | `ai_disease_detection/ai_disease/results.py` | DetectionResult, JSON, annotation | Implemented | B |
| Image quality | `ai_disease_detection/ai_disease/image_quality.py` | Frame quality gates | Implemented | B |
| Scripts | `ai_disease_detection/scripts/image_inference.py` | Single-image inference CLI | Implemented | B |
| Scripts | `ai_disease_detection/scripts/live_inference.py` | Live camera inference CLI | Implemented | B |

---

## 4. Communication Interfaces

| Interface | Protocol | Port/Baud | Direction | Status | Confidence |
|-----------|----------|-----------|-----------|--------|------------|
| FC ↔ Companion | MAVLink over serial | 115200 baud | Bidirectional | Live-tested on COM9 | A |
| Dashboard ↔ Backend | HTTP + WebSocket | :8000 | Bidirectional | Live-tested | A |
| Dashboard ↔ Backend (proxy) | Vite dev proxy | :5173 → :8000 | Bidirectional | Live-tested | A |
| AI module | Standalone (no MAVLink) | — | — | Code exists, no model | B |

---

## 5. Configuration Files

| File | Purpose | Environment | Confidence |
|------|---------|-------------|------------|
| `config/default.yaml` | Base configuration (all defaults) | All | A |
| `config/development.yaml` | Development overrides (`connection: auto`) | PC development | A |
| `config/simulation.yaml` | Simulation overrides (UDP SITL) | SITL testing | A |
| `config/production.yaml` | Production overrides (Pi deployment) | Pi deployment | B |
| `.env.example` | Environment variable template | All | B |
| `ai_disease_detection/config.yaml` | AI model/inference config | Disease detection | B |
| `ai_disease_training/config.yaml` | Training config | Training (GPU machine) | B |

---

## 6. Background Services (Lifecycle)

On `DroneApp.start()`, these async tasks run concurrently:

| Task | File | Purpose | Status | Confidence |
|------|------|---------|--------|------------|
| MAVLink maintain | `connection.maintain()` | Reconnect loop, link liveness | Running | A |
| Telemetry loop | `_telemetry_loop()` | Parse messages, broadcast, record | Running | A |
| Mission manager | `missions.run()` | Mission execution state machine | Running | B |
| Failsafe supervisor | `failsafe.run()` | Low-battery RTL/LAND | Running | B |
| Avoidance supervisor | `avoidance.run()` | Obstacle avoidance | Running (disabled) | C |
| Watchdog runner | `watchdog_runner.run()` | Process watchdog | Running | C |
| Hazard monitor | `hazard_detection.py` | Camera hazard detection | Only if `camera_hazard_detection: true` | C |
| Crop AI monitor | `crop_monitor.py` | Disease detection on live frames | Only if `disease_detection.enabled: true` | C |

---

## 7. Data Flow

```
MAVLink messages (FC)
    ↓ (serial 115200)
MavlinkConnection.recv_match()
    ↓
TelemetryStore.update_from_msg()
    ↓
TelemetryRecorder (JSONL to data/logs/)
    ↓
WebSocket publisher (broadcast to /ws/telemetry)
    ↓
Dashboard (Vite + React on :5173)
    ↕
FastAPI HTTP endpoints (on :8000)
```

---

## 8. Error Handling and Degraded States

| Condition | Detection | Reported State | Source | Confidence |
|-----------|-----------|----------------|--------|------------|
| No MAVLink heartbeat | `last_rx` > 5s | `link: FAIL`, `connected=False` | `connection.py`, `health.py` | A |
| No battery telemetry | `battery_remaining_pct < 0` | `battery: UNKNOWN` | `health.py:10-13` | A |
| No GPS fix | `gps_fix < 3` or `satellites < 8` | `gps: FAIL/WARN` | `health.py:8-9` | A |
| Camera unavailable | `camera.backend.open()` fails | `CAMERA_UNAVAILABLE` | `camera.py` | B |
| No disease model | `model_path` empty or missing | `MODEL_NOT_FOUND` | `crop_ai.py:150-153` | B |
| Obstacle sensor missing | `sensors` map empty | `OBSTACLE_SENSOR_UNAVAILABLE` | `config.py` | B |
| EKF not reported | `ekf_flags == -1` | `ekf: UNKNOWN` | `telemetry.py:97`, `health.py:17` | A |

---

## 9. What Is NOT in the Software Architecture

| Item | Status | Reason |
|------|--------|--------|
| ArduPilot SITL integration | Not provided | `simulation/sitl/start_sitl.sh` references external PX4 SITL only |
| Gazebo/ArduGazebo plugin | Not found | No simulator worlds or models |
| ROS2 integration | Not found | No ROS code |
| Flight controller firmware | Not in repo | Firmware runs on FC, not in this repository |
| Charging circuit firmware | Not found | No embedded code for charging dock |
| Real-time OS | Not used | Linux (Pi OS) or Windows (host) |
