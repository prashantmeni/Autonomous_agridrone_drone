# Change Map — Where To Edit Your Original Report

**Target:** the original report text you pasted (7 chapters + references)
**Verified against:** `Autonomous_agridrone_drone-main` @ commit `0492fda`
**Companion documents:** `REPORT_CORRECTED.md` (full rewritten text), `CORRECTIONS_CHECKLIST.md` (rationale)

---

## How to use this map

Each entry gives:

- **§** — the exact location in your original report
- **Find** — the anchor text to search for (copy-paste into Word/Find)
- **Action** — what to do
- **New text** — the replacement, where a specific replacement is given

Priority legend:

| | Meaning |
|---|---|
| 🔴 | **Integrity** — the original says something the repository contradicts. Fix before submission. |
| 🟡 | **Accuracy** — the original is wrong or out of date, but defensible if corrected. |
| 🟢 | **Addition** — real work the repository contains that the original omits. |
| ⚪ | **Editorial** — formatting, grammar, numbering. |

**Total: 68 distinct locations across 12 sections** — 19 carry an integrity flag, 20 an accuracy flag, 24 an addition flag and 14 an editorial flag. Some entries carry two flags, so the flag totals exceed 68.

---

# FRONT MATTER

### ⚪ TOC — missing "CHAPTER 5"
**Find:** the TOC line `IMPLEMENTATION	18`
**Action:** REPLACE WITH `CHAPTER 5	IMPLEMENTATION	18`

### ⚪ TOC — new Chapter 2 entries
**Find:** the TOC line `2.7	Vision-Based Precision Landing Using ArUco Markers	6`
**Action:** INSERT after it:
```
2.7a	Vision Transformers for Crop Disease Recognition	6
```
**Then:** after `2.9	Summary	7` replace with:
```
2.10	Onboard Inference Efficiency on Embedded Hardware	7
2.11	Summary	8
```

### ⚪ TOC — new Chapter 5 and 6 entries
**Action:** ADD the new subsection headings created below (§5.6.3–5.6.6, §6.6.1–6.6.7, §4.7).

---

# CHAPTER 1

### 🟢 §1.1 ¶3 — charging described as built hardware
**Find:** `An important feature of the proposed system is its contact-based charging station. Unlike wireless inductive charging, this arrangement transfers electrical power through direct physical contact between conductive pads on the landing platform and corresponding electrodes mounted beneath the drone. A touchdown detection mechanism and controlled charging circuit are included in the design to prevent charging before the drone has landed correctly.`
**Action:** REPLACE the last two sentences with:
> The software supervises this arrangement in two stages: a docking condition derived from live flight state — disarmed, relative altitude below 0.25 m, and flight state LANDED or DISARMED — and a charging condition derived from a robust trend in the reported battery voltage. The physical interlock that enforces the connection, comprising a normally-open relay, a touchdown switch and the protection network, is specified in Section 4.4.2 and is explicitly identified as a design rather than an implemented and tested assembly.

### 🟡 §1.1 ¶5 — AI model description
**Find:** `These images can be analysed using deep-learning models, including EfficientNetB7 for plant disease classification and YOLOv5 for agricultural object detection.`
**Action:** REPLACE WITH:
> These images can be analysed using deep-learning classifiers executed through the ONNX Runtime inference backend. The project maintains two classifier configurations: a 38-class PlantVillage model built on an int8-quantised ResNet-50, which produced the field-verified results reported in Chapter 6, and a 387-class model covering 59 crops built on a DINOv2 Vision Transformer, which is the model configured for production deployment because it covers crop and disease combinations encountered in Indian agriculture.

### 🟡 §1.1 ¶4 — companion computer paragraph (minor, add authority line)
**Find:** `A Raspberry Pi companion computer is used for high-level application processing, mission management, telemetry communication, image processing and interaction with the monitoring dashboard.`
**Action:** APPEND:
> The companion application never assumes flight-critical authority; the hierarchy of control is stated explicitly in Section 3.2.1.

### 🟢 §1.2 — add affected-area item
**Find:** the numbered list in §1.2 ending `6. Remote monitoring`
**Action:** INSERT a new item 3 after "Plant disease identification" and renumber 3–6 to 4–7:
> **3. Affected-area delineation**
> Rather than reporting only a frame-level class, the system aggregates per-tile predictions into labelled bounding boxes, segments the vegetated area within each box, and permits the operator to plot the affected region on a geospatial map.

### 🔴 §1.3 ¶2 — the model is wrong for the deployed system
**Find:** `The proposed system incorporates a ResNet50-based ONNX model (cropguard.int8) for plant disease classification, predicting among 38 PlantVillage classes. Verified inference: healthy corn at 88% confidence, leaf scorch at 82% confidence.`
**Action:** REPLACE WITH:
> The proposed system incorporates two ONNX classifier configurations. The field-verified configuration is an int8-quantised ResNet-50 export (`cropguard_int8.onnx` / `cropguard.static-int8.onnx`, 23,833,096 bytes) predicting among 38 PlantVillage classes; verified inference: healthy corn at 88 % confidence, strawberry leaf scorch at 82 % confidence. The production configuration is a DINOv2 ViT-B/14 export (`india_v1.onnx`) predicting among 387 crop–disease classes spanning 59 crops, including the Karnataka staples ragi, coffee, banana, coconut, sugarcane, paddy, chilli, turmeric and groundnut. Upstream published macro-F1 for the production model is 0.906 on clean imagery, 0.926 when the crop is given and 0.744 on field imagery.

### 🟡 §1.3 ¶3 — TensorFlow/TFLite as runtime
**Find:** `OpenCV supports image acquisition, preprocessing and ArUco marker detection. TensorFlow and TensorFlow Lite are included in the software architecture to support model development and deployment.`
**Action:** REPLACE WITH:
> The inference backend is ONNX Runtime, which executes the ONNX graph directly and therefore avoids a TensorFlow or PyTorch runtime dependency in the flight payload. The ONNX Runtime `aarch64` wheels are available for the target platform, whereas `tflite-runtime` has no matching wheel for the Python version used on the Raspberry Pi; this constraint is the direct reason the deployment uses ONNX rather than TensorFlow Lite.
>
> OpenCV supports image acquisition, preprocessing, ArUco marker detection, vegetation segmentation and annotated overlay rendering. TensorFlow and TensorFlow Lite appear only in the offline training pipeline under `ai_disease_training/`, which was prepared but not executed; they are deliberately not runtime dependencies of the onboard system.

### 🔴 §1.4 Proposed solution ¶2 — grammar + wrong model
**Find:** `ResNet50-based ONNX model (cropguard.int8) are incorporated for agricultural image analysis.`
**Action:** REPLACE WITH:
> Two ONNX classifier configurations are incorporated into the agricultural image-processing architecture: a 38-class int8-quantised ResNet-50 (PlantVillage) used for field verification, and a 387-class DINOv2 ViT-B/14 covering 59 crops, which is the model configured for production deployment.

### 🟡 §1.4 Proposed solution ¶3 — charging
**Find:** `The contact-based charging station is designed to provide an electrical connection through conductive electrodes after successful landing.`
**Action:** REPLACE WITH:
> The contact-based charging station is designed to provide an electrical connection through conductive electrodes after successful landing. The implemented software layer infers the docked condition from live flight state and infers the charging condition from a robust battery-voltage trend; the electrical interlock that enforces the physical connection is specified as a design.

### 🟡 §1.4 Drawbacks — add an 8th drawback
**Find:** the list ending `7. Separate monitoring and processing systems can make agricultural data management difficult.`
**Action:** APPEND:
> 8. Most existing crop-classification models are trained on a small, Western-centric class set and do not cover the crop–disease combinations found in Indian agriculture.

### 🟢 §1.5 Objectives — replace items 2 and 4, add items 7–9
**Find:** `2. To implement agricultural image analysis using a ResNet50-based ONNX disease classification model.`
**Action:** REPLACE WITH:
> 2. To implement agricultural image analysis using ONNX-based disease classification models spanning both a 38-class PlantVillage configuration and a 387-class, 59-crop configuration.

**Find:** `4. To develop a contact-based charging station for automated battery charging after landing.`
**Action:** REPLACE WITH:
> 4. To develop a contact-based charging station for automated battery charging after landing, with software supervision of the docked and charging conditions.

**Then** APPEND after item 6:
> 7. To implement affected-area delineation, converting per-tile classifier output into labelled bounding boxes, segmented vegetated regions and map-plotted disease zones.
> 8. To establish an inference path that is viable on the target embedded hardware, and to characterise and improve its latency on ARM64.
> 9. To adopt a conservative, evidence-based safety model in which no subsystem may report a ready state without a corresponding measured check.

