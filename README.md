# Autonomous Agricultural Drone with Wireless Charging for Smart Farming

![CI](https://github.com/prashantmeni/Autonomous_agridrone_drone/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Platform](https://img.shields.io/badge/platform-Raspberry%20Pi%20%7C%20ArduPilot-informational.svg)
![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)

An autonomous precision-agriculture drone built around a **Raspberry Pi companion
computer** and a **Pixhawk 2.4.8 flight controller running ArduPilot**. The Pi
handles mission planning, telemetry, health monitoring, camera services, on-device
crop-disease detection and a web dashboard; ArduPilot keeps authority over
stabilisation, failsafes and actuator control.

> **Academic major project (BEC786)** — Department of Electronics and Communication
> Engineering, CMR Institute of Technology, Bengaluru, affiliated to Visvesvaraya
> Technological University (VTU), Belagavi. Academic year 2026–27.
>
> **Team:** Nikhil L (1CR23EC136) · Prashant Meni (1CR24EC414) ·
> B KeshavaKumar (1CR24EC401) · Saish Jagdish Upase (1CR24EC416)
> **Guide:** Dr. Parthasarathy P, Associate Professor, Dept. of ECE, CMRIT

This repository is a research and engineering codebase for local development,
hardware bring-up, SITL testing and controlled field workflows. It is **not** a
turnkey commercial flight product, and no real flight should be claimed without
hardware and safety verification.

## Table of contents

- [Overview](#overview)
- [Key features](#key-features)
- [System architecture](#system-architecture)
- [Hardware](#hardware)
- [Software stack](#software-stack)
- [Repository layout](#repository-layout)
- [Configuration](#configuration)
- [Installation](#installation)
- [Running locally](#running-locally)
- [Running with SITL](#running-with-sitl)
- [Raspberry Pi deployment](#raspberry-pi-deployment)
- [Crop-disease detection](#crop-disease-detection)
- [Wireless / contact charging](#wireless--contact-charging)
- [Dashboard and API](#dashboard-and-api)
- [Mission and survey operation](#mission-and-survey-operation)
- [Safety model](#safety-model)
- [Results and evaluation](#results-and-evaluation)
- [Limitations](#limitations)
- [Future scope](#future-scope)
- [Testing and validation](#testing-and-validation)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Citation](#citation)
- [References](#references)
- [License](#license)

## Overview

Agriculture needs timely observation of crop conditions, efficient field
management and early identification of plant-health problems. Manual inspection
is labour-intensive and does not scale to large fields. This project integrates an
unmanned aerial vehicle (UAV), open-source ArduPilot, a Raspberry Pi companion
computer and machine-learning-based image analysis into a single modular platform
for precision agriculture.

The system follows a **distributed, authority-bounded architecture**:

- **Pixhawk 2.4.8 / ArduPilot** performs low-level flight stabilisation, state
  estimation, navigation support, motor control and failsafe behaviour.
- The **Raspberry Pi** runs a Python application that communicates with the flight
  controller over **MAVLink 2**, and provides telemetry, mission management,
  geofence checks, camera services, obstacle-sensor monitoring, crop-image
  analysis, charging supervision and event logging.
- A **FastAPI** backend exposes REST endpoints and WebSocket telemetry, and a
  **React** dashboard provides the operator interface.

The onboard inference path is built on **ONNX Runtime**, which executes ONNX graphs
directly and avoids a TensorFlow or PyTorch dependency in the flight payload.

## Key features

- **Autonomous waypoint navigation** with boundary-derived survey planning:
  import a field boundary (GeoJSON or KML), generate a boustrophedon coverage path,
  validate against altitude/speed/geofence limits and upload it as a MAVLink mission.
- **Two ONNX crop-disease classifiers**: a 387-class DINOv2 ViT-B/14 production
  model covering 59 crops, and a 38-class int8 ResNet-50 PlantVillage model used
  for field verification.
- **Image-quality gating, tiled sliding-window inference, affected-area marking**,
  vegetation-mask false-positive rejection, annotated overlays and a disease gallery.
- **ArUco precision landing** (DICT_4X4_50) with closed-loop vision servoing and a
  GPS-landing fallback.
- **Health, preflight and failsafe supervision**: battery, GNSS, link, CPU and
  temperature monitors; geofence; return-to-home; flight-controller error decoding.
- **Wireless / contact-based charging supervision** derived from live flight state
  and a battery-voltage trend (physical charging station is a design, see below).
- **Web dashboard** with seven pages, 50 REST routes and four WebSocket channels,
  served from the same FastAPI process as the API.

## System architecture

```mermaid
flowchart TD
    UI[Dashboard / Web UI] --> API[FastAPI API + WebSocket on Pi]
    API --> APP[Python DroneApp]
    APP --> CORE[Core: config / FSM / event bus / SQLite]
    APP --> AUTONOMY[Autonomy: mission, flight manager, geofence, RTL]
    AUTONOMY --> MAPPING[Mapping: boundary, coverage, KML, waypoints]
    AUTONOMY --> NAV[Navigation: GPS, heading, coordinate transform, landing]
    AUTONOMY --> PERCEPTION[Perception: camera, crop AI, disease marking, charging]
    AUTONOMY --> SAFETY[Safety: preflight, failsafe, monitors, watchdog]
    SAFETY --> MAV[MAVLink connection]
    PERCEPTION --> CAM[Camera / CSI or USB]
    MAV --> FC[Pixhawk 2.4.8 / ArduPilot]
    FC --> MOTORS[4x 30 A ESCs / A2212 motors]
    FC --> SENSORS[GNSS / IMU / sensors]
```

### Design principles

1. **Authority hierarchy** — ArduPilot owns stabilisation and flight safety. The
   companion computer may request actions and evaluate preconditions, but it never
   implements a stabilising control loop.
2. **Honest degraded-state reporting** — a missing sensor, camera or model is
   reported as `DEGRADED`, `SKIPPED`, `CAMERA_UNAVAILABLE` or `MODEL_NOT_AVAILABLE`,
   never as a flattering "ready".

## Hardware

| Subsystem | Component |
|---|---|
| Frame | DJI F450 quadcopter |
| Propulsion | 4 × A2212 1000KV brushless DC motors, 4 × 30 A ESCs |
| Flight controller | Pixhawk 2.4.8 running ArduPilot firmware |
| GNSS | M10 / NEO-M8N GNSS module |
| Companion computer | Raspberry Pi 4 Model B Rev 1.5 (4 cores, 905 MB RAM), Debian 13, Python 3.13 |
| Camera | OV5647 5 MP CSI module (verified live at 640 × 480), on a two-axis pan-tilt gimbal with MG90S servos |
| Battery | 3S LiPo pack |
| Charger | External IMAX B6 3S LiPo balance charger |
| Charging dock | Copper contact pads / pogo pins, touchdown switch, relay and protection (design) |
| Link | Pixhawk TELEM → Pi GPIO UART (`/dev/serial0`) or USB (`/dev/ttyACM0`); UDP for SITL |

The shuttle between the Pi and the flight controller supports both **ArduPilot**
(autopilot id 3) and **PX4** (id 12). The deployed firmware is ArduPilot; the
companion application reads the autopilot identity from the heartbeat and selects
its mode encoding accordingly.

## Software stack

| Tool / library | Role |
|---|---|
| Python | Main language (3.13 on the Pi, 3.11+ supported) |
| pymavlink | MAVLink 2 communication with the flight controller |
| OpenCV | Image processing, vegetation segmentation, ArUco detection, overlays |
| ONNX Runtime | Onboard inference backend (CPU execution provider) |
| picamera2 | Raspberry Pi CSI capture via libcamera (system package) |
| NumPy | Numerical operations and frame buffers |
| FastAPI + Uvicorn | Backend API and application server |
| Pydantic | Configuration and request-schema validation |
| psutil | Raspberry Pi CPU, temperature and disk metrics |
| SQLite | Mission, boundary, detection and event store |
| React 18 + Vite 5 + TypeScript 5 | Web dashboard |
| Leaflet / three.js | Geospatial map / 3-D vehicle view |
| pytest + pytest-asyncio, Ruff | Test suite and linting |
| nginx, avahi, systemd | Raspberry Pi deployment topology |

TensorFlow / TensorFlow Lite belong only to the offline model-development
pipeline; they are deliberately **not** runtime dependencies of the onboard system.

## Repository layout

```text
.
├── .github/workflows/ci.yml     # lint + test CI
├── ai_disease_detection/        # Standalone crop-disease inference module
│   ├── ai_disease/              # config, preprocessing, engines, camera, pipeline
│   ├── models/                  # labels.txt + model weights (weights not committed)
│   ├── scripts/                 # image/live inference, fast-model builder
│   └── tests/                   # AI module tests
├── config/                      # default / development / production / simulation
├── dashboard/                   # React + Vite operator dashboard
│   └── src/{pages,components,map,services,hooks}
├── data/                        # sample boundaries, missions, runtime logs/db
├── deploy/nginx/                # port-80 reverse proxy config
├── docs/                        # architecture, setup, safety and hardware guides
├── firmware/                    # firmware notes (ArduPilot)
├── scripts/                     # install, health, MAVLink and hardware checks
├── simulation/                  # SITL scenarios and startup helpers
├── src/drone/                   # companion-computer application
│   ├── api/                     # FastAPI server, routes, schemas, websocket
│   ├── autonomy/                # mission, flight manager, geofence, RTL, landing
│   ├── cli/                     # command-line entry points
│   ├── core/                    # config, lifecycle, state machine, events, behaviour
│   ├── db/                      # SQLite store
│   ├── mapping/                 # boundary, coverage, waypoints, KML, geospatial
│   ├── mavlink/                 # connection, commands, telemetry, health, errors
│   ├── navigation/              # GPS, heading, coordinate transforms, landing
│   ├── perception/              # camera, crop AI, disease marking, charging, obstacles
│   ├── safety/                  # preflight, failsafe, monitors, watchdog, emergency
│   └── telemetry/               # recorder, metrics, publisher, structured logging
├── systemd/                     # agridrone / api / drone / watchdog units
├── tests/                       # unit, integration, simulation and hardware tests
├── pyproject.toml               # package, dependencies, Ruff and pytest config
├── Dockerfile / docker-compose.yml
└── Makefile
```

> The offline training pipeline (EfficientNet reference architecture) was prepared
> during development but is **not** part of this runtime repository and no weights
> from it are deployed.

## Configuration

The application loads `config/default.yaml` and overlays an environment-specific
file (`development.yaml`, `production.yaml`, `simulation.yaml`). Environment
variables override YAML where applicable; see `.env.example` for the expected set.

Key defaults in `config/default.yaml`:

```yaml
mavlink:
  connection: ${MAVLINK_CONNECTION:/dev/ttyACM0}
  baud: 115200
  heartbeat_timeout_s: 5.0

telemetry:
  rate_hz: 5
  log_dir: data/logs

mission:
  max_altitude_m: 30.0
  max_speed_mps: 8.0
  default_takeoff_alt_m: 15.0

safety:
  minimum_battery_percent: 25
  critical_battery_percent: 15
  gps_required: true
  min_satellites: 8
  max_hdop: 1.5

disease_detection:
  enabled: false
  model_path: "ai_disease_detection/models/india_v1.onnx"
  confidence_threshold: 0.6

api:
  host: 0.0.0.0
  port: 8000
```

Supported MAVLink connection spellings (pymavlink syntax — note `udp:`, not `udp://`):

| Target | Value |
|---|---|
| Auto-detect any flight controller | `auto` |
| PC, flight controller on USB | `COM5` (your real port) |
| Raspberry Pi direct | `/dev/ttyACM0` or `/dev/serial0` |
| ArduPilot / PX4 SITL | `udp:127.0.0.1:14540` |

Create a local `.env` from `.env.example` and keep it out of version control.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
```

This installs the `drone` package defined in `pyproject.toml` together with the
development dependencies (`pytest`, `pytest-asyncio`, `ruff`, `mypy`, `httpx`).

## Running locally

```bash
python -m drone.main --config config/development.yaml
```

The development config auto-detects the flight controller, so a Pixhawk plugged
into a PC over USB (a `COM5`-style port) connects without editing anything.

## Running with SITL

```bash
./simulation/sitl/start_sitl.sh
```

This starts the Python application against `config/simulation.yaml`, which targets
`udp:127.0.0.1:14540` with the camera and AI disabled. It is intended for local
simulation and software validation, not as proof of real-world flight.

## Raspberry Pi deployment

On the Pi, the backend, the API, the WebSocket service **and** the built dashboard
are served from one process, behind nginx on port 80.

| | URL |
|---|---|
| Dashboard + API (default) | `http://agridrone.local/` |
| By IP | `http://<pi-ip>/` |
| Backend directly | `http://<pi-ip>:8000/` |

`agridrone.local` is published by avahi and survives DHCP changes. nginx proxies
port 80 to the backend on 8000. Three systemd units come up on boot:
`agridrone.service` (backend, API, WebSocket, camera, crop monitor),
`nginx.service` and `avahi-daemon.service`.

```bash
./scripts/install_pi.sh
cp .env.example .env        # then edit to match your hardware
python -m drone.main --config config/production.yaml
```

The application unit runs as the deployment user, not `root`, because the API
accepts commands that reach the flight controller. It restarts five seconds after
any exit so the API, camera stream and crop monitor recover after a crash or reboot.

### Camera backends

`camera.type` selects capture:

| `type` | Path | Use for |
|---|---|---|
| `auto` (default) | OpenCV V4L2 with a raw-Bayer (`GB10`) probe | USB webcams and V4L2 sensors |
| `picamera2`, `csi`, `pi` | libcamera via picamera2 | Raspberry Pi CSI modules (OV5647, IMX219) |

Use `picamera2` for a CSI module: a CSI sensor exposes `/dev/video0` as a raw
Bayer/ISP node, and reading it with OpenCV can stall or abort the process. The
production config therefore sets `camera.type: picamera2`. If picamera2 is absent
the service reports `CAMERA_UNAVAILABLE` and keeps running.

```bash
rpicam-hello --list-cameras          # must list the module
curl -s localhost:8000/api/camera/status
```

### Port-80 proxy

```bash
sudo cp deploy/nginx/agridrone.conf /etc/nginx/conf.d/agridrone.conf
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```

## Crop-disease detection

The `ai_disease_detection/` module is a **standalone inference module with no
flight-control authority**. It consumes frames and produces results; it never
commands the vehicle. See [`ai_disease_detection/README.md`](ai_disease_detection/README.md)
for the full module documentation.

| Configuration | Model | Classes | Notes |
|---|---|---|---|
| Production | `india_v1_fast.onnx` (DINOv2 ViT-B/14, 4-bit weights re-exported as fp32 MatMul) | 387 crop–disease classes over 59 crops | ARM64-friendly build; upstream macro-F1 0.906 clean / 0.926 crop-given / 0.744 field |
| Field-verified | `cropguard.static-int8.onnx` / `cropguard_int8.onnx` (int8 ResNet-50) | 38 PlantVillage classes | 23,833,096 bytes; produced the field-verified results |

Model weights are large binaries and are **not committed**. Place them under
`ai_disease_detection/models/`. The shipped `labels.txt` has 387 entries, so the
38-class cropguard exports require a 38-line label list to be restored alongside
them; the implementation raises a label-count mismatch instead of guessing.

### Processing pipeline

1. **Frame acquisition** — USB webcam (V4L2), Raspberry Pi CSI (libcamera/picamera2), or video file.
2. **Image-quality gate** — reject frames that are too dark, over-exposed, blurred, too small or flat, with a stated reason.
3. **Tiling decision** — frames larger than the tile are split into tiles so a leaf is not reduced to a fraction of the network input.
4. **Preprocessing** — resize to the model input, convert to RGB, apply the configured normalisation (`imagenet`, `divide_255`, `none`).
5. **Inference** — ONNX Runtime CPU provider with a cached session.
6. **Interpretation** — logits to probabilities, best class, confidence threshold, `Unknown` when the threshold is not met.
7. **Affected-area derivation** — per-tile boxes filtered against an HSV vegetation mask, then segmented.
8. **Presentation** — annotated overlay, map plotting and filing in the disease gallery.

| Quality gate | Threshold |
|---|---|
| Minimum / maximum brightness | 18.0 / 245.0 |
| Minimum blur score | 12.0 |
| Minimum width / height | 32 px / 32 px |
| Minimum contrast (std dev) | 4.0 |
| Reliable-prediction confidence | 0.50 |

Tiled sliding-window inference uses `tile_size = 224` and `stride = 224`. Measured
behaviour with the 38-class int8 model: a leaf covering ≥ 75 % of the tile yields a
reliable class (~0.73+ confidence), ~60 % yields `Unknown` (~0.59), and a
background-dominant frame is classified as a background crop or healthy.

### Raspberry Pi performance

Measured on a Raspberry Pi 4 Model B Rev 1.5 (4 cores, 905 MB RAM), ONNX Runtime
1.32.0, same input and same predictions:

| Build | Weights | Inference | vs original |
|---|---|---|---|
| `india_v1.onnx` (4-bit `MatMulNBits`) | 57 MB | 3574 ms | — |
| `india_v1_fast.onnx` (`--convert fc2`) | 153 MB | **1844 ms** | **1.94× faster** |
| full fp32 (`--convert all`) | 326 MB | 1576 ms | 2.27× faster |

Maximum logit difference between the original and the rebuilt model is **9e-06**;
class predictions and confidences are unchanged. On a development PC the ResNet-50
int8 model runs at roughly 212 ms per inference.

## Wireless / contact charging

The project title specifies wireless charging. The detailed design in the report
describes a **conductive contact-based landing dock** (copper pads, pogo pins, a
relay and a safety interlock); the two descriptions share the same software
supervisor. **Only the software supervision layer is implemented.** The physical
charging station — coils or contact pads, power electronics, alignment structure and
protection — is specified as a design and has **not** been built or tested.

The implemented supervisor (`src/drone/perception/charging.py`, exposed at
`GET /api/drone/charging`) works from real state, not from a claimed connection:

- **Docked** when the drone is disarmed, relative altitude is below 0.25 m, and the
  flight state is `LANDED` or `DISARMED`.
- The `auto_charge_on_landing` behaviour rule gates automatic charging; when
  disabled the state is reported as `auto_charge_disabled`.
- A **10 s settle period** ignores post-motor voltage rebound.
- Charging is inferred from the **battery-voltage trend over a 30 s window** using a
  median-of-halves statistic; a rise of at least **0.02 V over at least five
  samples** reports `charging` with `source: battery_voltage_trend`. Otherwise the
  state is `no_charge_rise_detected` or `insufficient_data`.

The charging supply must remain isolated during flight and whenever the required
landing conditions are not satisfied. A balance charger (IMAX B6, 3S LiPo) is
specified for the battery chemistry; a simple two-wire connection must not be
assumed to provide cell balancing.

## Dashboard and API

The dashboard is a Vite + React application in `dashboard/`, with seven pages —
**Live View, Drone View, Mission Planner, Plant Health, Disease Gallery, Flight
Health and Logs** — and shared components including the live video panel, safety
banner, flight-mode card, obstacle panel, flight-error alert, behaviour-rule
editor, disease-marking modal and a three.js vehicle view. The geospatial view uses
Leaflet. In production it is served from `dashboard/dist` by the same FastAPI process.

```bash
cd dashboard
npm ci
npm run build      # outputs dashboard/dist
```

WebSocket channels: `/ws/telemetry`, `/ws/events`, `/ws/health`, `/ws/mission`.

Selected REST endpoints (50 routes in total):

```bash
GET  /api/health
GET  /api/drone/status
GET  /api/drone/telemetry
GET  /api/drone/preflight
GET  /api/drone/charging
GET  /api/drone/mavlink-diag
POST /api/drone/arm
POST /api/drone/takeoff
POST /api/drone/rtl
POST /api/drone/land
GET  /api/missions
POST /api/missions
POST /api/missions/{mid}/start
POST /api/missions/{mid}/abort
POST /api/boundaries
POST /api/boundaries/import-kml
POST /api/survey/generate
GET  /api/detections
GET  /api/logs
GET  /api/disease/model
POST /api/disease/analyze
```

## Mission and survey operation

The companion application converts an operator-supplied field boundary into a
mission:

1. Submit a boundary as GeoJSON, or import it from KML.
2. Generate a boustrophedon coverage path with the configured overlap.
3. Validate the path against altitude, speed and geofence limits.
4. Convert it to MAVLink mission items and upload, clearing the existing mission first.
5. Supervise the mission phase and telemetry; return-to-home or land as configured.

ArUco precision landing uses a DICT_4X4_50 marker on the pad: while the marker is
visible the controller issues positional corrections, and once the offset is inside a
±0.06 normalised window it continues the descent. If the marker is lost beyond the
timeout it aborts the precision approach and falls back to a plain GPS landing.

## Safety model

Safety rules are mandatory and non-negotiable:

1. ArduPilot safety and failsafes are authoritative.
2. The Pi never claims flight readiness without a real health check.
3. A UI status is not equivalent to flight readiness.
4. If a camera, sensor or model is unavailable, the system reports a degraded or
   unavailable state rather than a ready state.

The preflight gate evaluates the flight controller, battery, GNSS, EKF and
geofence, and the failsafe supervisor raises recommended actions with hysteresis,
cooldowns and rate limiting. Status conditions such as `CAMERA_UNAVAILABLE`,
`OBSTACLE_SENSOR_UNAVAILABLE`, `MODEL_NOT_AVAILABLE` and `DEGRADED` are safety
signals, not marketing states.

## Results and evaluation

Three classes of evidence are reported separately and never combined: simulation and
unit evidence, bench evidence against real hardware, and field evidence.

**Evaluation environments**

| Environment | Hardware / software | Role |
|---|---|---|
| Development workstation | Windows PC, Python 3.14, ONNX Runtime | Link/mode verification, API and dashboard development, inference latency |
| Target platform | Raspberry Pi 4 Model B Rev 1.5, Debian 13, Python 3.13, ONNX Runtime 1.32.0 | Deployment, ARM64 inference characterisation, camera and field operation |
| Simulation | SITL instance over UDP `udp:127.0.0.1:14540` | Waypoint mission and telemetry-path validation without hardware |
| Field | Assembled quadcopter outdoors, GNSS lock | Outdoor flight, GPS acquisition, live camera and disease inference |

**Flight-control and MAVLink link**

| Field | Value |
|---|---|
| Port | COM9 |
| USB VID:PID | 1209:5741 |
| Autopilot | 3 (ArduPilot) |
| Vehicle type | 2 (quadrotor) |
| Mode at connection | STABILIZE (custom_mode = 0) |
| Armed at connection | false |

Heartbeat reception, auto-detection, reconnection after re-plug and `BAD_DATA`
handling were all confirmed. Baud discovery probes 115200, 57600, 38400, 230400,
19200 and 9600; the learned value (57600 on the bench) is persisted to
`data/mavlink_baud.json` and reloaded on the next start.

**AI model evaluation (examples)**

| Test image | Detection | Confidence |
|---|---|---|
| Corn/maize leaf | Healthy crop | 88% |
| Strawberry leaf | Leaf scorch | 82% |
| Poor-quality image | Rejected | — |

Dataset validation does not automatically establish equivalent performance on
drone images under outdoor conditions.

**Companion computer and communication**

| Parameter | Result |
|---|---|
| Raspberry Pi startup | Pass — cold boot to a responsive dashboard |
| MAVLink connection | Pass — heartbeat confirmed on the Pi over the GPIO UART |
| Telemetry | Pass — live stream; outdoor field test confirmed GNSS lock, voltage and percentage |
| FastAPI backend | Pass — 50 REST routes; live probe returned HTTP 200 on all 18 endpoints tested |
| WebSocket | Pass — all four channels connected and delivered a first frame |
| Dashboard | Pass — served from `dashboard/dist` by the same FastAPI process |

## Limitations

- **Simulation**: SITL cannot reproduce wind, vibration, battery behaviour or sensor noise.
- **Navigation**: accuracy depends on satellite availability, calibration and environment.
- **AI**: performance depends on the training dataset, image quality, lighting and field conditions.
- **Embedded processing**: the 387-class model is heavy for a Pi 4, so a leaf must fill roughly two-thirds of a tile for a reliable result at close range.
- **Charging**: the physical wireless/contact dock has not been built or tested; only the software supervisor exists.
- **Communication**: the companion application depends on a reliable link to the flight controller.

## Future scope

1. Build and test the charging station (coils/pads, power electronics, alignment, protection, and a documented transfer-efficiency protocol).
2. Fly a programmed survey mission end-to-end and capture real flight logs.
3. Validate precision landing and coil/contact alignment against a physical dock.
4. Add a leaf region-of-interest stage so detection works at true flying altitude.
5. Use a more capable edge computer or AI accelerator to reduce per-tile cost.
6. Distil or uniformly quantise the model to shrink its memory footprint.
7. Add multispectral and thermal imaging, and a more principled vegetation mask.
8. Build a weatherproof charging enclosure.
9. Improve coupling reliability with landing guides, contact sensing and cleaning.
10. Improve battery management with temperature monitoring and current-based charging detection.

## Testing and validation

The automated suite covers mode encoding, MAVLink device resolution, the
command-acknowledgement race, flight-error classification, the flight-state machine,
configuration, the event bus, safety checks, obstacle avoidance, survey planning and
coverage, telemetry sanitisation, the crop-AI adapter, the in-flight crop monitor,
disease marking, camera backend selection and reconnection, the API contract, the
companion-health endpoint, the frontend contract, and the AI module's preprocessing,
tiling, image-quality, label-strictness and result-shaping logic.

```bash
# unit + integration (what CI runs)
pytest tests/unit tests/integration -q

# lint
ruff check src tests

# local convenience
make install
make test
make lint
make run
make sim
```

The current tree passes **322 unit and integration tests** and a clean `ruff` run;
this is enforced by the GitHub Actions workflow in `.github/workflows/ci.yml`.

## Documentation

Focused guides live under [`docs/`](docs/README.md). The full index is in
[`docs/README.md`](docs/README.md):

- `docs/architecture.md` — system architecture and role split
- `docs/hardware.md` and `docs/hardware/` — hardware expectations and testing
- `docs/installation.md` — installation steps
- `docs/raspberry-pi-setup.md` — Pi setup
- `docs/pixhawk-setup.md` and `docs/pixhawk-usb-recovery.md` — flight-controller setup and recovery
- `docs/mavlink.md` — MAVLink configuration
- `docs/flight-modes.md` — flight-state guidance
- `docs/mission-planning.md` — mission planning and execution
- `docs/farm-surveying.md` — survey workflows
- `docs/boundary-mapping.md` — field mapping and boundary handling
- `docs/precision-landing.md` — landing behaviour
- `docs/obstacle-avoidance.md` — obstacle handling and safety constraints
- `docs/plant-disease-detection.md` — disease recognition workflow
- `docs/telemetry.md` — telemetry and monitoring
- `docs/safety.md` — safety policies
- `docs/troubleshooting.md` — troubleshooting and bench checks

## Contributing

Contributions are welcome. Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) for
the development setup, code conventions and the safety rules that every change
must respect, and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) for community
expectations.

- **Bugs / features:** use the GitHub issue forms.
- **Security:** report privately per [`SECURITY.md`](SECURITY.md).
- **Before pushing:** `ruff check src tests` and
  `pytest tests/unit tests/integration -q` must pass (CI runs both).

The companion application must never bypass ArduPilot's authority, and missing
hardware must stay visible as a degraded state rather than a false "ready".

## Citation

If you use this project in academic work, cite it using the metadata in
[`CITATION.cff`](CITATION.cff):

```bibtex
@software{agridrone2026,
  title  = {Autonomous Agricultural Drone with Wireless Charging for Smart Farming},
  author = {Nikhil, L. and Meni, Prashant and KeshavaKumar, B. and Upase, Saish Jagdish},
  year   = {2026},
  url    = {https://github.com/prashantmeni/Autonomous_agridrone_drone},
  license = {MIT}
}
```

## References

1. S. Sankaran et al., "Low-altitude, high-resolution aerial imaging systems for row and field crop phenotyping: A review," *European Journal of Agronomy*, vol. 70, pp. 112–123, 2015.
2. P. Tripicchio et al., "Towards smart farming and sustainable agriculture with drones," *IEEE Int. Conf. on Intelligent Environments*, 2015, pp. 140–143.
3. A.-K. Mahlein, "Plant disease detection by imaging sensors," *Plant Disease*, vol. 100, no. 2, pp. 241–251, 2016.
4. M. Tan and Q. V. Le, "EfficientNet: Rethinking model scaling for convolutional neural networks," *ICML*, PMLR vol. 97, pp. 6105–6114, 2019.
5. G. Jocher et al., "Ultralytics YOLOv5," GitHub repository.
6. S. Garrido-Jurado et al., "Automatic generation and detection of highly reliable fiducial markers under occlusion," *Pattern Recognition*, vol. 47, no. 6, pp. 2280–2292, 2014.
7. ArduPilot Development Team, *ArduPilot Documentation* — https://ardupilot.org/docs/
8. QGroundControl, *QGroundControl User Guide*.
9. MAVLink Developer Team, *MAVLink Developer Guide* — https://mavlink.io/en/
10. Raspberry Pi Ltd., *Raspberry Pi Documentation*.

The complete reference list appears in the project report.

## License

This project is released under the **MIT License**. See [`LICENSE`](LICENSE).

---

**Acknowledgement.** The team thanks Dr. Sanjay Jain (Principal, CMRIT),
Dr. Susheelkumar Sreedharan P (HOD, ECE) and project guide Dr. Parthasarathy P for
their support, and the maintainers of ArduPilot, MAVLink, Python, FastAPI and the
other open-source tools that made this implementation possible.

> This is a developing drone automation project whose safety model is intentionally
> conservative. It is structured for experimentation, local validation, SITL testing
> and real hardware bring-up. No real flight should be claimed without actual
> hardware and safety verification.
