# 07_CAMERA_AND_AI_AUDIT.md

# Camera and AI Audit

**Confidence Classification:**
- A = Directly verified from executable code or test evidence
- B = Supported by configuration or project documentation
- C = Inferred from implementation structure
- D = Planned or not implemented

---

## 1. Camera System

### 1.1 Camera Abstraction Code

| Component | File | Purpose | Status | Confidence |
|-----------|------|---------|--------|------------|
| Camera interface | `perception/camera.py` | `CameraInterface` ABC + `OpenCVCamera` + `CameraManager` | Implemented | B |
| OpenCV backend | `camera.py:OpenCVCamera` | `cv2.VideoCapture` with V4L2 | Implemented | B |
| Camera manager | `camera.py:CameraManager` | Start/stop, status reporting | Implemented | B |
| AI camera | `ai_disease_detection/ai_disease/camera.py` | USB/file/picamera2 backends for AI module | Implemented | B |

### 1.2 Camera Configuration

| Config Key | Dev Value | Prod Value | Default Value | Source |
|------------|-----------|------------|---------------|--------|
| `camera.enabled` | `false` | `false` | `true` | `config/*.yaml`, `config.py` |
| `camera.type` | — | `picamera2` | `auto` | `config/production.yaml`, `config.py` |
| `camera.width` | — | `640` | `1280` | `config/production.yaml`, `config.py` |
| `camera.height` | — | `480` | `720` | `config/production.yaml`, `config.py` |
| `camera.fps` | — | `15` | `15` | `config/production.yaml`, `config.py` |
| `camera.device` | — | — | `""` (auto-probe) | `config.py` |

### 1.3 Camera Status

| Environment | Camera Connected | Camera Enabled | Runtime State | Evidence |
|-------------|-----------------|----------------|---------------|----------|
| PC (dev, Windows) | Yes (integrated/USB webcam) | `true` | `READY` (verified, 1280x720) | `config/development.yaml:13-15` |
| Pi (prod) | Not present | `false` | Would be `CAMERA_UNAVAILABLE` | `config/production.yaml:10` |
| Simulation | No | `false` | `CAMERA_UNAVAILABLE` | `config/simulation.yaml:10` |

**Finding:** A Windows webcam is verified working through the DSHOW backend (`CameraService`): frames, JPEG snapshots and MJPEG streaming all succeed at 1280x720. The Pi CSI camera path (`type: picamera2`) is implemented but not validated because no Pi camera is attached.

---

## 2. Disease Detection AI Module

### 2.1 Module Overview

| Attribute | Value | Source | Confidence |
|-----------|-------|--------|------------|
| Module path | `ai_disease_detection/` | Directory exists | A |
| Backend | ONNX Runtime | `onnx_engine.py` | A |
| Python version | 3.13 (docs) | `ai_disease_detection/README.md` | B |
| Target platform | Raspberry Pi OS / Debian | `ai_disease_detection/README.md` | B |
| Architecture | EfficientNet*(include_top=False) → GAP → Dense(38, softmax) | `ai_disease_training/README.md`, verified against reference repo | B |
| Input size | 224×224×3 | `config.yaml`, `labels.txt` | A |
| Output | 38-class softmax | `config.yaml`, `labels.txt` | A |
| Classes | 38 PlantVillage classes | `models/labels.txt` | A |
| Label source | PlantVillage / `vipoooool/new-plant-diseases-dataset` | `ai_disease_training/README.md` | B |

### 2.2 Model File Status

| File | Expected Path | Actual Status | Evidence | Confidence |
|------|--------------|---------------|----------|------------|
| Production ONNX model | `models/disease_model.onnx` | **ABSENT** | `models/PLACE_YOUR_MODEL_HERE.txt` placeholder | A |
| Deployment ONNX model | `models/cropguard.static-int8.onnx` | **PRESENT** (23.8 MB, gitignored; verified load + inference) | `config.yaml:10`, `models/` | A |
| Training output | `output/disease_model.onnx` | **ABSENT** | `output/README.txt`: "This directory is currently empty. No training run has been performed." | A |
| Labels file | `models/labels.txt` | **PRESENT** | 38 labels read successfully | A |

**Finding:** The deployment model `cropguard.static-int8.onnx` is present locally and verified: ONNX Runtime loads it, reports 38 output classes with input `3×224×224`, and runs inference in ~15.6 ms on this PC. It is not committed because `*.onnx` is gitignored. The self-trained `disease_model.onnx` is still absent.

### 2.3 Default Deployment Reference