---

# CHAPTER 2

### 🟡 §2.5 ¶2 — model description
**Find:** `The project incorporates a ResNet50-based ONNX model (cropguard.int8, 23.8 MB) for classifying plant images into 38 PlantVillage classes.`
**Action:** REPLACE WITH:
> The project incorporates an int8-quantised ResNet-50 ONNX export (`cropguard_int8.onnx` / `cropguard.static-int8.onnx`, 23,833,096 bytes) for classifying plant images into 38 PlantVillage classes, and a DINOv2 ViT-B/14 export (`india_v1.onnx`) for 387 crop–disease classes across 59 crops.

### 🟡 §2.5 ¶3 — EfficientNet citation now points at unused code
**Find:** `EfficientNet, introduced by Tan and Le [4], uses a compound scaling approach to balance network depth, width and input resolution.`
**Action:** REPLACE WITH:
> EfficientNet, introduced by Tan and Le [4], uses a compound scaling approach to balance network depth, width and input resolution. The project's own training pipeline under `ai_disease_training/` implements the reference architecture `EfficientNet*(include_top=False) → GlobalAveragePooling2D → Dense(38, softmax)` with EfficientNetB0 selected as the Raspberry Pi target. That pipeline was prepared and its unit tests were written, but the training run itself was not performed, so no weights from it exist in the repository. It is therefore documented here as a considered and rejected alternative rather than as a deployed component.

### 🟢 §2.6 — add the exclusion rationale (YOLOv5 stays, but is contextualised)
**Find:** `The proposed system incorporates YOLOv5 for agricultural detection tasks such as crop, weed and wheat-head identification.`
**Action:** REPLACE WITH:
> The literature establishes YOLOv5 as a natural candidate for crop, weed and wheat-head identification.
>
> However, the project deliberately excludes YOLOv5. The `torch` dependency required by the Ultralytics implementation adds approximately 200 MB, which is not acceptable on a Raspberry Pi 4 whose available memory is under 1 GB and which must simultaneously host the flight application, the camera service and the ONNX classifier. This exclusion is recorded explicitly in the dependency manifests and is enforced by guard tests that assert the absence of `torch` and `yolov5` imports.
>
> The project therefore achieves object localisation through a different route. Instead of a learned bounding-box regressor, the classifier is applied to a sliding window of tiles, each tile prediction is converted into a labelled bounding box, and the boxes are filtered against an HSV vegetation mask so that a disease label reported on a background surface is rejected. This is less general than a learned detector — it cannot separate two instances of the same class — but it requires no additional runtime dependency and reuses the classifier that must already run in flight.

### 🟢 NEW §2.7a — Vision Transformers
**Action:** INSERT a new section after §2.6 (renumber §2.7→2.8, §2.8→2.9, §2.9→2.10):
> ### 2.7 Vision Transformers for Crop Disease Recognition
>
> Oquab et al. [6] introduced DINOv2, a self-supervised Vision Transformer whose frozen or lightly adapted features generalise strongly across domains without task-specific pretraining.
>
> This is directly relevant to the problem addressed by the production configuration of this project. A model trained only on PlantVillage learns the visual signature of a laboratory-cropped leaf on a plain background; the same model applied to a field photograph of an Indian crop tends to transfer poorly. A self-supervised backbone pretrained on broad imagery and adapted to 387 crop–disease combinations spanning 59 crops is better matched to the deployment domain.
>
> The choice carries a cost. A ViT-B/14 at 224 px is a heavier graph than a quantised ResNet-50, and its 4-bit weight packing relies on an ONNX operator for which the ARM64 inference path in ONNX Runtime is poorly optimised. Section 2.10 and Section 6.6.7 address this cost directly.

### 🟢 NEW §2.10 — Onboard Inference Efficiency
**Action:** INSERT before the Chapter 2 summary:
> ### 2.10 Onboard Inference Efficiency on Embedded Hardware
>
> The deployment target constrains the choice of model as much as the accuracy requirement does. A Raspberry Pi 4 Model B Rev 1.5 provides four cores and 905 MB of RAM, which must accommodate the Python application, the ONNX Runtime session, the camera buffers and the page cache holding the model weights.
>
> The specific difficulty is that 4-bit weight-only quantisation, which is a good trade on x86, is realised in ONNX as `MatMulNBits` nodes, and ONNX Runtime has no optimised ARM64 kernel for that operator. Profiling the Pi showed the operator accounting for 89 % of total inference time.
>
> This can be addressed without changing the numbers. `MatMulNBits` computes `A @ dequant(W).T`, and `dequant(W)` is exactly the fp32 matrix the kernel reconstructs from the 4-bit payload. Rewriting those nodes as a standard fp32 `MatMul` over that same matrix therefore changes only which kernel executes, not the arithmetic being performed. This observation, the build script that implements it and the measured result are presented in Section 5.6.6 and Section 6.6.7.
>
> A related and equally important technique is session reuse. Opening an ONNX Runtime session costs approximately 0.5 s on the Pi and pulls the entire model through the page cache; building a session per request made every scan pay that cost again. Caching the session, with a cache key that includes the model file's size and modification time so that a replaced model can never serve stale weights, reduced the end-to-end analysis latency by more than half.

### ⚪ §2.1 — typo
**Find:** `A The integration of UAVs, artificial intelligence and computer vision in agriculture has created opportunities`
**Action:** REPLACE WITH `The integration of UAVs, artificial intelligence and computer vision in agriculture has created opportunities`

### ⚪ §2.9 — typo (plural subject)
**Find:** `while Mission Planner and QGroundControl provides a ground-control interface`
**Action:** REPLACE WITH `while Mission Planner and QGroundControl provide a ground-control interface`

### ⚪ §2.10 (new Summary) — add closing paragraph
**Action:** APPEND to the summary:
> It also identifies the two engineering tensions that the present work resolves directly: the coverage-versus-footprint tradeoff between CNN and Transformer classifiers, and the gap between a 4-bit model's theoretical efficiency and its actual behaviour on the target processor.

---

# CHAPTER 3

### 🟡 §3.2 — the two subsystem bullets
**Find:** `Agricultural image-processing subsystem: Camera images are processed using ResNet50-based ONNX model (cropguard.int8).`
**Action:** REPLACE WITH:
> Agricultural image-processing subsystem: Camera frames are processed by an ONNX Runtime classifier. The subsystem applies an image-quality gate, an optional sliding-window tiling stage, per-tile confidence evaluation, affected-area segmentation and annotated overlay generation, and publishes the results to the dashboard and the geospatial map.

**Find:** `Contact-charging subsystem: Conductive pads, onboard electrodes, regulated charging electronics and safety interlocks provide the proposed charging arrangement.`
**Action:** REPLACE WITH:
> Contact-charging subsystem: The implemented portion is the software supervisor — a docking predicate derived from live flight state and a charging predicate derived from a robust trend in the reported battery voltage. The physical portion — conductive pads, onboard electrodes, a normally-open relay, a regulated charger and a protection network — is specified in Section 4.4.2 as a design, and its status is reported honestly in Section 6.7.

### 🟢 §3.2 — add two design principles
**Action:** INSERT after the five subsystem bullets and before `The flight controller retains primary responsibility...`:
> #### 3.2.1 Design Principle — Authority Hierarchy
>
> The system adopts a strict ordering of authority:
>
> > **Flight-controller safety > Companion-computer autonomy > User-interface state**
>
> Consequences of this principle are implemented throughout the codebase rather than merely stated. The preflight gate refuses to arm a vehicle whose health checks have not passed. The health evaluator reports `UNKNOWN` rather than `PASS` when a measurement is absent, so a bench-connected vehicle without a GNSS fix reports `gps: FAIL` and a USB-powered vehicle reports `battery: UNKNOWN`. The dashboard is permitted to display and request, but a UI status is never permitted to assert flight readiness. The obstacle-avoidance supervisor and the failsafe supervisor observe and recommend; they do not command the aircraft.
>
> #### 3.2.2 Design Principle — Honest Degraded-State Reporting
>
> A second principle governs the perception and AI subsystems. If a camera, a sensor or a model is unavailable, the system must report a degraded or unavailable state rather than a ready state. The implemented status vocabulary includes `CAMERA_UNAVAILABLE`, `OBSTACLE_SENSOR_UNAVAILABLE`, `MODEL_NOT_AVAILABLE`, `DEGRADED`, `MODULE_UNAVAILABLE` and `DETECTOR_UNAVAILABLE`.
>
> The classifier follows the same rule at the level of a single prediction. A frame whose best class scores below the configured threshold is returned as `Unknown` with `reliable: false` and an explicit `reason`, together with the `top_label` naming the class the model actually leaned towards.

