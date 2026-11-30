# Report Corrections Checklist

**Corrected report:** [`REPORT_CORRECTED.md`](REPORT_CORRECTED.md)
**Generated:** 2026-11-28
**Basis:** direct inspection of the repository, plus executed test and inference runs.

Every change below was made because the original draft asserted something the repository does not support, or omitted something the repository demonstrably contains.

---

## 1. Integrity-critical corrections (these are the ones that matter)

| # | Original draft said | Correction applied | Where |
|---|---|---|---|
| 1 | "The touchdown switch and proximity-sensor arrangement are used to verify the required landing condition" | No such hardware exists. Touchdown is **inferred from telemetry**: disarmed AND relative altitude < 0.25 m AND flight state ∈ {LANDED, DISARMED} | §3.6, §4.4.1, §5.7.1 |
| 2 | "A normally open relay is incorporated to control the connection" | No relay, MOSFET or GPIO switching code exists anywhere in the repository. Specified as a design only | §4.4.2, §5.7.2 |
| 3 | "Reverse-polarity / overcurrent / overtemperature protection" listed as present | Specified as a design only; no circuit, CAD or BOM in the repository | §4.4.2, §6.7 |
| 4 | Table 6.2 lists actual charging measurements (230 V, 4 A, 12 V, 3×700 mA, 2–3 h) | **Removed.** The repo records charging as NOT TESTED, and the input figures are physically inconsistent (920 W in for a ~25 W load). Replaced with the honest not-tested statement | §6.7 |
| 5 | YOLOv5 presented as an implemented detector (§3.6, §5.6.2, Table 5.2, §6.4) | **Removed from implementation and results.** Deliberately excluded — torch adds ~200 MB to a 1 GB Pi. Kept in the literature survey only | §2.7, §7.2 |
| 6 | EfficientNetB7 presented as the deployed classifier (§5.6.1) | **Not deployed.** EfficientNetB0 appears only as an unexecuted training target. Replaced with the two real configurations | §2.5, §5.6.1 |
| 7 | "ResNet50-based ONNX model (cropguard.int8), 38 PlantVillage classes" presented as *the* model | Two models exist. Added the 387-class DINOv2 ViT-B/14 as the production model and corrected the filename to `cropguard.static-int8.onnx` / `cropguard_int8.onnx` | §1.3, §1.4, §5.6.1, §6.6.1 |
| 8 | SITL address `udp://127.0.0.1:14540` | **Invalid pymavlink syntax.** Corrected to `udp:127.0.0.1:14540` — the repo comments the old spelling "was never valid pymavlink and failed to resolve" | §3.4, §6.5 |
| 9 | "ARDUPILOT v1.14.4" asserted as the firmware version | The repo records the version as **not recorded**. Replaced with the mechanism used to identify the controller (heartbeat `autopilot=3`, `type=2`) | §4.2, §5.2.2, §6.4 |
| 10 | Author notes left in the text: *"Confirm the exact model fitted to your drone before final submission"*, *"Only describe the camera as physically integrated if it has been connected and tested"* | **Deleted** | §4.2.2, §4.3.1 (old draft) |
| 11 | Chapter 6 opens with the meta-commentary *"This chapter is especially important. The following content is deliberately written without inventing experimental results."* | **Deleted** — it is an instruction to the author, not report content | §6.1 |

---

## 2. Additions — real work the draft omitted