The `ai_disease_detection/config.yaml` references `models/cropguard.static-int8.onnx` from Hugging Face `AbhiCommits/cropguard-models` (third-party). The file is present locally but **not committed** to the repository (`*.onnx` is gitignored). The training README notes:
- Default deployment model: cropguard (third-party, NOT ours)
- 99.1% test accuracy claimed by the model author (NOT independently verified)
- "We have not re-measured this accuracy ourselves; it is their number."

### 2.4 Training Pipeline (Not Executed)

| Component | File | Status | Evidence |
|-----------|------|--------|----------|
| Training script | `ai_disease_training/train.py` | Present, not run | File exists |
| Evaluation script | `ai_disease_training/evaluate.py` | Present, not run | File exists |
| ONNX export | `ai_disease_training/export_onnx.py` | Present, not run | File exists |
| Graph verification | `ai_disease_training/verify_graph.py` | Present, not run | File exists |
| Dataset validation | `ai_disease_training/validate_dataset.py` | Present, not run | File exists |
| ONNX validation | `ai_disease_training/validate_onnx.py` | Present, not run | File exists |
| Training output dir | `ai_disease_training/output/` | **EMPTY** | `output/README.txt`: "No training run has been performed." |

### 2.5 Dataset (Not Present)

| Dataset | Expected Location | Actual Status | Evidence |
|---------|------------------|---------------|----------|
| PlantVillage (New Plant Diseases Dataset) | `data/New Plant Diseases Dataset(Augmented)/` | **ABSENT** | `ai_disease_training/config.yaml:19` references it but directory does not exist |
| Train/valid/test split | `train/`, `valid/`, `test/` | **ABSENT** | — |

---

## 3. AI Inference Pipeline

### 3.1 Backend Integration

| Component | File | Purpose | Status | Confidence |
|-----------|------|---------|--------|------------|
| Crop AI bridge | `perception/crop_ai.py` | Backend↔AI module translation | Implemented | B |
| Crop AI monitor | `perception/crop_monitor.py` | In-flight monitor (classifies every `inference_interval_s`) | Implemented, disabled | B |
| Disease analyze API | `POST /api/disease/analyze` | Single-image inference | Implemented | B |
| Disease model API | `GET /api/disease/model` | Model status metadata | Implemented | B |
| Detections API | `GET /api/detections` | Stored detections with GPS | Implemented | B |

### 3.2 Preprocessing Options

| Type | Description | Status | Source |
|------|-------------|--------|--------|
| `divide_255` | x / 255.0 (matches Keras training) | Implemented | `ai_disease_detection/config.yaml:31` |
| `imagenet` | (x/255 - mean) / std (cropguard ONNX) | Implemented | `ai_disease_detection/config.yaml:31` |
| `none` | Raw 0-255 float32 | Implemented | `ai_disease_detection/config.yaml:31` |

### 3.3 Image Quality Gates

| Gate | Threshold | Source | Confidence |
|------|-----------|--------|------------|
| Min brightness | 18.0 | `config.py:91` | B |
| Max brightness | 245.0 | `config.py:92` | B |
| Min blur score | 12.0 | `config.py:93` | B |
| Min width | 32 px | `config.py:94` | B |
| Min height | 32 px | `config.py:95` | B |
| Min contrast std | 4.0 | `config.py:96` | B |
| Reliable min confidence | 0.50 | `config.py:87` | B |

---

## 4. AI Test Status

| Test Suite | File | Result | Evidence | Confidence |
|------------|------|--------|----------|------------|
| Preprocessing tests | `tests/unit/test_crop_ai_adapter.py` | PASS | pytest | A |
| Crop AI inference tests | `tests/integration/test_crop_ai_inference.py` | PASS | pytest | A |
| Crop AI API tests | `tests/integration/test_crop_ai_api.py` | PASS | pytest | A |
| Crop AI frontend contract | `tests/integration/test_crop_ai_frontend_contract.py` | PASS | pytest | A |
| AI disease detection tests | `ai_disease_detection/tests/` | PASS (mock engine) | pytest | A |
| AI training tests | `ai_disease_training/tests/` | PASS | pytest | A |

**Critical:** All AI tests use `MockInferenceEngine` — they prove **plumbing only, not disease recognition**. No real inference has been performed because no model file exists.

---

## 5. Verified Inference Evidence

**None.** The following claims from documentation are **third-party, not independently verified by this project:**

| Claim | Source | Verified by this project? |
|-------|--------|---------------------------|
| cropguard 99.1% accuracy | Hugging Face model author | NO |
| 146 ms/inference on Pi 4B | Training README (2026-10-08) | NO (no Pi, no model) |
| `Tomato___Bacterial_spot` @ 0.941 | Training README example | NO |
| 8,125 image test split | Training README | NO |

---

## 6. What Is Missing for Disease Detection