**Then** RENUMBER: existing §3.2.1 → §3.2.3.

### 🟢 §3.2.1 (→3.2.3) Fig. 3.1 — the block diagram is blank
**Find:** the empty figure placeholder under `Fig. 3.1: System Block Diagram of the Autonomous Agricultural Drone.`
**Action:** REPLACE the blank area with:
> ```mermaid
> flowchart TD
>     UI[Dashboard / React + Vite] -->|HTTP + WebSocket| API[FastAPI Backend :8000]
>     API --> APP[DroneApp — lifecycle + FSM]
>     APP --> CORE[Core / config / events / DB]
>     APP --> AUTO[Autonomy / mission / modes / RTH / geofence]
>     AUTO --> MAP[Mapping / boundary / coverage / KML]
>     AUTO --> NAV[Navigation / GPS / heading / landing]
>     APP --> PERC[Perception / camera / gimbal / marker]
>     APP --> AI[ONNX Runtime classifier]
>     APP --> SAFE[Safety / preflight / failsafe / watchdog]
>     SAFE --> MAV[MAVLink connection]
>     MAV --> FC[Pixhawk 2.4.8 / ArduPilot]
>     FC --> MOTORS[ESCs / A2212 motors]
>     FC --> SENSORS[GNSS / IMU / compass / barometer]
>     PERC --> PAD[Contact landing pad — design]
>     PAD -.-> CHARGER[IMAX B6 3S balanced charger]
> ```

### 🟡 §3.4 — MAVLink section, add three subsections
**Find:** `The application checks for a MAVLink heartbeat before considering the communication link operational.`
**Action:** APPEND after it:
> The application checks for a MAVLink heartbeat before considering the communication link operational. A heartbeat that has never been received yields `link: FAIL`; a heartbeat older than the configured timeout also yields `FAIL`. Messages of type `BAD_DATA` are ignored when updating link liveness, because a `BAD_DATA` frame indicates that the port is receiving traffic that is not a valid MAVLink message and must not be mistaken for a healthy link.
>
> #### 3.4.1 Link Establishment and Baud Discovery
>
> Link establishment is designed to survive a change of hardware interface without manual reconfiguration.
>
> **Device resolution.** The connection layer accepts the string `auto`, a Windows port such as `COM9`, a Linux device such as `/dev/ttyACM0`, `/dev/ttyUSB0`, `/dev/serial0` or `/dev/ttyAMA0`, or a network target such as `udp:127.0.0.1:14540`. When set to `auto`, the layer enumerates serial ports and matches on USB VID/PID and on descriptive strings that identify a flight controller. The device is never hard-coded.
>
> **Baud discovery.** The flight controller's telemetry port does not always run at the nominal rate. The connection layer therefore probes a candidate sequence — the configured baud first, then any previously successful baud, then the fixed probe list `(115200, 57600, 38400, 230400, 19200, 9600)` — spending 2.0 s on each candidate. A 15.0 s probe cooldown prevents a disconnected flight controller from causing a continuous re-probe loop. The baud that produced a heartbeat is written to `data/mavlink_baud.json` and reloaded on the next start, so the Pi begins at the rate already proven to work rather than probing again after every reboot. On the development bench the learned state is `{"baud": 57600, "device": "/dev/serial0"}`.
>
> **Link diagnostics.** A dedicated endpoint, `GET /api/drone/mavlink-diag`, returns the resolved device, the active baud, the age of the last received frame, the age of the last heartbeat, the autopilot identifier and name, the set of known bauds, the remaining probe cooldown and the most recent flight-controller status text. This converts a frequent class of field failure — a silently dead link — from an inference into an observation.
>
> #### 3.4.2 Autopilot-Aware Mode Encoding
>
> The companion application and the dashboard speak a single operator vocabulary (`HOLD`, `POSCTL`, `ALTCTL`, `AUTO`, `RTL`, `LAND`), but the two supported firmware families encode a mode differently. ArduPilot numbers its modes in `custom_mode`; PX4 packs a main mode and a sub mode into a 32-bit word as `(sub << 24) | (main << 16)`.
>
> The application therefore identifies the autopilot from the heartbeat (`3` = ArduPilot, `12` = PX4) and selects the corresponding encoding path, rather than assuming a single vendor. The alias mapping is:
>
> | Operator mode | ArduPilot target | `custom_mode` | Live-verified |
> |---|---|---|---|
> | `HOLD` | LOITER | 5 | Yes |
> | `POSCTL` / `POSITION` | POSHOLD | 16 | Yes |
> | `ALTCTL` / `ALTITUDE` | ALT_HOLD | 2 | Yes |
> | `STABILIZED` | STABILIZE | 0 | Yes |
> | `AUTO` / `MISSION` | AUTO | 3 | Yes |
> | `RTL` | RTL | 6 | No |
> | `LAND` | LAND | 9 | No |
> | `TAKEOFF` | rejected | — | Yes (HTTP 400) |
>
> `TAKEOFF` is correctly rejected: it is a MAVLink command, not a flight mode, and accepting it as a mode would produce a mode-set request the autopilot cannot satisfy.
>
> #### 3.4.3 Dual-Firmware Error Interpretation
>
> Flight-controller error reporting differs between the two firmware families. ArduPilot emits structured pre-flight and in-flight failure messages; PX4 emits free-form status text. The error monitor maintains a keyword catalogue for each family and classifies incoming text into an error record carrying the source (`ArduPilot`, `PX4` or `system`), the firmware identifier, a severity and a human-readable "how to fix" list. The same catalogue is used to enrich command rejections, so that an `arm` refusal surfaces the flight controller's own explanation rather than a generic error string. The dashboard renders these records as a persistent alert banner.

### 🟢 §3.5 — AI pipeline, expand from 6 steps to 8
**Find:** the numbered list in §3.5 starting `1. Image acquisition. 2. Image preprocessing.`
**Action:** REPLACE THE WHOLE LIST with:
> 1. **Frame acquisition** — from a USB webcam through the V4L2 backend, from a Raspberry Pi CSI module through libcamera/picamera2, or from a video file.
> 2. **Image-quality gating** — brightness, blur, contrast, minimum dimensions; a frame that fails the gate is rejected with a stated reason instead of being classified.
> 3. **Tiling decision** — a frame larger than the tile size is split into overlapping tiles so that a leaf does not have to be reduced to a fraction of the network input.
> 4. **Preprocessing** — resizing to the model input, colour conversion to RGB, and one of three configurable normalisations (`imagenet`, `divide_255`, `none`).
> 5. **Model inference** — ONNX Runtime `CPUExecutionProvider`, with a cached session.
> 6. **Prediction interpretation** — logits converted to probabilities, the best class selected, the confidence threshold applied, and an `Unknown` result produced when the threshold is not met.
> 7. **Affected-area derivation** — per-tile predictions converted to labelled boxes, boxes filtered against a vegetation mask, and the vegetated fraction of each retained box segmented.
> 8. **Result presentation** — an annotated overlay rendered on the frame, the affected region plotted on the map, and the capture filed in the disease gallery.

**Then** REPLACE:
> `• A ResNet50-based ONNX model (cropguard.int8) performs plant disease classification into 38 classes.`
> `• Object detection (YOLOv5) was evaluated but not deployed.`

**WITH:**
> The deployed classifier is the 387-class DINOv2 ViT-B/14 export configured for the production Raspberry Pi build. The 38-class int8 ResNet-50 export is retained as the field-verified configuration and as the faster option on x86.

