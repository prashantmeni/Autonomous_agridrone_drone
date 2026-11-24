# 06_MAVLINK_AND_COMPANION_COMPUTER.md

# MAVLink and Companion Computer Audit

**Confidence Classification:**
- A = Directly verified from executable code or test evidence
- B = Supported by configuration or project documentation
- C = Inferred from implementation structure
- D = Planned or not implemented

---

## 1. MAVLink Architecture

### 1.1 MAVLink Master/Slave Roles

| Role | Device | Evidence | Confidence |
|------|--------|----------|------------|
| MAVLink master (ground station/companion) | PC (development) or Raspberry Pi (production) | `DroneApp` creates `MavlinkConnection`, initiates `connect()` and `wait_heartbeat()` | A |
| MAVLink slave (flight controller) | ArduPilot Pixhawk-compatible | FC sends HEARTBEAT at 1 Hz; `autopilot=3`, `type=2` | A |

### 1.2 Communication Parameters

| Parameter | Value | Source | Confidence |
|-----------|-------|--------|------------|
| Transport | Serial (USB virtual COM) | `mavutil.mavlink_connection(device, baud=115200)` | A |
| Baud rate | 115200 | `config/*.yaml`, `MavlinkConfig.baud` | A |
| Port (PC dev) | `COM9` (auto-detected) | Live port scan, `connection.py` `auto` mode | A |
| Port (Pi prod) | `/dev/ttyACM0` | `config/default.yaml`, `.env.example` | B |
| SITL port | `udp:127.0.0.1:14540` | `config/simulation.yaml` | A |
| Heartbeat timeout | 5.0 s | `config/default.yaml:7` | B |
| Reconnect delay | 2.0 s | `config/default.yaml:8` | B |
| Startup timeout | 15.0 s | `config.py` `startup_timeout_s` | B |

### 1.3 pymavlink Implementation

| Component | File | Purpose | Status | Confidence |
|-----------|------|---------|--------|------------|
| Connection | `src/drone/mavlink/connection.py` | `MavlinkConnection` class, auto-detect, reconnect | Implemented, live-tested | A |
| Commands | `src/drone/mavlink/commands.py` | `set_mode`, `arm`, `disarm`, `takeoff`, `rtl`, `land`, `goto`, `wait_for` | Implemented, live-tested | A |
| Telemetry | `src/drone/mavlink/telemetry.py` | Parse HEARTBEAT, SYS_STATUS, GPS, VFR_HUD, ATTITUDE, ESTIMATOR_STATUS, RC_CHANNELS | Implemented, live-tested | A |
| Health | `src/drone/mavlink/health.py` | Evaluate health checks (PASS/FAIL/UNKNOWN) | Implemented, live-tested | A |
| Parameters | `src/drone/mavlink/parameters.py` | Parameter get/set | Present | C |

### 1.4 Message Types Parsed (from `telemetry.py`)

| Message Type | Fields Extracted | Status | Confidence |
|--------------|------------------|--------|------------|
| HEARTBEAT | `autopilot`, `type`, `base_mode`, `custom_mode`, `armed` | Implemented | A |
| SYS_STATUS | `voltage_battery`, `current_battery`, `battery_remaining`, sensor health bits | Implemented | A |
| GLOBAL_POSITION_INT | `lat`, `lon`, `alt`, `relative_alt`, `hdg` | Implemented | A |
| VFR_HUD | `groundspeed`, `alt` (baro) | Implemented | A |
| GPS_RAW_INT | `fix_type`, `satellites_visible`, `eph`, `epv` | Implemented | A |
| ATTITUDE | `roll`, `pitch`, `yaw` | Implemented | A |
| ESTIMATOR_STATUS | `flags` (EKF health) | Implemented | A |
| RC_CHANNELS | `chancount` (RC link status) | Implemented | A |

### 1.5 Link Liveness Mechanism

| Mechanism | Implementation | File | Status | Confidence |
|-----------|---------------|------|--------|------------|
| Last RX timestamp | `last_rx` updated on ANY frame | `connection.py:184,324` | Implemented | A |
| Heartbeat timestamp | `last_heartbeat` on HEARTBEAT | `connection.py:179,326` | Implemented | A |
| Link loss detection | `time.time() - last_rx > heartbeat_timeout_s` | `connection.py:332` | Implemented | A |
| Startup timeout | Drop port if no heartbeat in `startup_timeout_s` | `connection.py:336` | Implemented | A |
| Reconnect | `maintain()` loop retries every `reconnect_delay_s` | `connection.py:305-347` | Implemented | A |
| Auto re-resolve | `resolve_device()` called on reconnect | `connection.py:95-162` | Implemented | A |

**Key design decision:** Link liveness uses **any received frame** (`last_rx`), not heartbeat-only, because the telemetry loop and maintain loop drain the same queue — heartbeat-only detection flapped.

---

## 2. Companion Computer (Raspberry Pi)

### 2.1 Documented Pi Configuration

| Item | Documented Value | Source | Verified |
|------|-----------------|--------|----------|
| Model | Raspberry Pi 4 or 5 | README.md, docs/hardware.md | No |
| OS | Raspberry Pi OS 64-bit | docs/raspberry-pi-setup.md | No |
| Python | 3.11+ | docs/raspberry-pi-setup.md | No |
| MAVLink port | `/dev/ttyACM0` | config/default.yaml, .env.example | No |
| Baud | 115200 | config files | No |
| Camera | picamera2 (CSI) or V4L2 (USB) | config/production.yaml, docs | No |
| systemd service | `agridrone.service` | systemd/agridrone.service | No |

### 2.2 Actual Test Environment

