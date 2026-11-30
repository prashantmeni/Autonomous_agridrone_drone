# Crop Disease Detection AI (Standalone)

Offline, Raspberry-Pi-compatible plant disease classification. Runs on the Pi as
a companion to the Pixhawk/ArduPilot flight controller. **This module has no
flight-control authority.**

> **Software framework: implemented and tested.**
> **Real disease inference: VERIFIED** with the India v1 model from
> [AgriSmart-AI](https://github.com/Vatsal2008/AgriSmart-AI) — 59 crops,
> 387 crop-disease classes, including Karnataka staples (ragi/finger millet,
> coffee, banana, coconut, sugarcane, paddy, chilli, turmeric, groundnut).
> A diseased banana leaf is classified as `Banana___Sigatoka leaf spot` at
> 0.679 on both the PC and the Pi.

---

## Model status

**Deployed model:**

```
ai_disease_detection/models/india_v1.onnx     # 57 MB, 4-bit weight-only
ai_disease_detection/models/labels.txt        # 387 labels, Crop___Disease
```

India v1 (12 Sep 2026, 224 px) is a DINOv2 ViT-B/14 classifier from the
AgriSmart-AI repository. Upstream scores: clean macro-F1 0.906, crop-given
macro-F1 0.926, field macro-F1 0.744. The repo recommends v1 over v2 (336 px):
v1 scores the same and is 2.6x faster.

The model file uses ONNX external data, so the `.onnx` and its `.data`
companion must be kept together.

> **A Raspberry Pi needs a different build of the same model** — see
> [Raspberry Pi performance](#raspberry-pi-performance) below. The shipped
> 4-bit model is fast on a laptop but hits a slow kernel on ARM64.

The module will **not** fabricate weights, and `mock` is never used in the real
inference path.

---

## Quick start

```bash
cd ai_disease_detection
pip install -r requirements.txt

# Single image
python scripts/image_inference.py --image leaf.jpg

# Live camera with FPS + latency
python scripts/live_inference.py --camera 0
```

---

## What was verified from the reference repository

> The architecture below was the original reference for this module. The model
> actually deployed is the India v1 model from AgriSmart-AI (see
> [Model status](#model-status)); it was chosen because the reference
> repository ships no weights at all.

Read directly from
[isupercoder401/Agricultural-Drone-For-Crop-Monitoring-and-Early-Disease-Detection](https://github.com/isupercoder401/Agricultural-Drone-For-Crop-Monitoring-and-Early-Disease-Detection):

| Item | Source | Value |
|---|---|---|
| Architecture | `project.py:60-67` | `EfficientNetB7(include_top=False)` → `GlobalAveragePooling2D` → `Dense(38, softmax)` |
| Backbone | `project.py:61` | `model.trainable = False` — frozen; only the 38-unit head trains |
| Input size | `project.py:48` | `image_size=(224, 224)`, 3 channels |
| Classes | `project.py:66` | 38 |
| Dataset | `project.py:15` | `vipoooool/new-plant-diseases-dataset` (PlantVillage, augmented) |
| Optimiser | `project.py:68` | Adam, CategoricalCrossentropy |
| Labels | `Live_Inference:6-45` | 38 PlantVillage `Crop___Disease` names |
| TFLite intent | `project.py:100-105` | `TFLiteConverter.from_keras_model(model2)` |

The 38 labels are carried over **verbatim** into `models/labels.txt` and verified
by `tests/test_labels.py`.

### A preprocessing bug we did not copy

`Live_Inference:63` feeds raw 0–255 pixels:

```python
input_data = np.expand_dims(frame, axis=0).astype(np.float32)
```

but its own training used Keras `image_size=(224,224)`, which normalises to
`[0,1]`. The line `#im = im / 255` is commented out at `project.py:194`, so the
author appears to have noticed. **We follow the training pipeline** (`divide_255`),
because matching how the model was trained matters more than reproducing that
script. Normalisation is configurable in `config.yaml`.

---

## What is NOT in the reference repository

- **Trained model weights** — no `.tflite`, `.onnx`, or `.h5` anywhere in the tree
- **An ONNX model** — the repo predates ONNX export
- **Trustworthy accuracy results** — accuracy was computed in a Colab notebook and never committed
- **Raspberry Pi performance numbers** — no benchmark is published
- **The converted model path** — literally `model_path='path_to_your_model.tflite'`

---

## Deliberately NOT copied

| Reference component | Why excluded |
|---|---|
| `sitl_python_script` | Simulation glue from the reference repo; SITL is handled by this project's own `simulation/` helpers |
| `Arm_Disarm_Drone` | Flight-control authority — must stay with ArduPilot |
| `DRONE PARAMETERS` | ArduPilot parameters — owned by the flight controller, not the AI module |
| `pre_checks` | Pre-arm logic — belongs to the flight controller, not the AI module |
| YOLOv5 crop/weed detection | Out of scope; would add torch (~200 MB) |
| `import tensorflow` at runtime | ONNX Runtime suffices, avoiding ~600 MB |
| Google Colab / Kaggle training code | Training is out of scope |

---

## Our implementation

- **Backend:** ONNX Runtime (`onnxruntime` has a cp313 manylinux aarch64 wheel)
- **Python:** 3.13, Raspberry Pi OS / Debian
- **Model-independent interface** so a lighter model can be dropped in later
- **Configurable preprocessing** (`divide_255`, `imagenet`, `none`)
- **Camera abstraction** — USB webcam, video file, or Pi CSI camera without
  touching the inference code
- **JSON results**, optional logging, no web server

### Why ONNX and not TFLite

The reference converted to TFLite, but on your Pi:

```
tflite-runtime : ERROR — no matching distribution (no cp313 aarch64 wheel)
onnxruntime     : OK — onnxruntime-1.30.0-cp313-cp313-manylinux_2_28_aarch64.whl
```

Full TensorFlow would work but adds ~600 MB. So: convert to ONNX. `src/tflite_engine.py`
exists as a documented stub so the backend slot is real, but it is **not imported**
by the default path and not covered by tests.

---

## Architecture

```
Camera ──> numpy BGR frame ──> Preprocessor ──> InferenceEngine ──> DetectionResult
                (camera.py)     (preprocessing.py)  (inference.py)     (results.py)
```

The engine never touches OpenCV or cameras, so swapping a USB webcam for a CSI
sensor cannot affect inference.

```
src/
  config.py         YAML config -> dataclasses
  preprocessing.py  BGR->RGB, resize, normalise, NCHW batch
  inference.py      InferenceEngine ABC, factory, error types
  onnx_engine.py    primary backend
  mock_engine.py    deterministic engine for tests
  tflite_engine.py  documented stub, not wired in
  camera.py         USB / file / picamera2 backends
  results.py        DetectionResult, thresholding, JSON, annotation
  pipeline.py       shared labels->engine->result path
scripts/
  image_inference.py
  live_inference.py
```

---

## Commands

**Single image**

```bash
python scripts/image_inference.py --image leaf.jpg
python scripts/image_inference.py --image leaf.jpg --confidence 0.80
python scripts/image_inference.py --image leaf.jpg --json
python scripts/image_inference.py --image leaf.jpg --log
```

Output:

```
Disease: Tomato___Late_blight
Confidence: 94.2%
Inference: 42.3 ms
Healthy: no
Model: disease_model.onnx  (onnx)
```

**Live camera**

```bash
python scripts/live_inference.py --camera 0
python scripts/live_inference.py --camera 0 --confidence 0.70
python scripts/live_inference.py --camera 0 --no-display --log
python scripts/live_inference.py --backend-cam file --path clip.mp4 --max-frames 100
```

On-screen: class name, confidence, latency, FPS. `q` quits.

---

## Result schema

```json
{
  "class_id": 30,
  "class_name": "Tomato___Late_blight",
  "confidence": 0.94,
  "healthy": false,
  "disease": "Late blight",
  "crop": "Tomato",
  "reliable": true,
  "reason": null,
  "inference_ms": 42.3,
  "preprocess_ms": 3.1,
  "total_ms": 45.4,
  "timestamp": "2026-01-01T12:00:00+00:00",
  "latitude": null,
  "longitude": null,
  "altitude": null
}
```

### Confidence handling

A weak prediction is reported honestly rather than forced:

```json
{
  "class_name": "Unknown",
  "confidence": 0.43,
  "reason": "below_confidence_threshold",
  "reliable": false,
  "top_label": "Tomato___Late blight"
}
```

`top_label` names the class the model actually leaned toward, so the UI can
say *"not confident enough (best match Tomato Late blight at 43%)"* instead of
a bare "Unknown". The frame itself was fine in this case — only the score was
low — so the message must not blame the photo or advise fixing the lighting.

`latitude`/`longitude`/`altitude` are reserved for a future telemetry bridge and
always `null`. This module has no MAVLink code.

### Preprocessing: resize vs centre-crop

The upstream web app (`offline/web/app.js:185`) resizes the **short side** to
`size / 0.9` and then **centre-crops** `size` (`crop_pct = 0.9`). We resize
straight to `224x224` instead, squashing the aspect ratio. This is deliberate:

| | upstream centre-crop | our direct resize |
|---|---|---|
| `corn_common_rust_1.jpg` (432x309) | cut the leaf out → `Banana / Insect pest damage` (0.20) | keeps it → `Corn Maize / Gray leaf spot` (0.67) |
| `banana_streak.jpg` | correct, 0.84 | correct, 0.68 |
| `potato_early_blight_1.jpg` | correct, 0.83 | correct, 0.79 |
| `tomato_healthy_1.jpg` | correct, 0.91 | correct, 0.87 |
| `tomato_late_blight_1.jpg` | correct, 0.42 | correct, 0.47 |
| 224x224 **tile** in a tiled scan | loses a 12% border on every side | keeps every pixel |

A centre crop throws away the edges of a wide frame, and a tiled scan feeds
square 224x224 tiles where a crop only removes signal. Both cases make the
direct resize the better choice here, so **do not "fix" this to match
upstream** without re-running the table above.

---

## Raspberry Pi installation

```bash
sudo apt update && sudo apt upgrade
sudo apt install -y python3-venv python3-pip

cd ~/agridrone/ai_disease_detection
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Verify:

```bash
python -c "import onnxruntime, cv2, numpy; print(onnxruntime.__version__)"
python -m pytest tests/ -q
```

CSI camera support needs one extra package:

```bash
sudo apt install -y python3-picamera2
```

---

## Raspberry Pi performance

Measured on a **Raspberry Pi 4 Model B Rev 1.5** (4 cores, 905 MB RAM,
Debian 13, Python 3.13, onnxruntime 1.32.0) with `india_v1.onnx`.

### The problem: `MatMulNBits` has no fast ARM64 path

AgriSmart ships the model with its transformer weights quantised to 4 bits and
stored as ONNX `MatMulNBits` nodes. That is a good trade on x86 — 212 ms per
inference on the PC — but onnxruntime does not accelerate that op on ARM64.
Profiling the Pi shows the op is **89% of the entire runtime**:

```
MatMulNBits   6490 ms  (89.0%)  n=48      <- the transformer linears
MatMul         203 ms  ( 2.8%)  n=48
BiasGelu       189 ms  ( 2.6%)  n=24
...
```

It is worst for the transformer's second MLP layer (K=3072, N=768), where the
4-bit kernel needs **179 ms** for a GEMM that takes **41 ms** in plain fp32.

Session options do not help — `ORT_ENABLE_ALL`, extra threads, and a
pre-optimised model file all land within noise of the default, and batching
tiles is slightly *worse* per tile than running them one at a time.

### The fix: same numbers, different kernel

`MatMulNBits` computes `A @ dequant(W).T`, where `dequant(W)` is the exact fp32
matrix the kernel reconstructs from the 4-bit payload. Rewriting those nodes as
a standard fp32 `MatMul` over that same matrix therefore changes **nothing**
about the numbers — only about which kernel runs them.

`scripts/build_fast_model.py` does that rewrite. It never reimplements the
4-bit packing: it asks onnxruntime to dequantize by feeding an identity matrix
as `A`, which makes `MatMulNBits` return exactly `dequant(W).T`.

```bash
cd ~/agridrone
python ai_disease_detection/scripts/build_fast_model.py \
  --src ai_disease_detection/models/india_v1.onnx \
  --dst ai_disease_detection/models/india_v1_fast.onnx \
  --convert fc2
```

`--convert fc2` rewrites only the slow shape and keeps the model at 153 MB.
`--convert all` rewrites every node for the fastest result at 326 MB — more
than a third of the Pi's RAM, which is why it is not the default.

Measured on the Pi, same input, same predictions:

| Build | Weights | Inference | vs original |
|---|---|---|---|
| `india_v1.onnx` (all 4-bit) | 57 MB | 3574 ms | — |
| `india_v1_fast.onnx` (`--convert fc2`) | 153 MB | **1844 ms** | **1.94x faster** |
| full fp32 (`--convert all`) | 326 MB | 1576 ms | 2.27x faster |

Maximum logit difference between the original and the rebuilt model: **9e-06**
(float32 rounding in a different summation order). Class predictions and
confidences are unchanged:

```
Banana___Healthy              0.93   (both builds)
Banana___Sigatoka leaf spot   0.679  (both builds)
```

`scripts/install_pi.sh` runs this build automatically after deploying.

### Session reuse

Opening an ONNX session costs ~0.5 s on the Pi and pulls the whole model
through the page cache. The backend used to build a fresh session per request,
so every scan paid that cost again. The session is now cached and reused
(`crop_ai.get_engine`); the key carries the model's size and mtime, so a model
re-uploaded under the same filename cannot serve stale weights.

End-to-end against `POST /api/disease/analyze` on the Pi:

| | before | after |
|---|---|---|
| single shot (wall) | 4230 ms | **1970 ms** |
| `GET /api/disease/model` | 930 ms | **60 ms** |

### Remaining cost

A tiled scan classifies every tile, so a wide frame still costs
`tiles x 1.87 s` — about 38 s for the 20 tiles of a large photo. Batching does
not help: per-tile time is flat from batch 1 to batch 6, because the GEMMs
already saturate all four cores. Reduce the work with `tiled.tile_size` /
`tiled.stride` in `config.yaml`, or scan on the PC (212 ms per tile).

---

## Benchmarking

Once a real model is present:

```bash
python scripts/live_inference.py --camera 0 --no-display --max-frames 300
```

Reports per-frame `inference_ms` and rolling FPS. For a focused measurement:

```bash
python - <<'PY'
import time, numpy as np
from src.config import load_config
from src.pipeline import build_engine, run_inference
cfg = load_config()
engine = build_engine(cfg)
frame = np.full((480, 640, 3), 120, dtype=np.uint8)
run_inference(frame, engine, cfg)                    # warm up
lat = []
for _ in range(50):
    r = run_inference(frame, engine, cfg)
    lat.append(r.inference_ms)
print(f"mean {sum(lat)/len(lat):.1f} ms   "
      f"min {min(lat):.1f}   max {max(lat):.1f}   "
      f"=> {1000/(sum(lat)/len(lat)):.1f} FPS")
PY
```

RAM and CPU:

```bash
/usr/bin/time -v python scripts/image_inference.py --image leaf.jpg 2>&1 | grep -i maximum
top -p $(pgrep -f image_inference.py)
```

**Performance figures live in [Raspberry Pi performance](#raspberry-pi-performance)**:
212 ms per inference on the PC, 1844 ms on a Pi 4 with the `--convert fc2`
model build. The benchmark snippet above still works for measuring whatever
model is configured.

---

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `Model file not found` | Place the model at `models/india_v1.onnx` |
| `onnxruntime could not load` | Wrong conversion. Confirm the model is the AgriSmart-AI ONNX export, and that its `.data` companion file sits next to it |
| `label count mismatch` | `labels.txt` rows must equal the model's output classes (387 for the India model) |
| `expected a 3D or 4D input tensor` | Export expects NHWC or 3-D input; adjust `_inspect_input` |
| `could not open camera device 0` | Check `/dev/video*`; try `--camera 1` |
| `picamera2 is not installed` | `sudo apt install python3-picamera2` |
| `Unknown` on every image | Threshold too high for the model, or preprocessing mismatch — check `config.yaml` `preprocessing.type` |
| Latency very high | On a Pi, use the `--convert fc2` model build (see [Raspberry Pi performance](#raspberry-pi-performance)); the 4-bit `MatMulNBits` kernel is slow on ARM64 |

Debug a model graph:

```bash
python -c "
import onnxruntime as ort
s = ort.InferenceSession('models/disease_model.onnx', providers=['CPUExecutionProvider'])
i, o = s.get_inputs()[0], s.get_outputs()[0]
print('input ', i.name, i.shape, i.type)
print('output', o.name, o.shape, o.type)
"
```

---

## Tests

```bash
python -m pytest tests/ -q
```

Covers preprocessing (RGB, resize, normalisation), labels (387 verified
against the India model), results (thresholding, healthy flag, JSON), and
engines (mock, missing model, invalid model, camera fallback).

Tests use `MockInferenceEngine` and pass with **no model file present**. They
prove plumbing only — **not** disease recognition.

A guard test asserts no MAVLink/PX4/ArduPilot/ROS imports exist anywhere in
`src/` or `scripts/`.

---

## Future: Pixhawk telemetry bridge

Deliberately not implemented. When wanted, a **separate** service will read
MAVLink telemetry from Pixhawk and stamp results with position:

```
Pixhawk ──> MAVLink ──> telemetry service ──> AI result
```

Keep the AI module a pure consumer: it produces results and never commands.

---

## Next step

Obtain a trained model, then convert to ONNX:

1. Retrain following `project.py`, or use a PlantVillage-trained
   EfficientNetB7 checkpoint (38 classes, 224×224, softmax)
2. Convert on a machine with TensorFlow:
   ```python
   import tensorflow as tf
   m = tf.keras.models.load_model("model2.h5")
   tf.lite.TFLiteConverter.from_keras_model(m)  # inspect the graph
   ```
   For ONNX, use `tf2onnx`:
   ```bash
   pip install tf2onnx
   python -c "
   import tf2onnx, tensorflow as tf
   m = tf.keras.models.load_model('model2.h5')
   tf2onnx.convert.from_keras(m, input_path='model2.onnx', opset=13,
                              output_path='disease_model.onnx')"
   ```
3. Copy to `ai_disease_detection/models/disease_model.onnx`
4. Verify input shape is `[-1, 3, 224, 224]` and output is `[-1, 38]`
5. Benchmark, then decide whether EfficientNetB7 is fast enough