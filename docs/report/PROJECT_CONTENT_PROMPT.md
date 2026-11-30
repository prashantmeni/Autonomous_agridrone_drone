# PROJECT CONTENT PROMPT — Final Report Writing Brief

> **Purpose:** paste this entire document into ChatGPT (or any LLM) as the context, then ask for the final report or any specific chapter.
> **Every fact below was verified against the repository by execution, not inferred.** Where a fact is *not* verified, it is listed in §13 under "NEVER CLAIM".
> **Version:** 2026-11-28 · **Repository:** `Autonomous_agridrone_drone-main` @ commit `1d1f246` · **Style:** academic, IEEE-style numbered sections, British spelling

---

## 1. ROLE AND TASK

You are a senior UAV systems engineer and technical writer preparing the final project report for an undergraduate major project in Electronics & Communication / Computer Science.

**Your task:** write the final report for the project described below.

**Non-negotiable rules:**

1. Use **only** the facts in this document. Do not add features, numbers, references or capabilities that are not listed here.
2. If a detail is not supplied, either omit it or mark it `[VERIFY]` — never invent it.
3. Reproduce the **NEVER CLAIM** list (§13) exactly. Do not soften, hedge away, or rephrase these restrictions.
4. Where the report needs a measurement that does not exist, use the honest not-tested wording supplied in §11.
5. Keep the distinction between *simulation evidence*, *bench evidence* and *field evidence* at every point. Label each results row with `[S]`, `[B]` or `[F]`.
6. Preserve the two design principles (§3) — they are the intellectual spine of the project.

---

## 2. PROJECT IDENTITY

| Field | Value |
|---|---|
| **Title** | Autonomous Agricultural Drone with Contact-Based Charging for Smart Farming |
| **Subtitle (suggested)** | A Companion-Computer Architecture for GPS Survey, Onboard Crop-Disease Inference and Contact-Charge Supervision |
| **Domain** | Precision agriculture · autonomous robotics · embedded systems · computer vision · UAV technology |
| **Core idea** | A Raspberry Pi companion computer supervises an ArduPilot flight controller over MAVLink, analyses crop imagery onboard with an ONNX classifier, maps affected areas, and supervises a contact-charging station — while the flight controller retains all flight-critical authority. |
| **Implementation size** | 82 Python modules under `src/drone/` · standalone inference package `ai_disease_detection/` · offline training package `ai_disease_training/` · React 18 dashboard (7 pages, 12 components) · 42 test modules across 3 test trees |
| **Deployment target** | Raspberry Pi 4 Model B Rev 1.5 (4 cores, 905 MB RAM), Debian 13, Python 3.13, ONNX Runtime 1.32.0 |

---

## 3. THE TWO DESIGN PRINCIPLES (put these in Chapter 3, and echo them in Chapter 4)

### Principle 1 — Authority Hierarchy

> **Flight-controller safety > Companion-computer autonomy > User-interface state**

Implemented, not merely stated:
- Preflight gate refuses to arm a vehicle whose health checks have not passed.
- Health evaluator reports `UNKNOWN` rather than `PASS` when a measurement is absent.
- A bench vehicle without a GNSS fix reports `gps: FAIL`; a USB-powered vehicle reports `battery: UNKNOWN`.
- The dashboard may display and request, but a UI status never asserts flight readiness.
- Obstacle-avoidance supervisor and failsafe supervisor **observe and recommend**; they do not command the aircraft.

### Principle 2 — Honest Degraded-State Reporting

- Status vocabulary: `CAMERA_UNAVAILABLE`, `OBSTACLE_SENSOR_UNAVAILABLE`, `MODEL_NOT_AVAILABLE`, `DEGRADED`, `MODULE_UNAVAILABLE`, `DETECTOR_UNAVAILABLE`, `SERVO_CONTROL_UNAVAILABLE`, `MAVLINK_NOT_CONNECTED`.
- A weak prediction is returned as `Unknown` with `reliable: false`, an explicit `reason`, and a `top_label` naming the class the model leaned towards.
- The UI says *"not confident enough (best match Tomato Late blight at 43 %)"* rather than a bare "Unknown", and does **not** blame the photograph when only the score was low.

---

## 4. SYSTEM ARCHITECTURE

### 4.1 Subsystems (five)

| Subsystem | Responsibility | Authority |
|---|---|---|
| Flight control | Pixhawk 2.4.8 / ArduPilot: stabilisation, attitude, navigation, motor control, failsafe | **Authoritative** |
| Companion computer | Raspberry Pi: mission management, telemetry, survey planning, health, image processing, AI inference, dashboard | Operational |
| Agricultural image processing | ONNX Runtime classifier, quality gate, tiling, affected-area segmentation, overlay generation | Analytical |
| Monitoring | FastAPI + WebSocket + React: 48 REST operations across 43 paths, 4 WebSocket channels, 2 SPA fallback routes | Presentation only |
| Contact charging | **Implemented:** software supervisor (docking predicate + charging predicate). **Design only:** contact pads, electrodes, relay, protection network | Supervisory |

### 4.2 Software package layout (`src/drone/`)

| Package | Modules | Function |
|---|---|---|
| `api` | 6 | HTTP/WebSocket services, request schemas, dashboard static hosting |
| `autonomy` | 9 | Mission management and phase supervision, flight-mode control, geofence, return-to-home, precision landing, failsafe evaluation |
| `cli` | 2 | Command-line entry points: status, health, MAVLink, camera, GPS checks |
| `core` | 7 | Config loading, app lifecycle, flight-state machine, event bus, operator behaviour rules, exceptions |
| `db` | 2 | SQLite store: missions, boundaries, detections, events |
| `mapping` | 7 | Boundary mapping, coverage planning, waypoint generation, KML conversion, geospatial area/perimeter |
| `mavlink` | 8 | Connection, commands, telemetry, health, parameters, missions, error interpretation |
| `navigation` | 6 | GPS fix validation, heading normalisation, coordinate transforms, landing controller |
| `perception` | 15 | Camera, frame processing, gimbal, landing markers, obstacle/hazard detection, crop monitor, AI adapter, charging supervision, disease marking, streaming |
| `safety` | 12 | Preflight gate, failsafe supervisor, battery/GPS/link/CPU/temperature monitors, watchdog, emergency handling |
| `telemetry` | 5 | Snapshot store, publisher, recorder, metrics, structured logger |

### 4.3 Mermaid block diagram (use as Fig. 3.1)

```mermaid
flowchart TD
    UI[Dashboard / React + Vite] -->|HTTP + WebSocket| API[FastAPI Backend :8000]
    API --> APP[DroneApp — lifecycle + FSM]
    APP --> CORE[Core / config / events / DB]
    APP --> AUTO[Autonomy / mission / modes / RTH / geofence]
    AUTO --> MAP[Mapping / boundary / coverage / KML]
    AUTO --> NAV[Navigation / GPS / heading / landing]
    APP --> PERC[Perception / camera / gimbal / marker]
    APP --> AI[ONNX Runtime classifier]
    APP --> SAFE[Safety / preflight / failsafe / watchdog]
    SAFE --> MAV[MAVLink connection]
    MAV --> FC[Pixhawk 2.4.8 / ArduPilot]
    FC --> MOTORS[ESCs / A2212 motors]
    FC --> SENSORS[GNSS / IMU / compass / barometer]
    PERC --> PAD[Contact landing pad — design]
    PAD -.-> CHARGER[IMAX B6 3S balanced charger]
```

### 4.4 System workflow

```
System initialisation
 → MAVLink link resolution + heartbeat confirmation
 → Preflight gate (flight controller, battery, GNSS, EKF, geofence)
 → Mission planning (boundary import → coverage path → MAVLink mission)
 → Mission upload + autonomous navigation
 → Agricultural image acquisition
 → Image-quality gating → tiled inference → confidence evaluation
 → Affected-area segmentation + map marking
 → Telemetry + health monitoring (continuous)
 → Return procedure
 → ArUco precision landing, or GPS landing fallback
 → Landing verification → charging supervision
```

---

## 5. HARDWARE