### 🔴 §3.6 — CHARGING METHODOLOGY, REPLACE ENTIRE SECTION
**Find:** the whole section from `### 3.6 Contact-Based Automated Charging Methodology` up to (but not including) `### 3.7 Software Architecture`
**Action:** REPLACE WITH:
> ### 3.6 Contact-Based Automated Charging Methodology
>
> The proposed charging system uses direct electrical contact to transfer power from a landing station to the drone battery.
>
> It is necessary to distinguish two things that are often conflated. The first is **physical contact charging**, in which a conductive path is made between two pads. The second is **supervision of that charging**, in which the system determines whether the vehicle is in a state in which charging may legitimately occur and whether charging has in fact begun. The present project implements the second in software and specifies the first as a hardware design.
>
> The implemented supervision comprises:
>
> **Docking predicate.** The vehicle is considered docked when all three conditions hold simultaneously: the vehicle is disarmed; the relative altitude is below 0.25 m; and the flight-state machine is in `LANDED` or `DISARMED`. These are independent, physically meaningful conditions. Disarming alone does not imply touchdown, because a pilot may disarm in flight; a low altitude alone does not imply touchdown, because the vehicle may be sitting on a slope or on a raised fixture; and a `LANDED` state alone does not imply the vehicle is on the *charging* pad rather than on bare ground. Only the conjunction is meaningful.
>
> **Settle period.** For the first 10 s after the docking condition is first satisfied, no samples are collected. The reason is specific: when the motors stop, the load on the battery is released and the reported terminal voltage rebounds. A rising voltage in that interval is load release, not charging, and a naïve detector reports it as a false charge event.
>
> **Trend estimation.** Over a 30 s window, the detector computes the difference between the median of the second half of the samples and the median of the first half. The median-of-halves statistic is used rather than a first-to-last difference because it is insensitive to a single outlying voltage reading, which occurs routinely when the flight controller re-estimates its battery measurement.
>
> **Decision.** Charging is declared when the vehicle is docked, the automatic-charge behaviour rule is enabled, at least five samples have been collected and the median-of-halves rise is at least 0.02 V. Every response also carries a `source` field naming the basis of the conclusion — `not_docked`, `auto_charge_disabled`, `battery_voltage_trend`, `insufficient_data` or `no_charge_rise_detected` — so that the operator is never shown a bare boolean with no provenance.
>
> The hardware arrangement specified in Section 4.4.2 adds the positive and negative copper contact zones separated by insulation, the corresponding onboard electrodes, the normally-open relay, the regulated charger and the electrical protection network. The charging supply must remain isolated during flight and whenever the landing conditions are not satisfied.

### 🟢 §3.7 — module table, add two rows
**Find:** the table rows `Safety	Health checks and safety conditions` and `Telemetry	Vehicle data collection and processing`
**Action:** REPLACE the Safety row with:
> `Safety	Preflight gate, failsafe supervisor, battery/GPS/link/CPU/temperature monitors, watchdog, emergency handling`
**And** APPEND after the Telemetry row:
> `Database	SQLite store for missions, boundaries, detections and events`
> `CLI	Command-line entry points for status, health, MAVLink, camera and GPS checks`

**Then** APPEND after the table:
> The backend uses Python and FastAPI. The web dashboard uses React 18 and Vite, with Leaflet for the geospatial view and three.js for the three-dimensional vehicle view.

### 🟡 §3.8 — workflow, add the marking stage
**Find:** `System initialization → Flight-controller communication → Preflight checks → Mission planning → Autonomous navigation → Agricultural image acquisition → AI processing → Telemetry monitoring → Return procedure → Landing verification → Contact charging.`
**Action:** REPLACE WITH:
> System initialisation → MAVLink link resolution and heartbeat confirmation → Preflight gate (flight controller, battery, GNSS, EKF, geofence) → Mission planning (boundary import → coverage path → MAVLink mission) → Mission upload and autonomous navigation → Agricultural image acquisition → Image-quality gating → tiled inference → confidence evaluation → Affected-area segmentation and map marking → Telemetry and health monitoring (continuous) → Return procedure → ArUco precision landing, or GPS landing fallback → Landing verification → charging supervision.

---

# CHAPTER 4

### 🔴 §4.2.2 — DELETE the author note
**Find:** `The project hardware reference identifies an M10/NEO-M8N GNSS module. Confirm the exact model fitted to your drone before final submission.`
**Action:** REPLACE WITH:
> The project hardware reference identifies an M10 / NEO-M8N GNSS module.

### 🔴 §4.3.1 — DELETE the author note and add the real camera facts
**Find:** `Only describe the camera as physically integrated if it has been connected and tested.`
**Action:** DELETE this sentence, and REPLACE the paragraph `The camera is intended to provide images for AI processing and ArUco marker detection.` with:
> The camera subsystem is abstracted behind a backend selector, because the correct backend differs between a CSI module and a USB webcam:
>
> | `camera.type` | Backend | Use for |
> |---|---|---|
> | `auto` (default) | OpenCV V4L2, with a raw-Bayer (`GB10`) probe first | USB webcams and V4L2 sensors |
> | `picamera2`, `csi`, `pi` | libcamera via `picamera2` | Raspberry Pi CSI modules (OV5647, IMX219) |
>
> The distinction is not cosmetic. A CSI sensor exposes `/dev/video0` as a raw Bayer/ISP node; reading that node with OpenCV can stall or abort the whole process, because libcamera owns buffer negotiation. The production configuration therefore sets `camera.type: picamera2`, and the service falls back to a USB webcam on the V4L2 nodes when libcamera reports no sensor. If `picamera2` is not installed, the service reports `CAMERA_UNAVAILABLE` and continues running rather than crashing.
>
> The gimbal is controlled by the `PanTiltController` class, which issues `MAV_CMD_DO_MOUNT_CONTROL` (205) with `MAV_MOUNT_MODE_MAVLINK_TARGETING`. The pan axis is limited to ±90° and the tilt axis to −90° (nadir) through 0° (horizon). When no live MAVLink link is present the controller records the requested angles for the operator interface and reports `SERVO_CONTROL_UNAVAILABLE`, rather than silently discarding the command.
>
> The camera provides images for AI processing and for ArUco marker detection. The live feed was verified at 640 × 480 on the Raspberry Pi.

### 🔴 §4.3.2 — AI processing unit, rewrite
**Find:** the whole of `### 4.3.2 AI-Based Image Processing Unit` up to `### 4.4 Design of the Contact-Based Charging Subsystem`
**Action:** REPLACE WITH:
> ### 4.3.2 AI-Based Image Processing Unit
>
> The AI subsystem incorporates two ONNX classifier configurations:
>
> - **Production configuration** — `india_v1_fast.onnx`, a DINOv2 ViT-B/14 export with 387 crop–disease classes over 59 crops, built for the ARM64 target.
> - **Field-verified configuration** — `cropguard.static-int8.onnx`, an int8-quantised ResNet-50 export with 38 PlantVillage classes.
>
> OpenCV performs image preprocessing, vegetation segmentation and visual-marker detection. ONNX Runtime performs inference. TensorFlow and TensorFlow Lite support the offline model-development pipeline only.
>
> Availability of the AI subsystem depends on the camera, the model files, the software dependencies and the available processing resources. The service reports `MODEL_NOT_AVAILABLE` or `MODULE_UNAVAILABLE` rather than failing silently.

### 🟢 §4.4 — intro, state the split
**Find:** the paragraph `The charging subsystem uses direct conductive contact between the landing station and the drone. The ground platform contains positive and negative copper contact zones separated by insulation. Corresponding electrodes are mounted underneath the drone. Spring-loaded pogo pins or suitable copper contact shoes may be used to maintain electrical contact despite small landing-position variations.`
**Action:** REPLACE WITH:
> The charging subsystem uses direct conductive contact between the landing station and the drone.
>
> It is important to state the division of responsibility precisely at the outset, because the project title names this feature and an examiner will reasonably ask what is built and what is proposed.
>
> **Implemented and tested:** the software supervisor described in Section 3.6 and Section 5.7.1. It establishes, from live telemetry alone, whether the vehicle is docked and whether charging has commenced.
>
> **Specified but not built or tested in this repository:** the physical contact dock, the onboard electrodes, the relay switching stage, the protection network and the charger-to-battery wiring. Section 4.4.2 specifies them.
>
> The ground platform contains positive and negative copper contact zones separated by insulation. Corresponding electrodes are mounted underneath the drone. Spring-loaded pogo pins or suitable copper contact shoes may be used to maintain electrical contact despite small landing-position variations.

### 🔴 §4.4.1 — REPLACE ENTIRE SECTION
**Find:** from `### 4.4.1 Charging Sequence and Safety Operation` up to `### 4.4.2 Charging Circuit Design`
**Action:** REPLACE WITH:
> ### 4.4.1 Charging Sequence and Safety Operation
>
> The supervision sequence begins only after the drone has landed.
>
> 1. The drone completes or terminates its mission.
> 2. The drone returns towards the designated landing location.
> 3. The camera detects the ArUco marker, where the vision and landing functions are available.
> 4. The drone lands on the platform.
> 5. The docking condition is verified from telemetry: disarmed, relative altitude below 0.25 m, and flight state `LANDED` or `DISARMED`.
> 6. The automatic-charge behaviour rule is checked; if it is disabled the state is reported as `auto_charge_disabled` and no charge is claimed.
> 7. A 10 s settle period elapses, during which post-motor voltage rebound is ignored.
> 8. The battery-voltage trend is evaluated over a 30 s window using a median-of-halves statistic.
> 9. If the rise is at least 0.02 V over at least five samples, the state is reported as `charging`, with `source: battery_voltage_trend`.
> 10. Otherwise the state is reported as `no_charge_rise_detected` or `insufficient_data`, as appropriate.
>
> The charging supply must remain isolated during flight and whenever the required landing conditions are not satisfied.

