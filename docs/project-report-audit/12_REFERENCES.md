# 12_REFERENCES.md

# References

**Rule applied:** Only references that can be traced to actual repository content are listed. No fake references created. No references to Menisphere Technologies, GenKrishi, or AgroBase.

---

## 1. Protocol and Library References (Traceable to Code)

| # | Reference | Repository Evidence | Usage |
|---|-----------|---------------------|-------|
| 1 | MAVLink Protocol — https://mavlink.io/en/ | `src/drone/mavlink/connection.py`, `commands.py`, `telemetry.py` all import pymavlink | MAVLink message parsing, command sending |
| 2 | pymavlink library — https://github.com/pymavlink/pymavlink | `import pymavlink` in `connection.py`, `commands.py`, `telemetry.py`, `test_mode_encoding.py` | MAVLink connection, mode mapping, command ACK |
| 3 | FastAPI — https://fastapi.tiangolo.com/ | `from fastapi import FastAPI` in `src/drone/api/server.py` | REST API backend |
| 4 | Uvicorn — https://www.uvicorn.org/ | `import uvicorn` in `src/drone/main.py` | ASGI server |
| 5 | pydantic — https://docs.pydantic.dev/ | `from pydantic import BaseModel` in `src/drone/core/config.py` | Configuration validation |
| 6 | pyserial — https://pyserial.readthedocs.io/ | `from serial.tools import list_ports` in `connection.py` | Serial port enumeration |
| 7 | React — https://react.dev/ | `"react": "^18.3.1"` in `dashboard/package.json` | Frontend UI |
| 8 | Vite — https://vitejs.dev/ | `dashboard/vite.config.ts`, `npm run dev` | Frontend build and dev server |
| 9 | Leaflet — https://leafletjs.com/ | CDN link in `dashboard/index.html` (v1.9.4) | Map display |
| 10 | lucide-react — https://lucide.dev/ | Imported in `dashboard/src/pages/FlightHealth.tsx` | Icons |
| 11 | onnxruntime — https://onnxruntime.ai/ | `import onnxruntime as ort` in `ai_disease_detection/ai_disease/onnx_engine.py` | AI inference backend |
| 12 | OpenCV — https://opencv.org/ | `import cv2` in `perception/camera.py`, `ai_disease_detection/ai_disease/camera.py` | Camera capture |
| 13 | SQLite — https://www.sqlite.org/ | `src/drone/db/store.py`, `data/drone.db` | Local database |

---

## 2. Hardware References (Documented, Not Verified)

| # | Reference | Repository Evidence | Status |
|---|-----------|---------------------|--------|
| 14 | Raspberry Pi Documentation — https://www.raspberrypi.com/documentation/ | `docs/raspberry-pi-setup.md`, `README.md` | Companion computer, documented only |
| 15 | Pixhawk Hardware — https://pixhawk.org/ | `docs/hardware.md`, `README.md` | Flight controller, compatible only |
| 16 | ArduPilot — https://ardupilot.org/ | Live probe confirms `autopilot=3` (ARDUPILOTMEGA) | Actual FC firmware |

---

## 3. Dataset and AI References (Traceable to Docs)

| # | Reference | Repository Evidence | Status |
|---|-----------|---------------------|--------|
| 17 | PlantVillage / New Plant Diseases Dataset | `ai_disease_training/README.md:75` — "via Kaggle vipoooool/new-plant-diseases-dataset" | Referenced, not present in repo |
| 18 | cropguard-models (Hugging Face) | `ai_disease_detection/config.yaml:9` — "AbhiCommits/cropguard-models" | Third-party, not committed |
| 19 | Reference repository: isupercoder401/Agricultural-Drone-For-Crop-Monitoring-and-Early-Disease-Detection | `ai_disease_detection/README.md:54` | Architecture reference only |

---

## 4. Simulation References (Documented, Not Provided)

| # | Reference | Repository Evidence | Status |
|---|-----------|---------------------|--------|
| 20 | PX4 SITL (Gazebo) | `simulation/sitl/start_sitl.sh:4` — `make px4_sitl gz_x500` | Referenced, not provided |
| 21 | ArduPilot SITL (`sim_vehicle.py`) | **NOT REFERENCED** | Not in repository |

---

## 5. What Is NOT a Reference (Explicitly Excluded)

| Excluded | Reason |
|----------|--------|
| Menisphere Technologies | Not mentioned anywhere in repository |
| GenKrishi | Not mentioned anywhere in repository |
| AgroBase | Not mentioned anywhere in repository |
| Any commercial drone company | Not mentioned anywhere in repository |
| PX4 as actual firmware | Repository docs mention PX4 but live FC is ArduPilot (`autopilot=3`) |

---

## 6. Reference Quality Assessment

| Category | Count | Verified in Code? | Notes |
|----------|-------|-------------------|-------|
| Protocol/libraries actually imported | 13 | Yes | All import statements present in source |
| Hardware documented | 3 | Partially | FC verified live; Pi and Pixhawk documented only |
| Dataset referenced | 1 | No | PlantVillage dataset not present in repo |
| AI model source | 1 | No | cropguard-models not committed |
| Simulation provided | 0 | No | SITL script references external simulator only |