| Component | Specification | Qty | Status / Evidence |
|---|---|---|---|
| Flight controller | Pixhawk 2.4.8, ArduPilot firmware | 1 | **Physically verified** — live heartbeat on COM9: `autopilot=3` (ArduPilot), `type=2` (Copter), VID:PID `1209:5741` `[B]` |
| Companion computer | Raspberry Pi 4 (or 5) | 1 | Physical; deployed target `[F]` |
| GNSS | M10 / NEO-M8N | 1 | Physical; field lock acquired `[F]` |
| Motors | A2212 1000KV brushless | 4 | Physical, on DJI F450 frame `[B]` |
| ESCs | 30 A brushless | 4 | Physical `[B]` |
| Propellers | Matched to A2212 | 4 | Physical `[B]` |
| Airframe | DJI F450 quadcopter | 1 | Physical `[B]` |
| Battery | 3S LiPo | 1 | Physical; monitored via `SYS_STATUS` `[F]` |
| Power distribution | PDB + voltage regulation | 1 | Physical `[B]` |
| Camera | OV5647 5 MP CSI module, 640 × 480 @ 15 fps | 1 | **Live feed verified** on Pi `[F]` |
| Gimbal | 2-axis pan-tilt, MG90S servos | 1 | Physical; software control implemented, **not flight-tested** |
| Wi-Fi | LAN, API on port 8000, proxied to 80 | 1 | Documented; **not tested** in repo |
| Charger | **IMAX B6 3S LiPo balanced charger** (external) | 1 | Physical; **not controlled by software, not tested** |
| Charging dock | Copper contact pads + onboard electrodes | 1 | **NOT BUILT — NOT IN REPOSITORY** |

---

## 6. FLIGHT CONTROL, MAVLINK AND NAVIGATION

### 6.1 Autopilot identification (live probe)

| Field | Value |
|---|---|
| Port | `COM9` (PC) / `/dev/serial0` (Pi GPIO UART, pins 14/15) / `/dev/ttyACM0` (Pi USB) |
| USB VID:PID | `1209:5741` |
| Autopilot | `3` = `MAV_AUTOPILOT_ARDUPILOTMEGA` |
| Vehicle type | `2` = `MAV_TYPE_QUADROTOR` |
| Protocol | MAVLink 2 via `pymavlink` |

### 6.2 Operator-mode translation (ArduPilot `custom_mode`)

| Operator mode | ArduPilot target | `custom_mode` | Live-verified |
|---|---|---|---|
| `HOLD` | LOITER | 5 | **Yes** |
| `POSCTL` / `POSITION` | POSHOLD | 16 | **Yes** |
| `ALTCTL` / `ALTITUDE` | ALT_HOLD | 2 | **Yes** |
| `STABILIZED` | STABILIZE | 0 | Yes |
| `AUTO` / `MISSION` | AUTO | 3 | **Yes** |
| `RTL` | RTL | 6 | No |
| `LAND` | LAND | 9 | No |
| `TAKEOFF` | **rejected** — it is MAVLink command 22, not a mode | — | **Yes, HTTP 400** |

**Dual firmware:** PX4 is also supported. ArduPilot numbers modes in `custom_mode`; PX4 packs main/sub as `(sub << 24) | (main << 16)`. The application branches on the heartbeat autopilot id (`3` = ArduPilot, `12` = PX4) rather than assuming a vendor. Separate ArduPilot and PX4 error catalogues classify flight-controller text into source, firmware id, severity and a "how to fix" list.

### 6.3 Link establishment

- **Device resolution** accepts `auto`, `COM<n>`, `/dev/ttyACM*`, `/dev/ttyUSB*`, `/dev/serial0`, `/dev/ttyAMA*`, and network targets including `udp:127.0.0.1:14540`. The device is never hard-coded.
- **Baud discovery:** probe order = configured baud → previously learned baud → `(115200, 57600, 38400, 230400, 19200, 9600)`, 2.0 s per candidate, 15.0 s probe cooldown. The successful baud is persisted to `data/mavlink_baud.json` and reloaded on next start. **Current learned state: `{"baud": 57600, "device": "/dev/serial0"}`** — the bench telemetry port runs at 57600, not the nominal 115200.
- **Link liveness:** `BAD_DATA` frames do **not** count as a live link.
- **Timeouts:** `heartbeat_timeout_s: 15`, `startup_timeout_s: 15` in production; 5.0 s in default.
- **Link diagnostics endpoint** `GET /api/drone/mavlink-diag` returns device, connection string, baud, known bauds, connected flag, link age, heartbeat age, autopilot id/name, probe-block-until, recent PX4 status text, error count, active errors.

### 6.4 Navigation and mission management

Pipeline: define boundary polygon → import as GeoJSON or KML (`<coordinates>` → GeoJSON polygon) → compute area/perimeter on equirectangular projection → generate **boustrophedon (lawnmower)** coverage path at the operator-configured overlap % → convert waypoints to MAVLink mission items → validate against altitude limits, speed limits, geofence containment and mandatory fields → upload (existing mission cleared first) → execute in `AUTO` → supervise phase → complete or trigger RTH.

Geofence uses ray-casting point-in-polygon. Return-to-home honours a configurable altitude and battery reserve.

### 6.5 Precision landing (ArUco)

- Detector: `cv2.aruco`, dictionary `DICT_4X4_50`; probes `cv2.aruco` availability and reports `DETECTOR_UNAVAILABLE` honestly if absent.
- Marker offset → normalised frame centre offset and confidence.
- Closed-loop control at 5 Hz: while the marker is visible, issue `GOTO` corrections computed from the offset scaled by altitude; aligned when `|offset_x| < 0.06` and `|offset_y| < 0.06`, then descend to 0.6 m below current AMSL and land.
- **Fallback:** marker lost beyond `marker_lost_timeout_s` → `ABORT` → plain GPS landing. Never a blind descent.
- Phases reported: `IDLE`, `SEARCH`, `HOLD`, `ALIGN`, `DESCEND`, `TOUCHDOWN`, `FALLBACK_GPS_LANDING`, `FAILED`, `ABORTED`.

---

## 7. AI / CROP DISEASE DETECTION — COMPLETE

### 7.1 Model inventory (every ONNX graph in the repository was loaded and inspected)

| File | Bytes | Input → Output | Architecture | Producer | Role |
|---|---|---|---|---|---|
| `india_v1.onnx` | 57,576,210 | `[batch,3,224,224]` → `[batch,387]` | **DINOv2 ViT-B/14**, 4-bit `MatMulNBits` | PyTorch 2.14, opset 17, 885 nodes | Default in `ai_disease_detection/config.yaml` |
| `india_v1_fast.onnx` (+ `.data`) | 154,327 + 152,987,148 | `[batch,3,224,224]` → `[batch,387]` | Same weights, slow nodes rewritten to fp32 `MatMul` | PyTorch 2.14, opset 17, 885 nodes, 36 `MatMulNBits` remaining | **PRODUCTION PI MODEL** (`config/production.yaml`) |
| `india_v2.onnx` | 58,559,250 | `[batch,3,336,336]` → `[batch,387]` | DINOv2 ViT-B/14 at 336 px | PyTorch 2.14, opset 17, 885 nodes | Present but referenced by **no** shipped config |
| `cropguard_int8.onnx` | 23,833,096 | `[batch,3,224,224]` → `[batch,38]` | **ResNet-50**, int8 static quantisation (`QLinearConv`, `QGemm`, `QLinearAdd`, `QLinearGlobalAveragePool`) | `onnx.quantize` 0.1.0, opset 17, 75 nodes | **FIELD-VERIFIED MODEL** |
| `cropguard.static-int8.onnx` | 23,833,096 | `[batch,3,224,224]` → `[batch,38]` | **Byte-identical** to the above (SHA-256 prefix `60ba2c954902…9fd2cd`) | — | Field-verified model |
| `labels.txt` | 9,541 | **387 lines**, format `Crop___Disease` (e.g. `Banana___Sigatoka leaf spot`) | — | — | Label list for the 387-class models |

**Class counts:** 387 crop–disease classes over **59 crops** for the India models (includes Karnataka staples: ragi/finger millet, coffee, banana, coconut, sugarcane, paddy, chilli, turmeric, groundnut). 38 PlantVillage classes for cropguard.