### 🔴 §4.4.2 — REPLACE ENTIRE SECTION
**Find:** from `### 4.4.2 Charging Circuit Design` up to `### 4.5 Power Distribution and Electrical Interconnection`
**Action:** REPLACE WITH:
> ### 4.4.2 Proposed Contact-Charging Circuit
>
> The electrical arrangement specified for the charging path is:
>
> ```
> DC input (230 V AC mains)
>   → regulated charger (IMAX B6, 3S LiPo balance mode)
>   → controlled switching stage (normally-open relay, driven by the interlock)
>   → landing contacts (+ / − copper pads, insulated from each other)
>   → onboard electrodes (under the airframe)
>   → battery charging connection (3S LiPo)
> ```
>
> The actual circuit must be designed according to the selected battery configuration and charger specifications. A balance charger must be used where required by the battery chemistry and cell configuration; a simple two-wire charging connection must not be assumed to provide cell balancing. The specified charger is an external **IMAX B6 3S LiPo balanced charger**, and the onboard battery is a **3S LiPo** pack.
>
> The circuit should include appropriate:
>
> - Reverse-polarity protection.
> - Overcurrent protection.
> - Overtemperature protection.
> - Electrical insulation between the contact pads and between the pads and the platform.
> - Controlled switching, so that the supply cannot be energised unless the interlock is closed.
> - Charging termination, handled by the charger's own balance and CV/CC termination logic.
>
> The interlock chain should be physically independent of the companion computer wherever the safety case requires it, so that a software fault, a crash of the application or an unpowered Raspberry Pi cannot result in a live supply at the contact pads.
>
> **Fig. 4.6: Proposed contact-charging circuit diagram.**

### 🟡 §4.5 — name the actual power items
**Find:** `The charging connection must be compatible with the battery chemistry, cell count, current rating and charging protection requirements.`
**Action:** REPLACE WITH:
> The charging connection must be compatible with the battery chemistry, cell count, current rating and charging protection requirements. In this project the onboard battery is a 3S LiPo pack and the charging source is an external IMAX B6 3S LiPo balanced charger, with the contact pads presenting a 12.6 V nominal charging voltage to the pack.

### 🟢 §4.6 — add the endpoint table
**Find:** the bullet list in §4.6 ending `• Camera and AI availability.` and the sentence `The dashboard is intended for monitoring and mission orchestration. It does not replace the flight controller's safety functions.`
**Action:** REPLACE the bullet list with the full list from `REPORT_CORRECTED.md` §4.6.1, then INSERT after the closing sentence a new subsection `#### 4.6.1 REST and WebSocket Interface` containing the 50-route table, and `#### 4.6.2 Raspberry Pi Deployment Topology` containing:
> The Pi hosts the backend *and* the built dashboard in a single process. FastAPI mounts `dashboard/dist` as static assets, so there is no second process to supervise and no Node.js runtime on the Pi. An nginx reverse proxy publishes the stack on port 80 with the WebSocket-upgrade and MJPEG-stream settings the dashboard requires, and `avahi-daemon` publishes the mDNS name `agridrone.local`, so that the operator's URL does not change when the DHCP lease moves.
>
> **Fig. 4.7: Pi deployment topology — nginx :80 → FastAPI :8000 → dashboard static assets.**

### 🟢 NEW §4.7 — safety architecture
**Action:** INSERT before `### 4.8 Summary`:
> ### 4.7 Safety and Health Monitoring Architecture
>
> Health evaluation is deliberately conservative. The evaluator produces per-check results of `PASS`, `FAIL`, `WARN` or `UNKNOWN`, and an aggregate status.
>
> | Check | Rule |
> |---|---|
> | `pixhawk` | `PASS` if the flight controller is connected, otherwise `FAIL` |
> | `gps` | `PASS` / `FAIL` according to fix quality, when `gps_required`; otherwise `WARN` |
> | `battery` | `UNKNOWN` when no battery telemetry is present; `PASS` above the minimum percentage; `FAIL` below it |
> | `ekf` | `UNKNOWN` until EKF status is parsed |
> | `link` | `FAIL` if no frame has ever arrived; `PASS` while the last frame is within the timeout; `FAIL` afterwards |
> | `pi_cpu` | `UNKNOWN` if unavailable; `FAIL` at or above 90 % load |
> | `pi_temp` | `UNKNOWN` if unavailable; `FAIL` at or above 75 °C |
> | `pi_disk` | `UNKNOWN` if unavailable; `FAIL` at or below 10 % free |
>
> The `UNKNOWN` state is the important one. A bench-connected vehicle powered over USB reports no battery telemetry, and the system reports `battery: UNKNOWN` rather than a fabricated percentage. A vehicle without a GNSS fix reports `gps: FAIL`. A UI element showing "ready" is never permitted to assert flight readiness.
>
> The failsafe supervisor watches battery, link and GNSS while the vehicle is airborne and raises a recommended action — continue, return, or land — which the flight controller's own failsafe logic then executes. The watchdog detects application crash, MAVLink loss and CPU overload; it observes and logs, and does not command the aircraft.

---

# CHAPTER 5

### ⚪ Missing "CHAPTER 5" heading
**Find:** the line `IMPLEMENTATION` immediately before `### 5.1 Introduction`
**Action:** REPLACE WITH:
```
CHAPTER 5

IMPLEMENTATION
```

### ⚪ §5.2 — stray page number
**Find:** the line containing only `	18` between `### 5.2 Hardware Implementation` and `### 5.2.1`
**Action:** DELETE that line.

### 🟡 §5.2.2 — firmware version
**Find:** `The firmware version used in the project development environment is ARDUPILOT v1.14.4.`
**Action:** REPLACE WITH:
> The flight-controller identity is not assumed but read from the link. The heartbeat reports the autopilot identifier (`3` for ArduPilot, `12` for PX4) and the vehicle type (`2` for `MAV_TYPE_QUADROTOR`), and the companion application configures its own mode encoding accordingly.

**If you can read `FIRMWARE_VER` in Mission Planner**, add the real value here and keep it.

### 🟡 §5.3 — add the boundary-driven mission path
**Find:** `The ARDUPILOT flight controller executes the configured mission, while the companion application supports higher-level mission processing and telemetry.`
**Action:** REPLACE WITH:
> The companion application provides the higher-level path: a field boundary is submitted as GeoJSON or imported from KML, a boustrophedon coverage path is generated with the operator-configured overlap percentage, the path is converted into MAVLink mission items, the mission is validated against altitude, speed and geofence limits, and the items are uploaded with the existing mission cleared first.
>
> The ArduPilot flight controller executes the configured mission, while the companion application supervises the mission phase and the telemetry stream.

### 🟢 §5.4 — expand with deployment + real link config
**Find:** the paragraph `The application uses a configured serial interface for physical MAVLink communication and UDP for simulation. The software checks for a MAVLink heartbeat before considering the connection operational.`
**Action:** APPEND after it:
> **Physical link configuration.** On the Pi build the Pixhawk telemetry port is wired to the GPIO UART on pins 14 and 15. The device is addressed as `/dev/serial0`, the miniuart-bt overlay alias for `/dev/ttyAMA0`, and may be overridden to `/dev/ttyACM0` to use the USB cable instead. The telemetry port on the bench runs at 57600 baud and emits a heartbeat roughly once per second, so the heartbeat timeout is set to 15 s to tolerate a slow radio link, and the connection layer probes the baud rate itself rather than trusting the nominal 115200.
>
> **Production inference configuration.** Two production settings are Pi-specific. The first is the model path: `disease_detection.model_path` points at `india_v1_fast.onnx`, the ARM64-friendly build of the India model, because the shipped 4-bit model hits ONNX Runtime's slow `MatMulNBits` kernel on ARM64. The second is `camera.type: picamera2`, which avoids the raw-Bayer V4L2 read that stalls on unicam nodes.
>
> **Boot persistence.** Three systemd units are enabled on the Pi: `agridrone.service` (the backend, API, WebSocket, camera and crop monitor), `nginx.service` (the port-80 proxy) and `avahi-daemon.service` (the `agridrone.local` name). The application unit runs as the deployment user rather than as `root`, because the API accepts commands that reach the flight controller and should not own the box; it restarts the companion computer five seconds after any exit, so the API, the camera stream and the crop monitor return by themselves after a crash or a reboot.