| # | Omitted feature | Added at | Evidence used |
|---|---|---|---|
| 12 | Affected-area marking, vegetation filtering, disease gallery | §5.6.5, §6.6.6 | `perception/disease_marking.py`; `DiseaseMarkingModal.tsx`, `DiseaseGallery.tsx`; `/api/detections/mark`, `/api/disease/overlay` |
| 13 | Image-quality gates | §5.6.3, §6.6.4 | brightness 18–245, blur ≥ 12, contrast σ ≥ 4, min 32×32, confidence 0.50 |
| 14 | Tiled sliding-window inference and the seam/overlap trade-off | §5.6.4, §6.6.5 | Measured leaf-vs-tile relationship; ~9 tiles/1.4 s vs ~30 tiles/4.6 s on the Pi |
| 15 | ARM64 `MatMulNBits` → fp32 `MatMul` rewrite | §2.10, §5.6.6, §6.6.7 | 89 % of runtime → 3574 ms to 1844 ms (1.94×), max logit diff 9 × 10⁻⁶ |
| 16 | ONNX session caching | §5.6.6, §6.6.7 | `/api/disease/analyze` 4230 → 1970 ms; `/api/disease/model` 930 → 60 ms |
| 17 | Gimbal control implementation | §4.3.1 | `MAV_CMD_DO_MOUNT_CONTROL` (205), pan ±90°, tilt −90…0°, `SERVO_CONTROL_UNAVAILABLE` |
| 18 | Safety / health architecture with the `UNKNOWN` state | §4.7 | `mavlink/health.py` — pixhawk, gps, battery, ekf, link, pi_cpu, pi_temp, pi_disk |
| 19 | Full API surface | §4.6.1 | 48 REST operations across 43 paths + 4 WebSocket channels + 2 SPA fallback routes, tabulated (verified against the live OpenAPI schema) |
| 20 | Raspberry Pi deployment topology | §4.6.2, §5.4, §6.9 | nginx :80, avahi `agridrone.local`, systemd `agridrone.service`, FastAPI serves `dashboard/dist` |
| 21 | Baud auto-discovery and link diagnostics | §3.4.1, §6.4 | Probe list `(115200, 57600, 38400, 230400, 19200, 9600)`, `data/mavlink_baud.json`, `/api/drone/mavlink-diag` |
| 22 | Autopilot-aware mode encoding | §3.4.2, §6.4 | ArduPilot `custom_mode` vs PX4 `(sub << 24) \| (main << 16)`; `TAKEOFF` correctly rejected 400 |
| 23 | Dual-firmware error interpretation | §3.4.3 | `mavlink/errors.py` — separate ArduPilot and PX4 catalogues; `DroneErrorAlert.tsx` |
| 24 | Operator behaviour rules | §5.7.1 | `core/behaviour.py` — 10 persisted rules including `auto_charge_on_landing` |
| 25 | Camera backend selection and fallback | §4.3.1 | `auto` / `picamera2` / `csi` / `pi`; raw-Bayer `GB10` probe; CSI → USB fallback |
| 26 | Obstacle avoidance, hazard detection, ultrasonic and proximity modules | §4.1, §4.7 | `perception/avoidance.py`, `hazard_detection.py`, `ultrasonic.py`, `proximity.py` |
| 27 | Test-suite results | §5.10, §6.3 | 322 passed; 118 AI-module passed; 162 passed / 1 skipped / 28 failed (training) || 28 | Live flight-controller verification | §6.4 | COM9, VID:PID `1209:5741`, `autopilot=3`, `type=2`; live mode switches |
| 29 | The authority hierarchy and honest-degraded-state principles | §3.2.1, §3.2.2 | `docs/architecture.md:55`; `CAMERA_UNAVAILABLE`, `MODEL_NOT_AVAILABLE`, `DEGRADED`, `DETECTOR_UNAVAILABLE` |
| 30 | Vision Transformers in the literature review | §2.6 | DINOv2 citation; explains why the production model is a ViT |

---

## 3. Structural and editorial fixes