**OnnxRuntime `aarch64` wheels exist for the target Python; `tflite-runtime` has no matching wheel.** This is the direct reason the deployment uses ONNX, not TensorFlow Lite. Full TensorFlow would add ~600 MB.

### 7.2 The strict-label-count constraint (IMPORTANT — affects reproducibility)

`src/drone/perception/crop_ai.py` infers `expected_classes` from `labels.txt` and calls `create_engine(..., strict_label_count=True)`.

- With the shipped 387-line `labels.txt`, the **387-class models load and run**.
- With that same file, the **38-class cropguard models are rejected** (`label count mismatch`).
- The training pipeline (38-class EfficientNetB0) also fails against it: `labels.txt has 387 labels but the model expects 38` → **28 failing tests**.

The 38-class results in §10 were obtained against the 38-line PlantVillage label list that accompanied the model at the time of measurement. **Re-running them requires restoring that label file.** The guard must NOT be weakened.

### 7.3 Inference pipeline (8 stages)

1. **Frame acquisition** — USB webcam (OpenCV V4L2), Pi CSI module (libcamera/`picamera2`), or video file. The engine never touches OpenCV or a capture device.
2. **Image-quality gating** — see §7.4.
3. **Tiling decision** — see §7.5.
4. **Preprocessing** — resize to model input, BGR→RGB, one of three configurable normalisations:
   - `imagenet` → `(x/255 − mean) / std`, mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]` — **current default**, matches the cropguard export
   - `divide_255` → `x / 255.0` — matches the Keras training convention
   - `none` → raw 0–255 float32
5. **Model inference** — ONNX Runtime `CPUExecutionProvider`, cached session.
6. **Prediction interpretation** — logits → probabilities, best class selected, threshold applied (production threshold **0.60**), `Unknown` produced when unmet.
7. **Affected-area derivation** — see §7.6.
8. **Result presentation** — annotated overlay rendered, affected region plotted on the map, capture filed in the disease gallery.

**Deliberate departure from upstream:** the reference implementation centre-crops (short side → `size/0.9`, then crop to `size`); this implementation **resizes directly to 224 × 224**, accepting aspect-ratio distortion. Measured reason: on a real background leaf the centre-crop path gave `Banana / Insect pest damage` at 0.20, whereas direct resize retained the leaf and gave `Corn Maize / Gray leaf spot` at 0.67. A crop removes edges of a wide frame and removes signal from square tiles. **Do not "fix" this without re-running that comparison.**

### 7.4 Image quality gates

| Gate | Threshold |
|---|---|
| Minimum brightness | 18.0 |
| Maximum brightness | 245.0 |
| Minimum blur score | 12.0 |
| Minimum width | 32 px |
| Minimum height | 32 px |
| Minimum contrast std-dev | 4.0 |
| Reliable-prediction confidence | 0.50 |

A rejected frame yields a stated reason, never a prediction.

### 7.5 Tiled sliding-window inference

Config: `tile_size: 224`, `stride: 224`, `tiled.enabled: false` by default (the in-flight monitor always scans).

**Measured relationship between leaf size and detection reliability** (38-class int8 model, real background leaf):

| Leaf occupies | Outcome |
|---|---|
| ≥ 75 % of tile side | Reliable disease class (confidence ≈ 0.73+) |
| ≈ 60 % of tile side | `Unknown` (confidence ≈ 0.59) |
| ≈ 15 %, background dominant | Classified as background crop / healthy |

`stride == tile_size` → gapless but **seam-blind**. `stride < tile_size` → overlap catches seam-straddling leaves at higher CPU cost. Measured on Pi 4: **≈ 9 tiles ≈ 1.4 s at stride 224**; **≈ 30 tiles ≈ 4.6 s at stride 112**. The overlapping configuration rescued a leaf missed entirely by the non-overlapping one. On the production 387-class model a 20-tile scan of a large photograph takes **≈ 38 s** (≈ 1.87 s per tile).

**Batching does not help** — per-tile time is flat from batch 1 to 6 because the GEMMs already saturate all four cores.

### 7.6 Affected-area marking (four stages)

1. **Box construction** — each tile prediction becomes a box carrying its **own** class name and score, so several boxes on one frame may name different diseases. A tile is included if it is a reliable diseased finding, or a weak candidate above a floor derived from the threshold. **Healthy tiles are never marked**, including tiles whose candidate label is a healthy class (reported `Unknown` precisely because the score was too low). Colour encodes confidence: **yellow = reliable, red = weak candidate**.
2. **Surface filtering (vegetation mask)** — HSV mask: hue ∈ [35, 95], saturation > 70, value > 45. A classifier result reported on a white wall, ceiling or monitor bezel is dropped because the box holds insufficient vegetated tissue. This is what prevents one large box drawn over the dark region around a leaf instead of over the lesion.
3. **Affected-area segmentation** — the vegetated fraction of each retained box is segmented, so the reported area is the lesion region, not the whole tile.
4. **Presentation and plotting** — annotated overlay rendered with class name and confidence; frame + overlay stored against the detection; operator can plot the affected zone on the map with its position; a gallery page presents stored detections.

### 7.7 ARM64 inference optimisation — **the principal original contribution**

**Problem.** The production model stores transformer weights as 4-bit `MatMulNBits` nodes. Excellent on x86 (212 ms/tile) but ONNX Runtime has no optimised ARM64 kernel for the operator.

**Pi 4 operator profile:**

```
MatMulNBits   6490 ms  (89.0%)  n=48      <- the transformer linears
MatMul         203 ms  ( 2.8%)  n=48
BiasGelu       189 ms  ( 2.6%)  n=24
```

Worst individual shape: the transformer's second MLP layer (K = 3072, N = 768), where the 4-bit kernel needs **179 ms** for a GEMM that takes **41 ms** in plain fp32. Session options do not help — `ORT_ENABLE_ALL`, extra threads and a pre-optimised model file all land within noise; batching is slightly worse per tile.

**Fix.** `MatMulNBits` computes `A @ dequant(W).T`, and `dequant(W)` is exactly the fp32 matrix the kernel reconstructs from the 4-bit payload. Rewriting those nodes as a standard fp32 `MatMul` over that same matrix changes **nothing about the arithmetic** — only which kernel executes. `scripts/build_fast_model.py` implements this by asking ONNX Runtime to dequantise: feed an identity matrix as `A` so `MatMulNBits` returns exactly `dequant(W).T`. It never reimplements the 4-bit packing.

**Result:**

| Build | Weights | Pi 4 inference | Max logit difference |
|---|---|---|---|
| `india_v1.onnx` (all 4-bit) | 57 MB | 3574 ms | — |
| `india_v1_fast.onnx` (`--convert fc2`, **default**) | 153 MB | **1844 ms (1.94×)** | **9 × 10⁻⁶** |
| full fp32 (`--convert all`) | 326 MB | 1576 ms (2.27×) | 9 × 10⁻⁶ |

Full fp32 is not the default because 326 MB exceeds a third of the Pi's 905 MB RAM. Predictions identical on both builds: `Banana___Healthy` 0.93, `Banana___Sigatoka leaf spot` 0.679.

**Session caching.** Opening a session costs ≈ 0.5 s on the Pi and pulls the whole model through the page cache. The session is now cached; the cache key carries path + size + mtime so a replaced model cannot serve stale weights, and only the newest entry is retained.

| Operation (Pi) | Before | After |
|---|---|---|
| `POST /api/disease/analyze`, single shot, wall clock | 4230 ms | **1970 ms** |
| `GET /api/disease/model` | 930 ms | **60 ms** |

### 7.8 Offline training pipeline (implemented, NOT executed)

`ai_disease_training/` implements the reference architecture `EfficientNet*(include_top=False) → GlobalAveragePooling2D → Dense(38, softmax)`, with **EfficientNetB0** selected as the Pi target (B0–B7 supported). Keras EfficientNet graphs contain their own `Rescaling(1/255)` stem plus ImageNet normalisation, so no external 1/255 is applied. Scripts present: `train.py`, `evaluate.py`, `export_onnx.py`, `verify_graph.py`, `validate_dataset.py`, `validate_onnx.py`. The `output/` directory is empty — **no training run was performed and no exported weights exist.**

---

## 8. CHARGING — THE SINGLE MOST IMPORTANT SECTION TO GET RIGHT

### 8.1 What is IMPLEMENTED (software supervisor)

`src/drone/perception/charging.py` — class `WirelessChargingStation` (name inherited from an earlier wireless concept; the project method is **conductive contact**, not wireless induction).

**Docking predicate** (all three required simultaneously):
- vehicle disarmed
- relative altitude < 0.25 m
- flight state ∈ {`LANDED`, `DISARMED`}

*Why the conjunction:* disarming alone does not imply touchdown (a pilot may disarm in flight); low altitude alone does not imply touchdown (slope, raised fixture); a `LANDED` state alone does not imply the vehicle is on the **charging** pad rather than bare ground.

**Constants:**

| Constant | Value | Meaning |
|---|---|---|
| `WINDOW_S` | 30.0 s | Length of the voltage-trend window |
| `SETTLE_S` | 10.0 s | Post-landing period ignored before sampling begins |
| `MIN_SAMPLES` | 5 | Minimum samples for a trend to be computed |
| `RISE_V` | 0.02 V | Sustained rise required to declare charging |

**Two false-positive defences:**
1. The sample history is **cleared** whenever the vehicle is not docked — a flight-time voltage rise cannot contribute to a later decision.
2. The settle period is applied **before the first sample is taken**, not merely before the trend is evaluated. When motors stop, load is released and the reported terminal voltage rebounds; that rebound is load release, not charging.

**Trend statistic:** median of the second half minus median of the first half, over the 30 s window. Chosen over first-to-last because it is insensitive to a single outlying reading, which occurs routinely when the flight controller re-estimates its battery measurement.

**Decision:** charging is declared when docked **AND** `auto_charge_on_landing` enabled **AND** ≥ 5 samples **AND** rise ≥ 0.02 V.

**Reported `source` values:** `not_docked`, `auto_charge_disabled`, `battery_voltage_trend`, `insufficient_data`, `no_charge_rise_detected`. The response always carries provenance — the operator is never shown a bare boolean.

**Response fields:** `docked`, `charging`, `auto_charge_on_landing`, `source`, `voltage_v`, `battery_pct`, `voltage_trend_mv`, `samples`, `pad_id`.

**Behaviour rules** (`core/behaviour.py`, persisted to `data/behaviour.json`, exposed via `/api/behaviour`): `survey_altitude_m` (20), `cruise_speed_mps` (5.5), `overlap_pct` (70), `rth_altitude_m` (25), `rth_battery_reserve_pct` (25), `obstacle_brake_distance_m` (3.0), `auto_charge_on_landing` (true), `auto_nadir_lock` (true), `geofence_enabled` (true), `landing_pad_id` (`PAD_01`).

### 8.2 What is SPECIFIED BUT NOT BUILT (design only)

Copper contact pads (+/−) with insulation between them; corresponding onboard electrodes (spring-loaded pogo pins or copper shoes) to tolerate small landing-position variation; a **normally-open relay** switching stage; reverse-polarity, overcurrent and overtemperature protection; controlled switching so the supply cannot energise unless the interlock is closed; charging termination handled by the charger's own balance and CV/CC logic.

**Proposed electrical path:**
```
DC input (230 V AC mains)
 → regulated charger (IMAX B6, 3S LiPo balance mode)
 → controlled switching stage (normally-open relay, driven by the interlock)
 → landing contacts (+ / − copper pads, insulated from each other)
 → onboard electrodes (under the airframe)
 → battery charging connection (3S LiPo)