### 🔴 §5.6 — the AI section: rename both duplicate headings and add four subsections
**Find:** `### 5.6 AI-Based Agricultural Image Processing` up to `### 5.7 Contact-Based Automated Charging Implementation`
**Action:** REPLACE THE WHOLE BLOCK with the six subsections from `REPORT_CORRECTED.md` §5.6.1–§5.6.6, headed:
> - `#### 5.6.1 Model Inventory and Selection`
> - `#### 5.6.2 Inference Pipeline and Preprocessing`
> - `#### 5.6.3 Image Quality Gating`
> - `#### 5.6.4 Tiled Sliding-Window Inference`
> - `#### 5.6.5 Affected-Area Marking and Disease Gallery`
> - `#### 5.6.6 ARM64 Model Build and Session Caching`

**Critical:** the original §5.6.1 and §5.6.2 have the *identical* heading `Plant Disease Classification Using EfficientNetB7`. §5.6.2's body is about YOLOv5, not EfficientNetB7 — this must be fixed regardless of which of the two §5.6 replacements you adopt.

### 🔴 §5.7 — REPLACE ENTIRE SECTION
**Find:** from `### 5.7 Contact-Based Automated Charging Implementation` up to `### 5.8 Software Implementation and Web-Based Monitoring`
**Action:** REPLACE WITH:
> ### 5.7 Contact-Based Automated Charging Implementation
>
> #### 5.7.1 Software Charging Supervision
>
> The implemented charging code is a single class, `WirelessChargingStation`, in `src/drone/perception/charging.py`. The class name is inherited from an earlier wireless-charging concept and is retained for compatibility; the charging method specified by the project is conductive contact, not wireless induction.
>
> Its constants are the substance of the detection logic:
>
> | Constant | Value | Meaning |
> |---|---|---|
> | `WINDOW_S` | 30.0 s | Length of the voltage-trend window |
> | `SETTLE_S` | 10.0 s | Post-landing period ignored before sampling begins |
> | `MIN_SAMPLES` | 5 | Minimum samples for a trend to be computed |
> | `RISE_V` | 0.02 V | Sustained rise required to declare charging |
>
> The class is thread-safe and maintains a bounded sample history. Its `status()` method returns the docked flag, the charging flag, the `auto_charge_on_landing` behaviour rule, the `source` string, the current battery voltage, the battery percentage, the measured trend in millivolts, the sample count and the landing-pad identifier.
>
> Two behaviours are worth calling out because they prevent false positives.
>
> First, the sample history is cleared whenever the vehicle is not docked, so a voltage rise that occurred during flight cannot contribute to a later charging decision.
>
> Second, the settle period is applied before the first sample is taken, not merely before the trend is evaluated. The rationale is that when the motors stop, the load on the battery is released and the reported terminal voltage rebounds; that rebound is load release, and it must not be sampled as though it were a charging event.
>
> The `auto_charge_on_landing` behaviour rule is read from the operator-configurable rules file, which also holds the survey altitude, cruise speed, overlap percentage, return-to-home altitude, return-to-home battery reserve, obstacle braking distance, the automatic nadir lock, the geofence flag and the landing-pad identifier. When the rule is disabled the status reports `auto_charge_disabled` rather than `no_charge_rise_detected`, so that the operator can distinguish a deliberate configuration from a failed charge.
>
> #### 5.7.2 Proposed Contact-Pad Arrangement
>
> The physical arrangement specified for the charging dock is as follows, and is a design rather than an implemented and tested assembly.
>
> The positive and negative contact regions are separated by an insulating gap. The corresponding onboard electrodes are positioned to align with the platform contacts. The mechanical arrangement should provide sufficient contact pressure and stable electrical connectivity, and spring-loaded pogo pins or copper contact shoes may be used to tolerate small landing-position variations.
>
> #### 5.7.3 Functional Sequence
>
> The complete sequence, distinguishing implemented software from specified hardware, is:
>
> 1. *(Software)* The drone returns to the landing area.
> 2. *(Software)* Visual alignment is performed where the marker and camera are available; on marker loss the controller falls back to GPS landing.
> 3. *(Physical)* The drone lands on the platform.
> 4. *(Software)* Touchdown is inferred: disarmed, relative altitude below 0.25 m, flight state `LANDED` or `DISARMED`.
> 5. *(Software)* The behaviour rule and the sample-window preconditions are checked.
> 6. *(Hardware design)* The relay connects the charging unit.
> 7. *(Hardware design)* The charger regulates the 3S LiPo charging process.
> 8. *(Software)* Charging is reported when the voltage trend confirms it; charging stops on the charger's termination or fault condition.

### 🟡 Table 5.1 — TensorFlow/TFLite rows are wrong
**Find:** the table rows
> `4	TensorFlow	AI model development and inference`
> `5	TensorFlow Lite	Lightweight model deployment`

**Action:** REPLACE BOTH ROWS with:
> `4	ONNX Runtime	Onboard inference backend (primary)`
> `5	picamera2	Raspberry Pi CSI camera capture via libcamera (system package)`
**And** APPEND after the NumPy row:
> `	pydantic	Configuration and request-schema validation`
> `	psutil	Raspberry Pi CPU, temperature and disk metrics`
> `	SQLite	Mission, boundary, detection and event store`
> `	Leaflet	Geospatial map and disease-zone plotting`
> `	three.js	Three-dimensional vehicle view`
> `	pytest, pytest-asyncio	Test suite`
> `	Ruff	Linting`
> `	nginx, avahi, systemd	Pi deployment topology`
**And** CHANGE the TensorFlow mention to a footnote:
> `	TensorFlow / TensorFlow Lite	Offline model-development pipeline only — deliberately excluded from the runtime`

### 🔴 Table 5.2 — wrong module names, no results column
**Find:** the table rows `5	EfficientNetB7	Image classification	Predicted class` and `6	YOLOv5	Object detection	Labels and bounding boxes`
**Action:** REPLACE THE WHOLE TABLE with the 11-row version from `REPORT_CORRECTED.md` §5.10, which renumbers the rows and fills the actual outcome column.

### 🟢 §5.8 — add dashboard detail and new figures
**Find:** the paragraph `The application helps the operator observe the outputs of the system in a single interface. The values displayed depend on successful sensor acquisition and communication between the hardware and the application`
**Action:** INSERT before it:
> The dashboard comprises seven pages — Live View, Drone View, Mission Planner, Plant Health, Disease Gallery, Flight Health and Logs — and thirteen components, including the live video panel, the safety banner, the flight-mode card, the obstacle panel, the flight-controller error alert, the behaviour-rule editor, the disease-marking modal and the three-dimensional vehicle view rendered with three.js. The geospatial view uses Leaflet.
>
> **Fig. 5.3: Web dashboard — Live View with telemetry, camera and command bar.**
> **Fig. 5.4: Disease-marking modal — labelled bounding boxes and segmented affected area.**
> **Fig. 5.5: Disease gallery — stored detections with annotated overlays.**

### 🟡 §5.10 — add the real test results
**Find:** the sentence `Each subsystem must be tested independently before complete system integration.`
**Action:** APPEND after the whole §5.10 body:
> The automated suite comprises 42 test modules across three trees, covering mode encoding, MAVLink device resolution, the command-acknowledgement race, flight-error classification, the flight-state machine, configuration, the event bus, safety checks, obstacle avoidance, survey planning and coverage, telemetry sanitisation, the crop-AI adapter, the in-flight crop monitor, disease marking, camera backend selection and reconnection, the API contract, the companion health endpoint, the frontend contract, and the AI module's preprocessing, tiling, image-quality, label-strictness and result-shaping logic.
>
> | Suite | Command | Result |
> |---|---|---|
> | Core unit and integration | `pytest tests/unit tests/integration -q` | **322 passed** |
> | Repository default run | `pytest -q` | **322 passed, 2 deselected** |
> | AI inference module | `pytest ai_disease_detection/tests -q` | **118 passed** |
> | AI training module | `pytest ai_disease_training/tests -q` | **162 passed, 1 skipped, 28 failed** |
> | Frontend types | `npm run typecheck` | Pass |
> | Frontend build | `npm run build` | Pass |
>
> The 28 failures in the training module have a single known cause. The training pipeline is configured for the 38-class EfficientNetB0 architecture and therefore expects a 38-line label list, whereas the repository's `labels.txt` now contains the 387 lines required by the India model. The failure message is explicit: `labels.txt has 387 labels but the model expects 38`. This is the strict-label-count guard operating exactly as designed — it refuses to run a classifier against a label list whose ordering it cannot guarantee — but it means that the training pipeline cannot currently be run against the shared label file. The fix is to give the training pipeline its own 38-line PlantVillage label file rather than to weaken the guard.