| Item | Actual Value | Source | Confidence |
|------|-------------|--------|------------|
| Host OS | Windows 11 | `os.name == "nt"` in code, live environment | A |
| Python | 3.14 (64-bit) | `C:\Users\prash\AppData\Local\Python\pythoncore-3.14-64\` | A |
| FC port | `COM9` | Live port scan | A |
| Backend URL | `http://localhost:8000` | Live server | A |
| Dashboard URL | `http://localhost:5173` | Live Vite server | A |

### 2.3 Pi↔Pixhawk Communication (NOT Verified on Pi)

The repository documents this architecture but **no Raspberry Pi is present in the repository**, so Pi↔Pixhawk communication has **not been verified on Pi hardware**.

**Documented flow (B — documentation only):**
```
Pixhawk TELEM/serial port ── USB ── Raspberry Pi /dev/ttyACM0
                              │
                              pymavlink (baud 115200)
                              │
                        MavlinkConnection (auto-detect or /dev/ttyACM0)
                              │
                        DroneApp (telemetry loop, maintain loop)
                              │
                        FastAPI + WebSocket
                              │
                        Dashboard (browser)
```

**Verified flow on PC (A — live tested):**
```
ArduPilot FC ── USB ── PC COM9
                  │
              pymavlink @ 115200 baud
                  │
              MavlinkConnection (auto mode)
                  │
              FastAPI :8000 + WebSocket
                  │
              Vite Dashboard :5173 (proxy to :8000)
```

---

## 3. Communication Scripts

| Script | File | Purpose | Status | Confidence |
|--------|------|---------|--------|------------|
| MAVLink check | `scripts/check_mavlink.py` | Serial/heartbeat verification | Operational on PC | A |
| Hardware check | `scripts/check_hardware.py` | Hardware presence check | Script exists | B |
| Health check | `scripts/health_check.sh` | API health check | Script exists | B |
| API watchdog | `scripts/api_watchdog.sh` | API process watchdog | Script exists | B |
| Power monitor | `scripts/power-monitor.sh` | Power monitoring | Script exists | B |
| Start drone | `scripts/start_drone.sh` | Start drone service | Script exists | B |
| Stop drone | `scripts/stop_drone.sh` | Stop drone service | Script exists | B |
| Setup environment | `scripts/setup_environment.sh` | Environment setup | Script exists | B |
| Install Pi | `scripts/install_pi.sh` | Pi environment setup | Script exists | B |
| Restore Pi | `scripts/restore_pi.sh` | Pi restore procedure | Script exists | B |

---

## 4. Communication Verification Summary

| Test | Result | Evidence | Confidence |
|------|--------|----------|------------|
| FC enumerates on PC | PASS | `ArduPilot (COM9)`, VID:PID `1209:5741` | A |
| Serial port opens | PASS | `mavutil.mavlink_connection('COM9', baud=115200)` succeeds | A |
| Heartbeat received | PASS | `wait_heartbeat(12)` returned message | A |
| Autopilot identified | PASS | `hb.autopilot=3` (ArduPilot) | A |
| Vehicle type identified | PASS | `hb.type=2` (Copter/quad) | A |
| Mode switch HOLD→LOITER | PASS | `POST /api/drone/mode {"mode":"HOLD"}` → FC heartbeat `LOITER` | A |
| Mode switch POSCTL→POSHOLD | PASS | Live verified | A |
| Mode switch AUTO→AUTO | PASS | Live verified | A |
| Mode switch ALTCTL→ALT_HOLD | PASS | Live verified | A |
| Mode switch TAKEOFF rejected | PASS | 400 error: ArduCopter has no TAKEOFF mode | A |
| Telemetry streaming | PASS | WebSocket: `connected=true`, `mode=STABILIZE` | A |
| `/api/health` | PASS | HTTP 200, `pixhawk: PASS`, `link: PASS` | A |
| Pi↔Pixhawk communication | NOT VERIFIED | No Pi in repository | — |

---

## 5. Companion Computer Communication (Documented Only)

### 5.1 How Pi and Pixhawk Would Communicate (Per Documentation)

```
Raspberry Pi (Python app)
    │
    ├── USB serial → /dev/ttyACM0 (Pixhawk TELEM port)
    │       baud: 115200
    │       protocol: MAVLink 2.0
    │
    ├── pymavlink.mavlink_connection('/dev/ttyACM0', baud=115200)
    │       → MavlinkConnection
    │       → DroneApp (maintain + telemetry loops)
    │
    ├── FastAPI on 0.0.0.0:8000
    │       → /api/health, /api/drone/*, /api/missions, /api/detections
    │       → /ws/telemetry, /ws/events, /ws/health, /ws/mission
    │
    └── Dashboard (browser on same LAN)
            → http://<pi-ip>:8000/api/*
            → ws://<pi-ip>:8000/ws/telemetry
```

### 5.2 Verification Gap

**The Raspberry Pi↔Pixhawk communication path has not been verified.** The only verified path is PC↔FC over COM9. The Pi setup documentation exists (`docs/raspberry-pi-setup.md`, `scripts/install_pi.sh`) but no Pi hardware is present in this repository to test against.

---

## 6. Logging

| Log Type | File | Source | Status |
|----------|------|--------|--------|
| Backend stdout | `logs/backend.out.log` | Live server | Active |
| Backend stderr | `logs/backend.err.log` | Live server | Active |
| Vite stdout | `logs/vite.out.log` | Vite dev server | Active |
| Vite stderr | `logs/vite.err.log` | Vite dev server | Active |
| Telemetry logs | `data/logs/telemetry_*.jsonl` | `TelemetryRecorder` | Active (many historical logs) |
| Drone log | `data/logs/drone.log` | Application log | Present |
| AI disease logs | `ai_disease_detection/data/logs/` | AI module logs | Present |