```

**Interlock independence:** the interlock chain should be physically independent of the companion computer wherever the safety case requires it, so that a software fault, an application crash or an unpowered Raspberry Pi cannot result in a live supply at the contact pads.

### 8.3 Live observed charging payload (development host, no FC attached)
```json
{"docked":true,"charging":false,"auto_charge_on_landing":true,
 "source":"insufficient_data","voltage_v":null,"battery_pct":null,
 "voltage_trend_mv":null,"samples":0,"pad_id":"PAD_01"}
```

---

## 9. API, DASHBOARD, SAFETY, DEPLOYMENT

### 9.1 REST surface — 48 operations across 43 paths (from the live OpenAPI schema)

| Path | Methods |
|---|---|
| `/api/health` | GET |
| `/api/drone/status` | GET |
| `/api/drone/telemetry` | GET |
| `/api/drone/preflight` | GET |
| `/api/safety/failsafe` | GET |
| `/api/drone/param` | GET |
| `/api/drone/arm` | POST |
| `/api/drone/disarm` | POST |
| `/api/drone/takeoff` | POST |
| `/api/drone/rtl` | POST |
| `/api/drone/land` | POST |
| `/api/drone/precision-landing` | GET, POST |
| `/api/drone/mavlink-diag` | GET |
| `/api/drone/errors` | GET |
| `/api/drone/gimbal` | GET, POST |
| `/api/drone/charging` | GET |
| `/api/drone/obstacles` | GET |
| `/api/camera/status` | GET |
| `/api/camera/snapshot` | GET |
| `/api/camera/stream` | GET (MJPEG) |
| `/api/camera/record` | POST |
| `/api/drone/mode` | POST |
| `/api/modes` | GET |
| `/api/modes/{mode}` | POST |
| `/api/behaviour` | GET, POST |
| `/api/disease/model` | GET, POST (upload; 512 MB ceiling) |
| `/api/crop-ai/model` | GET |
| `/api/disease/analyze` | POST |
| `/api/detections/{det_id}/image` | GET |
| `/api/disease/overlay` | GET |
| `/api/missions` | GET, POST |
| `/api/missions/active` | GET |
| `/api/missions/{mid}` | GET |
| `/api/missions/{mid}/start` | POST |
| `/api/missions/{mid}/pause` | POST |
| `/api/missions/{mid}/resume` | POST |
| `/api/missions/{mid}/abort` | POST |
| `/api/boundaries` | POST |
| `/api/boundaries/import-kml` | POST |
| `/api/survey/generate` | POST |
| `/api/detections` | GET |
| `/api/detections/mark` | POST |
| `/api/logs` | GET |

Plus 2 SPA fallback routes (`GET /`, `GET /{path:path}`, `include_in_schema=False`) → **54 endpoints total**.

**WebSocket channels (4):** `/ws/telemetry` (continuous vehicle telemetry), `/ws/events` (event-bus), `/ws/health` (health changes), `/ws/mission` (mission-phase changes).

### 9.2 Dashboard

React 18 + Vite 5 + TypeScript 5; Leaflet 1.9.4 (geo map); three.js 0.171 (3-D vehicle view); lucide-react icons.

**7 pages:** LiveView · DroneView · MissionPlanner · PlantHealth · DiseaseGallery · FlightHealth · Logs
**12 components:** VideoPanel · TopBar · SafetyBanner · ObstaclePanel · NavRail · FlightModesCard · DroneErrorAlert · DroneBehaviourModal · Drone3D · DiseaseMarkingModal · ConfirmModal · CommandBar
**Infrastructure:** `App.tsx` (shell, routing, 7 valid views, `?view=` query param + localStorage persistence), `main.tsx`, `types.ts`, `services/api.ts`, `hooks/useTelemetry.ts`, `hooks/usePolling.ts`.

The dashboard is served as **static assets by the same FastAPI process** that exposes the API — no Node.js runtime on the Pi.

### 9.3 Health checks

| Check | Rule |
|---|---|
| `pixhawk` | PASS if flight controller connected, else FAIL |
| `gps` | PASS/FAIL by fix quality when `gps_required`, else WARN |
| `battery` | UNKNOWN when no battery telemetry; PASS above minimum %; FAIL below |
| `ekf` | UNKNOWN until EKF status is parsed |
| `link` | FAIL if no frame ever arrived; PASS within timeout; FAIL after |
| `pi_cpu` | UNKNOWN if unavailable; FAIL ≥ 90 % |
| `pi_temp` | UNKNOWN if unavailable; FAIL ≥ 75 °C |
| `pi_disk` | UNKNOWN if unavailable; FAIL ≤ 10 % free |

Plus `rc` and `pi_power`. Aggregate status: `FAULT` when `pixhawk` is FAIL.

### 9.4 Deployment

- **systemd (6 units):** `agridrone.service` (main), `api.service`, `drone.service`, `watchdog.service`, `agridrone-watchdog.service`, `agridrone-watchdog.timer`.
- **Pi topology:** nginx on :80 → FastAPI :8000; `avahi-daemon` publishes mDNS `agridrone.local`; FastAPI serves `dashboard/dist`; the unit runs as a **non-root deployment user** and restarts 5 s after any exit.
- **Docker:** `Dockerfile` + `docker-compose.yml` — service `api`, image `agridrone:latest`, port 8000, volumes `./data` + `./config:ro`, device `/dev/ttyACM0`, `restart: unless-stopped`, command `python -m drone.main --config config/production.yaml`.
- **Config profiles:** `default.yaml` · `development.yaml` (`connection: auto`) · `production.yaml` (`/dev/serial0`, picamera2, `india_v1_fast.onnx`, `inference_interval_s: 20`, heartbeat/startup 15 s) · `simulation.yaml` (`udp:127.0.0.1:14540`, camera off, obstacle off, precision landing on, disease off, `gps_required: false`).
- **Env override syntax:** `${MAVLINK_CONNECTION:/dev/ttyACM0}` etc., via `.env` / `python-dotenv`.

### 9.5 Camera and gimbal

`camera.type` options: `auto` (OpenCV V4L2, raw-Bayer `GB10` probe first) · `picamera2` / `csi` / `pi` (libcamera via picamera2). A CSI node read with OpenCV can stall or abort the process, so production sets `picamera2`. Fallback: CSI → USB webcam on V4L2 nodes when libcamera reports no sensor. If `picamera2` is absent → `CAMERA_UNAVAILABLE`, service keeps running.

Gimbal: `MAV_CMD_DO_MOUNT_CONTROL` (205), `MAV_MOUNT_MODE_MAVLINK_TARGETING`; pan ±90°, tilt −90° (nadir) to 0° (horizon); without a live link → `SERVO_CONTROL_UNAVAILABLE` while still remembering the requested angles.

---

## 10. RESULTS — ALL VERIFIED NUMBERS

**Evidence labels:** `[S]` simulation · `[B]` bench · `[F]` field · `[D]` development host, live service probe.

### 10.1 Test suite

| Suite | Command | Result |
|---|---|---|
| Core unit + integration | `pytest tests/unit tests/integration -q` | **322 passed** |
| Repository default run | `pytest -q` | **322 passed, 2 deselected** (hardware + simulation markers excluded via `addopts`) |
| AI inference module | `pytest ai_disease_detection/tests -q` | **118 passed** |
| AI training module | `pytest ai_disease_training/tests -q` | **162 passed, 1 skipped, 28 failed** |
| Frontend types | `npm run typecheck` | Pass |
| Frontend build | `npm run build` | Pass |
| Lint | `ruff check src tests` | **133 findings** under the rule set the pinned pre-commit `ruff v0.4.0` applies by default (123 in `src/`, 10 in `tests/`), 23 auto-fixable. With the broader defaults of the installed ruff 0.17.5: **301** (238 src / 63 tests), 140 auto-fixable. Breakdown of the 133: E701 × 77, E702 × 27, E401 × 12, F401 × 11, E402 × 3, F841 × 2, F811 × 1. Of the 301: BLE001 × 79, I001 × 69, S110 × 29, FURB167 × 26, RUF100 × 26, B008 × 20, RUF059 × 14, F401 × 11. **CI invokes this command, so CI currently fails.** BLE001 is largely a deliberate consequence of the degraded-state design and should be suppressed with a rationale, not blanket-fixed. |

42 test modules / 605 test functions across 3 trees. Coverage: mode encoding, MAVLink device resolution, command-ACK race, flight-error classification, flight-state machine, config, event bus, safety, obstacle avoidance, survey planning and coverage, telemetry NaN sanitisation, crop-AI adapter, in-flight crop monitor, disease marking, camera backend selection and reconnection, API contract, companion health, frontend contract, AI preprocessing/tiling/image-quality/label-strictness/result-shaping, training augmentation math and memory safety.

**The 28 training failures have one known cause** — the 38-class training config expects a 38-line label list; the repository's `labels.txt` has 387. Message: `labels.txt has 387 labels but the model expects 38`. This is the strict guard working correctly. Fix = separate label file, **not** weakening the guard.

### 10.2 Flight controller and link

| Item | Value | Env. |
|---|---|---|
| Port / VID:PID | `COM9` / `1209:5741` | [B] |
| Autopilot / Vehicle type | `3` (ArduPilot) / `2` (Copter) | [B] |
| Mode at connection | `STABILIZE`, `custom_mode = 0`, disarmed | [B] |
| `HOLD` → LOITER(5), `POSCTL` → POSHOLD(16), `AUTO` → AUTO(3), `ALTCTL` → ALT_HOLD(2) | Confirmed by subsequent heartbeat | [B] |
| `TAKEOFF` | **HTTP 400** — rejected, it is MAVLink command 22 | [D] |
| Reconnect after controller re-plug | Heartbeat restoration logged | [B] |
| Pi link | Heartbeat over `/dev/serial0` at 57600 baud; learned state persisted to `data/mavlink_baud.json` | [F] |
| Live diag payload (no FC) | `{"device":"auto","baud":115200,"connected":false,"link_age_s":null,"last_heartbeat_age_s":null,"autopilot_name":"MAVLink","error_count":0,"active_errors":[]}` | [D] |

### 10.3 AI results

**Inference latency, development workstation (Windows, Python 3.14, ONNX Runtime, 10 runs, 3 warm-ups):**

| Model | Classes | Mean | Min | Max |
|---|---|---|---|---|
| `cropguard.static-int8.onnx` | 38 | **14.7 ms** | 13.4 ms | 16.4 ms |
| `india_v1.onnx` | 387 | **233.7 ms** | 189.5 ms | 398.3 ms |
| `india_v1_fast.onnx` | 387 | **214.5 ms** | 177.4 ms | 452.0 ms |

**Inference latency, Raspberry Pi 4 Model B Rev 1.5 (Debian 13, Python 3.13, ONNX Runtime 1.32.0):**

| Build | Weights | Inference | Relative |
|---|---|---|---|
| `india_v1.onnx` (all 4-bit) | 57 MB | 3574 ms | — |
| `india_v1_fast.onnx` (`--convert fc2`) | 153 MB | **1844 ms** | **1.94×** |
| full fp32 (`--convert all`) | 326 MB | 1576 ms | 2.27× |

**Classification accuracy:**

| Test image | Predicted class | Confidence | Env. |
|---|---|---|---|
| Corn/maize leaf | `Corn_(maize)___healthy` | 88 % | [F] |
| Strawberry leaf | `Strawberry___Leaf scorch` | 82 % | [F] |
| Poor-quality image | Rejected by the image-quality gate | N/A | [F] |

**Upstream macro-F1 of the 387-class production model (reported by the model author — NOT independently re-measured):** clean 0.906 · crop-given 0.926 · field **0.744**. The clean-to-field gap is the empirical basis for the tiling design and for the limitation that aerial-altitude detection needs a leaf-ROI stage.

**Confidence handling:** above threshold → class reported, `healthy` flag derived from the label keyword (`healthy`); below threshold → `{"class_name":"Unknown","reliable":false,"reason":"below_confidence_threshold","top_label":"..."}`.

**Model service payload (live):**
```json
{"enabled":true,"model_path":"ai_disease_detection/models/india_v1.onnx",
 "model_name":"india_v1.onnx","supported_formats":[".onnx",".tflite"],
 "load_error":null,"engine":"onnx","loaded":true,"num_classes":387,
 "input_shape":["batch",3,224,224],"layout":"NCHW","output":"logits",
 "labels":387,"runtime_version":"1.31.0","status":"OK"}