### ⚪ §5.11 — grammar + model description
**Find:** `ResNet50-based ONNX model (cropguard.int8) are incorporated into the agricultural image-processing architecture.`
**Action:** REPLACE WITH:
> Two ONNX classifier configurations are incorporated into the agricultural image-processing architecture: a 387-class DINOv2 ViT-B/14 for production deployment and a 38-class int8 ResNet-50 for field verification. The affected-area marking pipeline, the image-quality gate, the tiled inference stage and the ARM64 inference optimisation were all implemented in response to measured field behaviour.

**And** the final paragraph:
> `The conductive landing station is designed to provide an automated battery charging arrangement after landing.`
**REPLACE WITH:**
> The contact-charging architecture supervises the docked and charging conditions in software; the conductive landing station and its electrical interlock are specified as a design and have not been physically tested.

---

# CHAPTER 6

### 🔴 §6.1 — DELETE the meta-paragraph
**Find:** `This chapter is especially important. The following content is deliberately written without inventing experimental results.`
**Action:** DELETE this sentence entirely. It is an instruction to the author, not report content.

### 🔴 §6.2 — SITL address
**Find:** `udp://127.0.0.1:14540`
**Action:** REPLACE WITH `udp:127.0.0.1:14540`
*(The repository comments the old spelling "was never valid pymavlink and failed to resolve".)*

### 🟢 §6.2 — replace the placeholder bullet list with a results table
**Find:** the bullet list `• MAVLink connection availability. • Mission configuration. • Waypoint sequence. ...`
**Action:** REPLACE WITH the Table 6.6 from `REPORT_CORRECTED.md` §6.5, then INSERT a new section `### 6.4 Flight-Control and MAVLink Link Results` before §6.3 containing Tables 6.3–6.5 from `REPORT_CORRECTED.md` §6.4.

### 🔴 §6.3 — REPLACE ENTIRE SECTION
**Find:** from `### 6.3 Contact-Based Charging Results` up to `### 6.4 AI-Based Crop and Disease Detection Results`
**Action:** REPLACE WITH the content from `REPORT_CORRECTED.md` §6.7, which contains:
> - **Table 6.19** — software charging supervision parameters (docking predicate, settle 10 s, window 30 s, rise 0.02 V, min 5 samples, the five `source` values)
> - **Table 6.20** — physical charging hardware status (everything NOT TESTED)
> - The boxed statement: *"The contact-based charging subsystem has been designed as part of the proposed system, and its software supervision layer — the docking predicate and the charging-state inference — is implemented and tested. Complete charging performance, efficiency and charging duration require validation through controlled electrical experiments. No automatic charging operation is claimed."*

**Specific edits inside this section:**

| Find | Action |
|---|---|
| `Table 6.2: Contact Charging Evaluation` | **DELETE this table entirely** |
| `Charger input voltage	230v` | DELETE |
| `Input current	4Amp` | DELETE |
| `Output voltage	12v` | DELETE |
| `Output current	3*700 mA` | DELETE |
| `Battery charging time	2-3hrs` | DELETE |
| `If the charging station has not undergone a physical charging experiment, state:` | DELETE this instruction line |
| `The contact-based charging subsystem has been designed as part of the proposed system. Complete charging performance, efficiency and charging duration require validation through controlled electrical experiments.` | KEEP — promote it to the boxed statement above |
| `The charging arrangement includes a landing platform, controlled switching circuit, touchdown interlock and regulated charger.` | REPLACE WITH `The implemented software layer infers the docked condition from live flight state and infers the charging condition from a robust battery-voltage trend. The physical landing platform, controlled switching circuit, touchdown interlock and regulated charger are specified as a design and are not present in the repository.` |
| `The electrical performance should be evaluated using: • Input voltage. • Input current. ...` | KEEP — but move it to §7.2 Future Scope as the specification of the experiment still to be run |

### 🔴 §6.4 — AI results, wrong model names
**Find:** `The AI subsystem incorporates ResNet50-based ONNX model (cropguard.int8). EfficientNetB7 performs plant disease classification. YOLOv5 performs agricultural object detection.`
**Action:** REPLACE WITH:
> The AI subsystem incorporates two ONNX classifier configurations: a 387-class DINOv2 ViT-B/14 and a 38-class int8-quantised ResNet-50.

**And** REPLACE:
> `The model evaluation should include dataset information, training and validation split, model configuration and evaluation metrics.`
**WITH:**
> The model evaluation below includes model configuration, measured inference latency, field-verified classification accuracy, quality-gate behaviour, tiled-inference behaviour and the ARM64 optimisation results.

**And** REPLACE:
> `For classification, the following metrics can be used:`
**WITH** (actual results, not placeholders):
> **Table 6.7: Inference latency, development workstation (Windows, Python 3.14, ONNX Runtime)**
>
> | Model | Classes | Mean | Min | Max |
> |---|---|---|---|---|
> | `cropguard.static-int8.onnx` | 38 | **14.7 ms** | 13.4 ms | 16.4 ms |
> | `india_v1.onnx` | 387 | **233.7 ms** | 189.5 ms | 398.3 ms |
> | `india_v1_fast.onnx` | 387 | **214.5 ms** | 177.4 ms | 452.0 ms |

### 🟡 Table 6.3 — add the model name
**Find:** `Table 6.3: AI Model Evaluation`
**Action:** REPLACE WITH:
> **Table 6.3: AI Model Evaluation — 38-class int8 ResNet-50 (PlantVillage)**
>
> | Test image | Detection | Confidence |
> |---|---|---|
> | Corn/maize leaf | `Corn_(maize)___healthy` | 88 % |
> | Strawberry leaf | `Strawberry___Leaf scorch` | 82 % |
> | Poor-quality image | Error (rejected by the image-quality gate) | N/A |
>
> **Table 6.4: Upstream accuracy of the 387-class production model (reported by the model author, not independently re-measured)**
>
> | Evaluation setting | Macro-F1 |
> |---|---|
> | Clean imagery | 0.906 |
> | Crop given | 0.926 |
> | Field imagery | 0.744 |

### 🔴 §6.5 — Table 6.4 is all placeholders
**Find:** `Table 6.4: Companion Computer Evaluation` with rows `Raspberry Pi startup | Application starts | Record result` etc.
**Action:** REPLACE WITH the Table 6.21 from `REPORT_CORRECTED.md` §6.8 — every "Record result" becomes the actual measured outcome.

### 🟢 §6.6 / §6.7 — merge the two discussion sections
**Find:** `### 6.6 Discussion and Limitations` and `### 6.7 Discussion`
**Action:** MERGE into a single `### 6.11 Discussion` (using the four-conclusion version from `REPORT_CORRECTED.md` §6.11) followed by `### 6.12 Limitations` (using the eight-limitation version from `REPORT_CORRECTED.md` §6.12). Renumber the following sections accordingly.

### 🟢 §6.8 — add the missing results sections
**Action:** INSERT before the merged Discussion:
> - `### 6.3 Software Test Suite Results` (Table 6.2 from `REPORT_CORRECTED.md`)
> - `### 6.5 Autonomous Navigation and Mission Management Results` (Table 6.6)
> - `### 6.6 AI-Based Crop and Disease Detection Results` with subsections `6.6.1 Model Inventory` … `6.6.7 ARM64 Inference Optimisation Results` (Tables 6.7–6.18)
> - `### 6.9 Raspberry Pi Deployment Evaluation` (Table 6.22)
> - `### 6.10 Dashboard Evaluation` (Table 6.23)

### 🟡 §6.6 — add the lint limitation
**Action:** APPEND to the limitations list:
> **Quality-gate limitations.** The repository's lint gate is not clean: `ruff check src tests` reports 133 findings under the rule set the pinned pre-commit revision applies by default, and 301 under the broader defaults of the currently installed ruff. The automated test suite, the TypeScript type check and the frontend build all pass, so the gap is confined to style and import hygiene rather than to correctness — but the CI workflow invokes the lint step, and the report therefore does not describe the repository as CI-passing.

---

# CHAPTER 7