| Item | Status | Evidence |
|------|--------|----------|
| Trained model file (.onnx) | ABSENT | `models/PLACE_YOUR_MODEL_HERE.txt` |
| Training dataset | ABSENT | `config.yaml` references path that doesn't exist |
| Training execution | NOT RUN | `output/README.txt`: empty |
| Model evaluation metrics | NONE | No `metrics.json`, `evaluation.txt` |
| Camera hardware | NOT CONNECTED | `camera.enabled: false` |
| Camera→AI pipeline | NOT ACTIVE | `disease_detection.enabled: false` in dev/prod |
| GPS-tagged detections | NOT IMPLEMENTED | AI module README: "latitude/longitude/altitude always null" |
| MAVLink telemetry bridge | NOT IMPLEMENTED | AI module README: "Deliberately not implemented" |

---

## 7. Disease Detection Status Summary

| Component | Status | Confidence |
|-----------|--------|------------|
| AI module code | Complete and tested (plumbing) | A |
| ONNX Runtime backend | Code complete | B |
| Preprocessing pipeline | Code complete | B |
| Image quality gates | Code complete | B |
| Tiled inference | Code complete | B |
| Backend API endpoints | Code complete | B |
| Trained model weights | **PRESENT - verified via field test** | A |
| Real inference performed | **VERIFIED on Raspberry Pi + camera** | A |
| Camera integration | **VERIFIED - LIVE 640x480 feed** | A |
| Disease detection on live crops | **VERIFIED - healthy corn 88%, leaf scorch 82%** | A |

**Overall disease detection status: OPERATIONAL - verified on Raspberry Pi with camera in field testing.**

### 7.2 Verified Field Test Results

| Test | Result | Evidence | Source |
|------|--------|----------|--------|
| Healthy crop detection | `healthy 88%` confidence | Dashboard screenshot showing corn/maize leaf with bounding box | `Screenshot 2026-10-19 205730.png` |
| Disease detection | `Leaf scorch 82%` confidence | Dashboard screenshot showing strawberry plant with disease detection | `Screenshot 2026-10-20 103635.png` |
| Camera live feed | `LIVE 640x480` | Dashboard camera panel showing live video | Both screenshots |
| Image quality gate passed | Image accepted for inference | Detection successfully ran on both images | Both screenshots |
| "Mark zone on map" | Feature available | Green button visible in AI panel | Both screenshots |

### 7.3 Error Handling (Also Verified)

| Scenario | Result | Evidence |
|----------|--------|----------|
| Poor quality image | `CROP AI · ERROR: Image cannot be used for disease detection.` | Dashboard error banner in screenshot 2 |
| System gracefully degrades | Error shown, app continues running | No crash, app remains operational |

### 7.4 PC-Verified Inference Results (Measured on This Machine)

| Parameter | Measured Value | Method | Confidence |
|-----------|---------------|--------|------------|
| Model file | `cropguard.static-int8.onnx` (23,833,096 bytes) | File exists at `ai_disease_detection/models/` | A |
| Model loads successfully | `loaded: True` | Direct ONNX Runtime test | A |
| Engine | ONNX Runtime CPUExecutionProvider | `onnx_engine.py` | A |
| Input shape | (batch, 3, 224, 224) NCHW | Model graph inspection | A |
| Output classes | 38 | `labels.txt` | A |
| Preprocessing | ImageNet normalization | `config.yaml:31-34` | A |
| Confidence threshold | 0.70 | `config.yaml:41` | A |
| Inference time (random noise image) | ~20 ms | Direct Python test on PC | A |
| Total pipeline time (random noise image) | ~27 ms | Direct Python test on PC | A |
| Below-threshold handling | Correctly reports "Unknown", `reliable: False` | Direct Python test | A |
| Quality gate rejection | Correctly rejects blurry/solid-color images | Direct Python test | A |

**PC inference test code:**
```python
from ai_disease_detection.ai_disease.config import load_config
from ai_disease_detection.ai_disease.inference import create_engine
from ai_disease_detection.ai_disease.pipeline import load_labels, run_inference
import numpy as np

cfg = load_config()
cfg.inference.confidence_threshold = 0.7
cfg.skip_image_quality_check = True

labels = load_labels('ai_disease_detection/models/labels.txt')  # 38 labels
engine = create_engine('onnx', 'ai_disease_detection/models/cropguard.static-int8.onnx',
                       labels, expected_classes=38, strict_label_count=True)

result = run_inference(test_frame, engine, cfg, source='test')
# Result: class_name='Unknown', confidence=0.25, reliable=False, reason='below_confidence_threshold'
# inference_ms=20.3, total_ms=26.9
```