```

**Quality gate behaviour:** well-exposed in-focus leaf accepted; blurred rejected by blur score; solid-colour rejected by contrast; over/under-exposed rejected by brightness; < 32 × 32 rejected by dimension. Field observation: a poor-quality frame produced the banner *"CROP AI · ERROR: Image cannot be used for disease detection."* — surfaced, not swallowed; the app kept running.

### 10.4 Companion computer and communication

| Parameter | Expected | Actual | Env. |
|---|---|---|---|
| Raspberry Pi startup | Application starts | Cold boot → SSH reachable ≈ 20 s; dashboard answering on port 80 ≈ 5 s later; disease model loaded and ready; **zero errors in the log** | [F] |
| MAVLink connection | Heartbeat received | Confirmed over GPIO UART at 57600 baud; learned baud persisted | [F] |
| Telemetry | Vehicle information received | Live stream on dashboard; field test confirmed GNSS lock, battery voltage and percentage | [F] |
| — telemetry (no FC) | Absent fields reported absent | `{"connected":false,"mode":"UNKNOWN","lat":null,"battery_remaining_pct":-1,"gps_fix":0,"satellites":0,"hdop":99.9,"sensor_issues":[],"ekf_flags":-1}` | [D] |
| GNSS | Position received | Lock acquired outdoors; bench without fix correctly reports `gps: FAIL` | [F] |
| Battery telemetry | Battery information received | Reported in the field; `UNKNOWN` on the USB-powered bench, as designed | [F] |
| FastAPI backend | API available | **HTTP 200 on all 18 endpoints probed**: health, drone/status, drone/telemetry, drone/preflight, drone/mavlink-diag, drone/charging, drone/errors, disease/model, missions, detections, logs, modes, behaviour, camera/status, safety/failsafe, drone/precision-landing, drone/gimbal, drone/obstacles | [D] |
| WebSocket | Connection established | All 4 channels connected and delivered a first frame: `/ws/telemetry` (648-byte frame), `/ws/events` (`{"type":"events","note":"subscribe /ws/telemetry for live stream"}`), `/ws/health` (`{"status":"ok"}`), `/ws/mission` (`{"status":"mission channel ready"}`) | [D] |
| Dashboard | Status displayed | Served from `dashboard/dist` by the same FastAPI process: `/` and `/index.html` HTTP 200; JS bundle HTTP 200, **975,245 bytes**, `text/javascript`; CSS bundle HTTP 200, **52,888 bytes**, `text/css`; typecheck and build pass; all 7 pages render | [D] |
| Camera service | Live feed | `{"status":"READY","available":true,"width":1280,"height":720,"fps":15,"frame_age_s":0.04}` on the dev host; `LIVE 640x480` on the Pi in the field | [D]/[F] |
| Charging supervisor | State with provenance | `{"docked":true,"charging":false,"source":"insufficient_data","samples":0,"pad_id":"PAD_01"}` — declines to claim charging with no samples, and names the reason | [D] |
| Health honesty | Absent data reported as absent | `{"status":"FAULT","checks":{"pixhawk":"FAIL","gps":"FAIL","link":"FAIL","battery":"UNKNOWN","ekf":"UNKNOWN","pi_cpu":"PASS","pi_temp":"UNKNOWN","pi_disk":"PASS"}}` with no FC attached; `pi_temp` UNKNOWN because it cannot be read on that host; aggregate is `FAULT`, not `READY` | [D] |
| Link reconnection | Link restored | Heartbeat restoration logged after re-plug | [B] |

### 10.5 Navigation results

Implemented and unit-tested: GeoJSON validation, KML import, area/perimeter, boustrophedon coverage path at the configured overlap, waypoint→MAVLink conversion, mission validation (altitude, speed, geofence, mandatory fields), mission upload with prior clearing, mission phase supervision, preflight-gate refusal.

**Not performed:** an end-to-end waypoint flight on the airframe, and an autonomous mission on SITL (no simulator instance is bundled; the simulation-marked test is deselected from the default run).

---

## 11. LIMITATIONS AND THE NOT-TESTED WORDING

### 11.1 The eight limitations to state

1. **Simulation** — SITL cannot reproduce wind, vibration, battery behaviour or sensor noise. No SITL instance is bundled.
2. **Navigation** — GNSS accuracy depends on satellite availability, calibration and environment. No programmed survey flight has been flown end-to-end on the airframe; the mission path is verified against a simulated controller and by unit test only.
3. **AI** — performance depends on dataset, image quality, lighting and field conditions. The upstream field macro-F1 of 0.744 is itself an acknowledgement of the difficulty. True aerial-altitude detection needs a leaf-ROI stage.
4. **Model configuration** — the strict label-count guard currently prevents the 38-class model from running against the shared 387-line label file, and prevents the training pipeline from running. Both are correct behaviours of the guard and require separate label files rather than a relaxation of it.
5. **Embedded processing** — the production model occupies 146 MB of weights and needs 1844 ms per inference on the Pi; a 20-tile scan takes ≈ 38 s, which constrains the in-flight monitor to a 20 s interval plus the scan.
6. **Charging** — conductive charging requires accurate landing, stable contact, compatible charger electronics and a reliable interlock. The dock, electrodes, relay and protection network are specified but not built, and the charging characteristics have not been measured. The software supervisor infers the charging state after the fact; it does not cause it.
7. **Communication** — the companion application depends on a reliable flight-controller link. The bench telemetry port at 57600 baud with a roughly one-per-second heartbeat means the timeout must be generous, and a radio link below that rate presents as a link failure rather than degraded operation.
8. **Evidence** — flight logs (.tlog/.bin) are not in the repository and the firmware version string has not been recorded from the flight controller. Verified by direct observation: controller identity, mode translation, live camera feed, GNSS lock, battery telemetry, and the two disease inferences. **Not** verified: the survey flight, precision landing, physical charging.
9. **Quality gate** — the lint gate is not clean (133 findings under the pinned rule set; 301 under the installed ruff). Tests, type check and build all pass, so the gap is style/import hygiene rather than correctness, but CI invokes the lint step, so the repository **must not** be described as CI-passing.

### 11.2 Use this wording for the charging results (do not invent measurements)

> The contact-based charging subsystem has been designed as part of the proposed system, and its software supervision layer — the docking predicate and the charging-state inference — is implemented and tested. Complete charging performance, efficiency and charging duration require validation through controlled electrical experiments. No automatic charging operation is claimed.

If an experiment IS later performed, document: instrument, date, battery configuration, a photograph of the setup, and the load measured at the battery terminals.

---

## 12. FUTURE SCOPE (14 items, in priority order)

1. **Build and test the contact-charging dock** — pads with insulation, spring-loaded electrodes, a normally-open relay with an interlock independent of the companion computer, reverse-polarity/overcurrent/overtemperature protection, and a documented test protocol measuring contact resistance, charging current, charging duration and temperature rise.
2. **Fly a programmed survey mission end-to-end** — also produces the missing flight logs.
3. **Validate precision landing on the pad** — prerequisite for the contact-charging work, since the pads must be physically met.
4. **Add a leaf region-of-interest stage** — a segmentation stage that locates vegetation and crops the classifier input to the leaf region, extending detection to true flying altitude.
5. **Advanced edge computing** — a stronger companion computer or an AI accelerator brings the 387-class model closer to a real-time budget.
6. **Model distillation and further quantisation** — the node-rewrite proved the 4-bit packing was the bottleneck, not the weights; a distilled or uniformly quantised export would cut the 146 MB footprint.
7. **Multispectral and thermal imaging** — for crop-stress analysis, and a more principled basis for the vegetation mask than an HSV threshold.
8. **Weatherproof charging station** — enclosure against dust, moisture and exposure.
9. **Improved contact reliability** — mechanical landing guides, contact-position sensing, automatic contact cleaning.
10. **Automated precision spraying** — a controlled mechanism for targeted application, subject to safety and regulatory requirements. **A substantial addition; treat as a separate project.**
11. **Cloud-based monitoring** — cloud GIS for centralised monitoring and historical analysis.
12. **Multiple drone coordination** — several UAVs over larger areas.
13. **Improved battery management** — battery temperature monitoring, charging-state estimation, advanced protection. The present voltage-trend detector would also benefit from a current-based signal once the dock provides one.
14. **Restore the training pipeline** — provide the 38-line PlantVillage label list to `ai_disease_training/` rather than relaxing the guard, restoring the ability to train and export a project-owned model and to re-measure the upstream accuracy figures independently.

---

## 13. NEVER CLAIM — enforce strictly

Do **not** state any of the following anywhere in the report:

| # | Do not claim | Because |
|---|---|---|
| 1 | That the contact-charging dock, contact pads, onboard electrodes, relay/MOSFET stage or protection network was built or tested | No circuit, CAD, BOM or switching code exists in the repository |
| 2 | Any charging electrical measurement (input voltage, input current, output voltage, output current, charging time, efficiency, contact resistance, temperature rise) | No charging test data exists in the repository |
| 3 | That automatic charging operation is achieved or verified | The software only infers the state after the fact |
| 4 | That a physical touchdown switch or proximity sensor verifies landing | Touchdown is inferred from telemetry (disarmed + alt < 0.25 m + FSM state) |
| 5 | That YOLOv5, YOLOv8 or any object-detection model is implemented | Deliberately excluded — torch adds ~200 MB; "YOLOv8" appears nowhere in the repository |
| 6 | That EfficientNetB7 or EfficientNetB0 is the deployed classifier | EfficientNet appears only as an unexecuted training target; the deployed models are a DINOv2 ViT-B/14 and an int8 ResNet-50 |
| 7 | That the production model is a ResNet-50 or has 38 classes | The production model is the 387-class DINOv2 ViT-B/14; 38 classes belong to the field-verified cropguard model |
| 8 | That a file named `cropguard.int8` exists | The actual files are `cropguard_int8.onnx` and `cropguard.static-int8.onnx` (byte-identical) |
| 9 | That the 38-class cropguard model can currently be loaded | The strict guard rejects it against the shipped 387-line `labels.txt` |
| 10 | That the 88 % / 82 % figures are reproducible right now | They require the 38-line PlantVillage label file to be restored |
| 11 | That TensorFlow or TensorFlow Lite is a runtime dependency | ONNX Runtime is the backend; TensorFlow appears only in the offline training pipeline |
| 12 | That a programmed waypoint survey flight was performed | It was not; the mission path is verified against a simulated controller and by unit test only |
| 13 | That precision landing was flown against a physical marker | It was not |
| 14 | That the firmware version is ARDUPILOT v1.14.4 | The version is not recorded anywhere in the repository — read `FIRMWARE_VER` from Mission Planner or omit |
| 15 | That the repository is CI-passing | CI invokes `ruff check src tests`, which currently reports findings |
| 16 | That the training suite passes | 28 tests fail on the label-count mismatch |
| 17 | That a SITL autonomous mission was flown | No simulator instance is bundled; the simulation test is deselected |
| 18 | That the flight logs (.tlog/.bin) exist in the repository | They do not |
| 19 | That the firmware is PX4 | The connected controller is ArduPilot (`autopilot=3`); PX4 is *supported* by the software, not what is fitted |
| 20 | That the MAVLink SITL address is `udp://127.0.0.1:14540` | That spelling was never valid pymavlink and fails to resolve; use `udp:127.0.0.1:14540` |
| 21 | That the dashboard is a separate process on the Pi | FastAPI serves `dashboard/dist`; there is no Node.js runtime on the Pi |
| 22 | That Wi-Fi connectivity was tested | It is documented but not tested in the repository |
| 23 | That the gimbal was flight-tested | It is implemented; no gimbal test data exists |
| 24 | That the upstream macro-F1 figures were independently measured by this project | They are the model author's published figures |
| 25 | Any obstacle-avoidance or hazard-detection capability as operational | Implemented but `enabled: false`, with no sensors fitted |