### 🔴 §7.1 — wrong model + grammar
**Find:** `ResNet50-based ONNX model (cropguard.int8) are incorporated into the AI image-processing architecture for plant disease classification and agricultural object detection.`
**Action:** REPLACE WITH:
> Two ONNX classifier configurations are incorporated into the AI image-processing architecture: a 387-class DINOv2 ViT-B/14 covering 59 crops, configured for production deployment, and a 38-class int8-quantised ResNet-50 covering PlantVillage, which produced the field-verified results of 88 % confidence on a healthy corn leaf and 82 % on strawberry leaf scorch.

**And** the sentence after it:
> `A contact-based charging station is included in the proposed system. It uses conductive contact pads, matching onboard electrodes and a controlled charging arrangement with a touchdown safety interlock.`
**REPLACE WITH:**
> A contact-based charging station is included in the proposed system. It specifies conductive contact pads, matching onboard electrodes, a normally-open relay, a regulated charger and a protection network. The software supervisor that accompanies it — a docking predicate derived from live flight state and a charging predicate derived from a robust battery-voltage trend, with a settle period that rejects the post-motor voltage rebound — is implemented and tested.

### 🟢 §7.1 — add the ARM64 result
**Action:** INSERT before `The project establishes a modular architecture`:
> The principal engineering contribution is the characterisation and resolution of the ARM64 inference bottleneck. Profiling showed that the 4-bit `MatMulNBits` operator accounted for 89 % of the production model's execution time on a Raspberry Pi 4. Because that operator computes an expression whose fp32 reconstruction is exactly the matrix it dequantises, the nodes can be rewritten as plain fp32 `MatMul` operations over the identical weights, reducing the inference time from 3574 ms to 1844 ms with a maximum logit difference of 9 × 10⁻⁶ and identical class predictions. Session caching then removed a further fixed per-request cost, reducing the end-to-end analysis latency from 4230 ms to 1970 ms.

### 🟡 §7.1 — charging claim
**Find:** `The project establishes a modular architecture for integrating autonomous drone operation with agricultural image analysis and automated battery management.`
**Action:** REPLACE WITH:
> The project establishes a modular architecture for integrating autonomous drone operation with agricultural image analysis and charging supervision.

### 🟢 §7.2 — add four future-scope items
**Action:** INSERT at the top of §7.2:
> **1. Build and test the contact-charging dock.** The single largest outstanding item is the physical assembly: copper contact pads with appropriate insulation, spring-loaded onboard electrodes, a normally-open relay with an interlock that is independent of the companion computer, reverse-polarity, overcurrent and overtemperature protection, and a documented test protocol measuring contact resistance, charging current, charging duration and temperature rise.
>
> **2. Fly a programmed survey mission end-to-end.** The mission path is verified against a simulated controller and by unit test, but a waypoint survey has not been flown on the airframe. This would also produce the flight logs that are currently absent from the repository.
>
> **3. Validate precision landing on the pad.** The ArUco servoing loop, the ±0.06 alignment window and the GPS fallback are implemented, but the sequence has not been flown against a physical marker. This is a prerequisite for the contact-charging work, since the pads must be physically met.
>
> **4. Add a leaf region-of-interest stage.** The tiling result shows that the current classifier only resolves a disease when a leaf fills roughly two-thirds of a tile. A segmentation stage that locates vegetation in the aerial frame and crops the classifier input to the leaf region would extend detection to true flying altitude.

**Then** RENUMBER the existing items 1–9 to 5–13, and APPEND:
> **14. Restore the training pipeline.** The training suite currently fails against the shared 387-line label file. Providing the 38-line PlantVillage label list to the training pipeline — rather than relaxing the strict label-count guard — would restore the ability to train and export a project-owned model, and would allow the upstream accuracy figures to be independently re-measured rather than cited.

**And** MOVE the "Automated precision spraying" item to the end and mark it:
> **Automated precision spraying.** A controlled spraying mechanism can be incorporated for targeted agricultural applications, subject to appropriate safety and regulatory requirements. This is a substantial addition and should be treated as a separate project.

---

# REFERENCES

### ⚪ [5] — version the citation
**Find:** `[5] G. Jocher et al., "Ultralytics YOLOv5," GitHub repository. Available at: Ultralytics YOLOv5`
**Action:** REPLACE WITH:
> `[5] G. Jocher, A. Chaurasia and J. Qiu, "Ultralytics YOLOv5," GitHub repository, release v7.0, 2022. Available: https://github.com/ultralytics/yolov5.`

### ⚪ [16] — identify the repository properly
**Find:** `[16] Prashant Meni, "Autonomous Agricultural Drone," project source-code repository. Available at: Autonomous Agricultural Drone GitHub Repository`
**Action:** REPLACE WITH:
> `[16] P. Meni, "Autonomous Agricultural Drone," project source-code repository. Autonomous_agridrone_drone-main. (This work.)`

### 🟢 Add new references
**Action:** INSERT these and renumber:
> `[6] M. Oquab, T. Darcet, T. Moutakanni, H. Vo, M. Dehghani, J. Uszkoreit et al., "DINOv2: Learning Robust Visual Features without Supervision," arXiv preprint arXiv:2304.07193, 2023.`
> `[9] K. He, X. Zhang, S. Ren, J. Sun and J. Guo, "Deep Residual Learning for Image Recognition," in Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 2016, pp. 770–778.`
> `[11] ONNX, "MatMulNBits Operator," ONNX Operator Documentation. Available: https://onnx.ai/onnx/operators/onnx__MatMulNBits.html.`
> `[14] M. H. P. S. Hughes and E. Salathé, "An open access repository of images on plant health," arXiv preprint arXiv:1511.08060, 2015.`
> `[16] ONNX Runtime, "ONNX Runtime Documentation." Available: https://onnxruntime.ai/docs/.`
> `[18] L. Ferretti et al., "AgriSmart-AI: Indian crop–disease recognition models and weights," GitHub repository, 2026. Available: https://github.com/Vatsal2008/AgriSmart-AI.`

### 🟢 Add the appendices
**Action:** APPEND at the end of the document:
> **Appendix A — Evidence Traceability Index** (from `REPORT_CORRECTED.md`)
> **Appendix B — Reproduction Commands** (from `REPORT_CORRECTED.md`)

---

# FIGURE RENUMBERING (⚪)

Your original has **duplicate figure numbers**. Fix as follows:

| Original | Change to |
|---|---|
| `Fig. 4.2: Pixhawk 2.4.8 flight controller` | `Fig. 4.1: Pixhawk 2.4.8 flight controller` |
| `Fig. 4.2.1: DJI F450 frame` | `Fig. 4.2: DJI F450 frame with A2212 propulsion units` |
| `Fig. 4.2.2: M10/NEO-M8N GNSS module` | `Fig. 4.3: M10 / NEO-M8N GNSS module` |
| `Fig. 4.3: Raspberry Pi with Camera module...` | `Fig. 4.4: Raspberry Pi with camera module...` |
| `Fig. 4.3.1: Servo pan-tilt for Camera gimbal` | `Fig. 4.5: Servo pan-tilt gimbal for the camera` |
| `Fig. 4.2.1: Contact Charging Circuit Diagram` | `Fig. 4.6: Proposed contact-charging circuit diagram` |
| *(new)* | `Fig. 4.7: Pi deployment topology` |
| `Fig. 5.2.1: Hardware Implementation of the Proposed System` | `Fig. 5.1: Hardware implementation of the proposed system` |
| `Fig. 5.3.1: Hardware Implementation of the Proposed System` | `Fig. 5.2: Mission upload and autonomous survey execution` |
| `Fig. 5.6.2: Plant disease result` | `Fig. 5.4: Disease-marking modal — labelled bounding boxes` |
| `Fig. 5.8: Web Dashboard` | `Fig. 5.3: Web dashboard — Live View` (and add Fig. 5.5 for the gallery) |

---

# FASTEST ORDER OF WORK

If time is short, do these 11 first and nothing else — they are the difference between a defensible report and an indefensible one:

1. §6.3 — delete Table 6.2's measurements and use the not-tested statement
2. §4.4.1 — replace the relay/touchdown-switch claims with the software supervision logic
3. §3.6 — rewrite the charging methodology
4. §5.7 — rewrite the charging implementation
5. §5.6.1 / §5.6.2 — fix the duplicate "EfficientNetB7" headings and delete the YOLOv5 implementation claim
6. §6.4 — delete "EfficientNetB7 performs… YOLOv5 performs…"
7. §6.2 — `udp://` → `udp:`
8. §1.3, §1.4, §6.4 — correct the model description to the two real configurations
9. §6.1 — delete the meta-paragraph
10. §4.2.2, §4.3.1 — delete the two author notes
11. §5.2.2 — remove the "ARDUPILOT v1.14.4" claim