| # | Problem | Fix |
|---|---|---|
| 31 | TOC had a bare "IMPLEMENTATION 18" with no "CHAPTER 5" | Added `CHAPTER 5` |
| 32 | §5.6.1 and §5.6.2 had the identical heading "Plant Disease Classification Using EfficientNetB7" | Renumbered to 5.6.1–5.6.6 with distinct, accurate titles |
| 33 | Figure numbers duplicated (`Fig. 4.2.1` used twice; Ch. 5 reused a caption) | Renumbered sequentially per chapter, 3.1 / 4.1–4.7 / 5.1–5.5 |
| 34 | Fig. 3.1 block diagram was empty | Replaced with the real architecture Mermaid diagram |
| 35 | §6.6 "Discussion and Limitations" and §6.7 "Discussion" both existed | Merged into §6.11 Discussion and §6.12 Limitations |
| 36 | Stray orphan page number "18" on its own line in §5.2 | Removed |
| 37 | §2.1 opened "A The integration of UAVs…" | Corrected punctuation |
| 38 | "ResNet50-based ONNX model … **are** incorporated" (repeated 5×) | Subject–verb agreement corrected |
| 39 | Table 5.1 listed TensorFlow and TensorFlow Lite as runtime software | Replaced with ONNX Runtime as the inference backend; TensorFlow marked as training-pipeline only |
| 40 | Table 5.2 had no results column and placeholder rows | Replaced with the actual measured outcome per row |
| 41 | Table 6.3 lacked the model name and class count | Added, so 88 % / 82 % are unambiguously tied to the 38-class int8 model |
| 42 | Reference [5] was an unversioned GitHub link | Versioned to release v7.0 |
| 43 | Reference [16] was vague | Now cites the repository by name and identifies this work |
| 44 | No reference to the actual model source | Added [18] AgriSmart-AI, plus ONNX Runtime, ResNet, DINOv2, PlantVillage, ONNX MatMulNBits operator |
| 45 | Lint reported as clean | Corrected to the measured figures — 133 findings under the pinned rule set, 301 under the installed ruff 0.17.5 — with the breakdown and the CI implication stated in §6.3 and §6.12 |

---

## 4. Outstanding items you should action before submission

| Priority | Item | Why |
|---|---|---|
| **P1** | Restore the 38-line PlantVillage `labels.txt` alongside the `cropguard` models | The strict label-count guard now rejects them against the shared 387-line file, so the 88 % / 82 % field results cannot currently be reproduced |
| **P1** | Give `ai_disease_training/` its own 38-line label file | 28 training tests currently fail with `labels.txt has 387 labels but the model expects 38`. Do **not** relax the guard |
| **P1** | Decide what Table 6.2 says | Either run and document a real charging experiment (instrument, date, battery config, photo, load at the battery terminals) or keep the honest not-tested statement |
| **P1** | Fix the lint gate | `ruff check src tests` reports 133 findings under the pinned rule set (301 under the installed ruff 0.17.5). CI invokes this command, so CI currently fails. 23 are auto-fixable; the `BLE001` family (79) should be suppressed with a rationale tied to the degraded-state design, not blanket-fixed |
| **P1** | Align the pre-commit ruff pin with the installed version | `.pre-commit-config.yaml` pins `ruff v0.4.0` while ruff 0.17.5 is installed — the two have very different default rule sets, so "lint clean" means different things locally and in CI |
| **P2** | Record the flight-controller firmware version | Read `FIRMWARE_VER` in Mission Planner; the repo currently has no record |
| **P2** | Add flight logs (.tlog/.bin) to `data/logs/` | The field test's telemetry is not in the repository |
| **P2** | Fly a programmed survey mission end-to-end | The mission path is verified against a simulated controller and by unit test only |
| **P2** | Capture the dashboard screenshots referenced in §6.6 | Live View, marked disease area, disease gallery, MAVLink diagnostics |
| **P3** | Build and test the contact-charging dock | Largest open item; specified in §4.4.2 but not built |
| **P3** | Fix `simulation/README.md` and `firmware/README.md` | Both still say "PX4" while the connected controller runs ArduPilot |
| **P3** | Clean up the untracked `temp_*.py` / `temp_*.jpg` files at the repo root | Scratch files from the disease-marking work |

---

## 5. What was left unchanged (it was already correct)

- The flight-control versus companion-computer authority split — matches the codebase.
- The software module table in §3.7 — matches `src/drone/` package layout.
- The system workflow chain in §3.8 — accurate; extended only with the marking stage.
- The literature-review structure and the ArUco, SITL and MAVLink treatment.
- §6.1's separation of simulation, dataset and field evidence — good academic practice; kept.
- The stated project title, application domain and problem framing.