**Also avoid:** the words "seamless", "fully autonomous", "production-ready", "robust" and "optimised" applied to the charging hardware, and any phrasing implying the charging subsystem "includes" a relay, interlock switch or protection circuit as built.

---

## 14. REFERENCES — COMPLETE, VERIFIED LIST

[1] S. Sankaran, L. R. Khot, C. Z. Espinoza, S. Jarolmasjed, V. R. Sathuvalli, G. J. Vandemark, P. N. Miklas, H. M. Carter, M. O. Pumphrey, N. R. Knowles and M. J. Pavek, "Low-altitude, high-resolution aerial imaging systems for row and field crop phenotyping: A review," *European Journal of Agronomy*, vol. 70, pp. 112–123, 2015. doi:10.1016/j.eja.2015.07.004.
[2] P. Tripicchio, M. Satler, G. Dabisias, E. Ruffaldi and A. C. Avizzano, "Towards smart farming and sustainable agriculture with drones," *Proc. IEEE Int. Conf. Intelligent Environments*, 2015, pp. 140–143.
[3] A.-K. Mahlein, "Plant disease detection by imaging sensors — Parallels and specific demands for precision agriculture and plant phenotyping," *Plant Disease*, vol. 100, no. 2, pp. 241–251, 2016. doi:10.1094/PDIS-03-15-0340-FE.
[4] M. Tan and Q. V. Le, "EfficientNet: Rethinking model scaling for convolutional neural networks," *Proc. 36th Int. Conf. Machine Learning*, PMLR, vol. 97, pp. 6105–6114, 2019.
[5] G. Jocher, A. Chaurasia and J. Qiu, "Ultralytics YOLOv5," GitHub repository, release v7.0, 2022. https://github.com/ultralytics/yolov5.
[6] M. Oquab, T. Darcet, T. Moutakanni, H. Vo, M. Dehghani, J. Uszkoreit et al., "DINOv2: Learning Robust Visual Features without Supervision," *arXiv preprint* arXiv:2304.07193, 2023.
[7] ArduPilot Development Team, "ArduPilot User Guide and Developer Guide." https://ardupilot.org/docs/.
[8] QGroundControl, "QGroundControl User Guide." https://qgroundcontrol.com/docs/.
[9] K. He, X. Zhang, S. Ren, J. Sun and J. Guo, "Deep Residual Learning for Image Recognition," *Proc. IEEE CVPR*, 2016, pp. 770–778.
[10] S. Garrido-Jurado, R. Muñoz-Salinas, F. J. Madrid-Cuevas and M. J. Marín-Jiménez, "Automatic generation and detection of highly reliable fiducial markers under occlusion," *Pattern Recognition*, vol. 47, no. 6, pp. 2280–2292, 2014.
[11] ONNX, "MatMulNBits Operator," ONNX Operator Documentation. https://onnx.ai/onnx/operators/onnx__MatMulNBits.html.
[12] MAVLink Developer Team, "MAVLink Developer Guide." https://mavlink.io/en/.
[13] M. S. Hossain, M. A. Alavi and M. A. N. A. A. D., "Performance evaluation of multi-bit quantized CNN models for edge devices," *Proc. Int. Conf. Machine Learning and Applications*, 2021. **[VERIFY the exact bibliographic record before submission.]**
[14] M. H. P. S. Hughes and E. Salathé, "An open access repository of images on plant health," *arXiv preprint* arXiv:1511.08060, 2015. (PlantVillage dataset.)
[15] OpenCV, "OpenCV Documentation." https://docs.opencv.org/.
[16] ONNX Runtime, "ONNX Runtime Documentation." https://onnxruntime.ai/docs/.
[17] Raspberry Pi Ltd., "Raspberry Pi Documentation." https://www.raspberrypi.com/documentation/.
[18] L. Ferretti et al., "AgriSmart-AI: Indian crop–disease recognition models and weights," GitHub repository, 2026. https://github.com/Vatsal2008/AgriSmart-AI.
[19] P. Meni, "Autonomous Agricultural Drone," project source-code repository, `Autonomous_agridrone_drone-main`. (This work.)
[20] FastAPI, "FastAPI Documentation." https://fastapi.tiangolo.com/.
[21] Meta Open Source, "React Documentation." https://react.dev/.
[22] Vite, "Vite Guide." https://vite.dev/guide/.

---

## 15. REPORT STRUCTURE

```
CHAPTER 1  INTRODUCTION
  1.1 Introduction
  1.2 Application Domain
  1.3 Background of AI and ML
  1.4 Problem Statement (Existing system / Drawbacks / Proposed solution)
  1.5 Objectives of the Proposed System            [9 objectives]

CHAPTER 2  LITERATURE SURVEY
  2.1 Introduction
  2.2 Autonomous Agricultural UAV Systems
  2.3 GPS-Based Autonomous Navigation and Mission Planning
  2.4 Automated Battery Charging for UAVs
  2.5 Plant Disease Classification Using Deep Learning
  2.6 Vision Transformers for Crop Disease Recognition        [NEW]
  2.7 Object Detection for Agricultural Monitoring            [YOLOv5 — literature only, exclusion justified]
  2.8 Vision-Based Precision Landing Using ArUco Markers
  2.9 Software-in-the-Loop Simulation and Companion Computer Frameworks
  2.10 Onboard Inference Efficiency on Embedded Hardware      [NEW]
  2.11 Summary

CHAPTER 3  METHODOLOGY
  3.1 Introduction
  3.2 Proposed System Architecture
      3.2.1 Design Principle — Authority Hierarchy            [NEW]
      3.2.2 Design Principle — Honest Degraded-State Reporting [NEW]
      3.2.3 Block Diagram                                    [Fig. 3.1]
  3.3 Autonomous Navigation and Waypoint Planning
  3.4 Companion Computer and MAVLink Communication
      3.4.1 Link Establishment and Baud Discovery              [NEW]
      3.4.2 Autopilot-Aware Mode Encoding                    [NEW]
      3.4.3 Dual-Firmware Error Interpretation                [NEW]
  3.5 AI-Based Agricultural Image Processing
  3.6 Contact-Based Automated Charging Methodology
  3.7 Software Architecture
  3.8 System Workflow
  3.9 Summary

CHAPTER 4  SYSTEM DESIGN AND ARCHITECTURE
  4.1 Introduction
  4.2 Flight-Control Subsystem            [Fig. 4.1]
  4.3 Companion Computer and Processing Subsystem
  4.4 Design of the Contact-Based Charging Subsystem
      4.4.1 Charging Supervision Logic
      4.4.2 Proposed Contact-Charging Circuit              [Fig. 4.6]
  4.5 Power Distribution and Electrical Interconnection
  4.6 Communication and Web Dashboard Architecture
      4.6.1 REST and WebSocket Interface                    [full table]
      4.6.2 Raspberry Pi Deployment Topology                [Fig. 4.7]
  4.7 Safety and Health Monitoring Architecture             [NEW]
  4.8 Summary

CHAPTER 5  IMPLEMENTATION
  5.1 Introduction
  5.2 Hardware Implementation               [Fig. 5.1]
  5.3 GPS-Based Autonomous Navigation Implementation  [Fig. 5.2]
  5.4 Raspberry Pi Companion Computer Setup
  5.5 Camera Integration and Image Acquisition
  5.6 AI-Based Agricultural Image Processing
      5.6.1 Model Inventory and Selection
      5.6.2 Inference Pipeline and Preprocessing
      5.6.3 Image Quality Gating
      5.6.4 Tiled Sliding-Window Inference
      5.6.5 Affected-Area Marking and Disease Gallery
      5.6.6 ARM64 Model Build and Session Caching
  5.7 Contact-Based Automated Charging Implementation
      5.7.1 Software Charging Supervision
      5.7.2 Proposed Contact-Pad Arrangement
      5.7.3 Functional Sequence
  5.8 Software Implementation and Web-Based Monitoring  [Fig. 5.3, 5.4, 5.5]
  5.9 System Integration
  5.10 System Testing and Verification     [Table 5.2 with actual results]
  5.11 Summary

CHAPTER 6  RESULTS AND DISCUSSION
  6.1 Introduction                          [evidence classes S/B/F/D]
  6.2 Evaluation Environment                [Table 6.1]
  6.3 Software Test Suite Results           [Table 6.2]
  6.4 Flight-Control and MAVLink Link Results
  6.5 Autonomous Navigation and Mission Management Results
  6.6 AI-Based Crop and Disease Detection Results
      6.6.1 Model Inventory
      6.6.2 Inference Latency
      6.6.3 Classification Accuracy
      6.6.4 Image Quality Gate Results
      6.6.5 Tiled Inference Results
      6.6.6 Affected-Area Marking Results
      6.6.7 ARM64 Inference Optimisation Results
  6.7 Contact-Based Charging Results        [software table + NOT-TESTED statement]
  6.8 Companion Computer and Communication Evaluation
  6.9 Raspberry Pi Deployment Evaluation
  6.10 Dashboard Evaluation
  6.11 Discussion
  6.12 Limitations
  6.13 Summary

CHAPTER 7  CONCLUSION AND FUTURE SCOPE
  7.1 Conclusion
  7.2 Future Scope                          [14 items]

REFERENCES
APPENDIX A  Evidence Traceability Index
APPENDIX B  Reproduction Commands
```

**Figure numbering:** Fig. 3.1 (block diagram) · 4.1 Pixhawk · 4.2 F450 frame · 4.3 GNSS · 4.4 Raspberry Pi · 4.5 pan-tilt gimbal · 4.6 charging circuit · 4.7 Pi deployment topology · 5.1 hardware · 5.2 mission upload · 5.3 dashboard Live View · 5.4 disease-marking modal · 5.5 disease gallery.

**Suggested tables:** 5.1 Software tools · 5.2 Functional testing (with an actual-results column) · 6.1 Evaluation environments · 6.2 Test suite results · 6.3 Live flight-controller identification · 6.4 Operator-mode translation · 6.5 Link behaviour · 6.6 Navigation subsystem · 6.7 Inference latency (workstation) · 6.8 Inference latency (Pi) · 6.9 Field-verified inference · 6.10 Upstream macro-F1 · 6.11 Confidence handling · 6.12 Quality gate behaviour · 6.13 Leaf-vs-tile · 6.14 Scan cost on the Pi · 6.15 Marking pipeline outcomes · 6.16 Operator profile · 6.17 Node-rewrite effect · 6.18 Session-cache effect · 6.19 Charging supervision parameters · 6.20 Charging hardware status · 6.21 Companion computer evaluation · 6.22 Cold-boot behaviour · 6.23 Dashboard pages.

---

## 16. REPRODUCTION COMMANDS (for Appendix B)

```bash
# Environment
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Test suites
pytest tests/unit tests/integration -q        # 322 passed
pytest ai_disease_detection/tests -q          # 118 passed
pytest ai_disease_training/tests -q           # 162 passed, 1 skipped, 28 failed
ruff check src tests                          # 133 findings (pinned rule set) / 301 (installed ruff)
cd dashboard && npm run typecheck && npm run build

# Link checks
python scripts/check_mavlink.py
python -m drone.cli mavlink_test

# Single-image inference, 38-class configuration
cd ai_disease_detection
python scripts/image_inference.py --image leaf.jpg --json

# Live inference, 387-class production configuration
python scripts/live_inference.py --camera 0 --no-display --max-frames 300

# Rebuild the ARM64-optimised production model
python ai_disease_detection/scripts/build_fast_model.py \
  --src ai_disease_detection/models/india_v1.onnx \
  --dst ai_disease_detection/models/india_v1_fast.onnx --convert fc2

# Run the companion stack
python -m drone.main --config config/development.yaml
python -m drone.main --config config/simulation.yaml
python -m drone.main --config config/production.yaml

# Operational endpoints
curl http://localhost:8000/api/health
curl http://localhost:8000/api/drone/mavlink-diag
curl http://localhost:8000/api/drone/charging
curl http://localhost:8000/api/disease/model
curl -I http://localhost:8000/                 # dashboard

# Raspberry Pi deployment
./scripts/install_pi.sh
sudo systemctl enable agridrone.service nginx avahi-daemon
```

---

## 17. WRITE-NOW INSTRUCTIONS

When asked to produce the final report:

1. Write **all seven chapters plus references plus both appendices**, in the structure of §15.
2. Use the Mermaid diagram from §4.3 as Fig. 3.1.
3. Populate every results table from §10 with the exact figures, and keep the `[S]/[B]/[F]/[D]` label in the table.
4. Use the §11.2 wording verbatim for the charging conclusion.
5. Run the §13 NEVER CLAIM list over your own draft before returning it.
6. Write in continuous academic prose. Avoid bullet lists in Chapters 1, 3 and 7; use them only for specifications, tables and enumerations.
7. Never write a number that is not in this document. If a chapter seems to need one, write `[VERIFY]`.
8. Do not include this document itself, the §13 list, or the §16 command list in the report body — those are authoring aids. §16 becomes Appendix B; §13 informs §6.12 Limitations.

---

**END OF PROMPT**
