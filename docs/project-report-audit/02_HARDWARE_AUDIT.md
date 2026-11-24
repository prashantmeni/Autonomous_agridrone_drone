# 02_HARDWARE_AUDIT.md

# Hardware System Audit

**Confidence Classification:**
- A = Directly verified from executable code or test evidence
- B = Supported by configuration or project documentation
- C = Inferred from implementation structure
- D = Planned or not implemented

---

## 1. Airframe and Propulsion

| Component | Claimed / Documented | Actual Status | Evidence | Confidence |
|-----------|---------------------|---------------|----------|------------|
| F450 frame | Listed in task spec as expected | NOT FOUND in repository | No CAD, BOM, or assembly docs in repo | D |
| A2212 1000KV motors | Listed in task spec | NOT FOUND | No motor specs in code or docs | D |
| ESCs | Listed in task spec | NOT FOUND | No ESC model/rating in code or docs | D |
| Propellers | Listed in task spec | NOT FOUND | No propeller specs | D |
| Motor numbering/rotation | Listed in task spec | NOT FOUND | No motor mapping in code | D |
| Power distribution board | Listed in task spec | NOT FOUND | No PDB docs | D |

**Finding:** No physical airframe or propulsion hardware is integrated, documented, or tested in this repository. All propulsion-related items are **planned only (D)**.

---

## 2. Flight Control System

| Component | Claimed / Documented | Actual Status | Evidence | Confidence |
|-----------|---------------------|---------------|----------|------------|
| Pixhawk model | Pixhawk/PX4-compatible (docs) | Connected on PC as `ArduPilot (COM9)` | Live port scan: `desc='ArduPilot (COM9)' vid=0x1209 pid=0x5741` | A |
| Pixhawk revision | Not specified | Unknown | No board revision found in code or docs | C |
| ArduPilot firmware | Not specified in repo | Running on connected FC | Live probe: `hb.autopilot=3` (ARDUPILOTMEGA), `hb.type=2` (Copter) | A |
| Firmware version | Not found | Unknown | No `.bin`, `.param`, `.parm`, `.tlog`, `.log` files in repo | C |
| Build target | Not found | Unknown | No build artifacts | C |
| Installation method | Not found | Unknown | No flashing scripts or docs for actual firmware install | C |
| Power module | Not documented | Unknown | No power module specs | D |
| GPS receiver | Documented as expected | Not verified on bench | Live: `gps_fix=0`, `satellites=0` | A |
| Compass | Documented as expected | Not verified | No compass calibration data | D |

**Finding:** One Pixhawk-compatible FC running ArduPilot firmware is physically connected on COM9 (PC). Firmware version, board revision, and calibration data are **not in the repository**.

---

## 3. Power System

| Component | Claimed / Documented | Actual Status | Evidence | Confidence |
|-----------|---------------------|---------------|----------|------------|
| Battery chemistry | Not documented | NOT FOUND | No battery specs in code or docs | D |
| Cell count | Not documented | NOT FOUND | — | D |
| Voltage | Not documented | NOT FOUND | — | D |
| Capacity | Not documented | NOT FOUND | — | D |
| Discharge rating | Not documented | NOT FOUND | — | D |
| Connectors | Not documented | NOT FOUND | — | D |
| Voltage regulators | Not documented | NOT FOUND | — | D |
| Power distribution architecture | Not documented | NOT FOUND | — | D |

**Finding:** No power system hardware is documented, integrated, or tested.

---

## 4. Companion Computer

| Component | Claimed / Documented | Actual Status | Evidence | Confidence |
|-----------|---------------------|---------------|----------|------------|
| Raspberry Pi model | Pi 4 or 5 (README) | NOT physically present in repo | README.md, docs/raspberry-pi-setup.md | B |
| OS | Raspberry Pi OS 64-bit (docs) | NOT verified | docs/raspberry-pi-setup.md | B |
| Kernel | Not specified | NOT verified | — | D |
| Python version | 3.11+ (docs); 3.14 on host | Host runs Python 3.14 | Live environment | A |
| GPIO/UART/USB/I2C | Documented as expected | NOT verified | docs/raspberry-pi-setup.md | B |
| Pixhawk interface | `/dev/ttyACM0` (Pi), COM port (PC) | COM9 verified on PC | `config/development.yaml`, live test | A |

**Finding:** The Raspberry Pi companion computer is documented but **not physically present or verified** in this repository. The host PC (Windows, Python 3.14) is the actual development/test machine.

---

## 5. Camera System

| Component | Claimed / Documented | Actual Status | Evidence | Confidence |
|-----------|---------------------|---------------|----------|------------|
| Camera model | USB camera or CSI (OV5647/IMX219) | NOT connected | `camera.enabled: false` in dev/prod config | A |
| Resolution | 1280x720 (default), 640x480 (Pi) | NOT verified | `config/default.yaml`, `config/production.yaml` | B |
| Interface | V4L2 / picamera2 | NOT connected | `perception/camera.py`, `config.yaml` | B |
| Gimbal/servo | Not documented | NOT FOUND | No gimbal code or config | D |
| Camera capture | `OpenCVCamera`, `CameraManager` classes | Code exists, not active | `perception/camera.py` | B |

**Finding:** Camera abstraction code exists but no camera hardware is connected or tested. `CAMERA_UNAVAILABLE` is the honest runtime state.

---

## 6. Contact-Based Charging Station

| Component | Claimed / Documented | Actual Status | Evidence | Confidence |
|-----------|---------------------|---------------|----------|------------|
| Contact pads/electrodes | Listed in project title | NOT FOUND | No CAD, schematics, or drawings in repo | D |
| Dock structure | Listed in project title | NOT FOUND | — | D |
| Charging input | Not documented | NOT FOUND | — | D |
| Charger specifications | Not documented | NOT FOUND | — | D |
| Battery compatibility | Not documented | NOT FOUND | — | D |
| Switching circuit (relay/MOSFET) | Not documented | NOT FOUND | — | D |
| Current/voltage monitoring | Software only (voltage trend) | `perception/charging.py` | Detects charging from `SYS_STATUS` voltage rise | C |
| Safety interlocks | Not documented | NOT FOUND | — | D |
| Charging-state detection | Software inference | `charging.py` `WirelessChargingStation` | 30s median-of-halves trend, 10s settle | C |

**Finding:** **Zero hardware documentation exists for the contact-based charging system.** The only charging-related code is `src/drone/perception/charging.py`, which is a pure software inference layer that detects charging from battery-voltage trends. No circuit diagrams, CAD files, relay/MOSFET implementations, or safety interlocks exist in the repository.

---

## 7. Hardware Integration Summary

| Category | Implemented/Connected | Configured | Planned | Not Found |
|----------|----------------------|------------|---------|-----------|
| Flight controller | 1 (ArduPilot on COM9) | — | — | — |
| Companion computer | 0 | Raspberry Pi (docs) | — | — |
| Camera | 0 | Config exists | — | Not connected |
| GPS | 0 (no fix on bench) | Config exists | — | Not verified |
| Obstacle sensors | 0 | Config exists | — | None connected |
| Charging dock | 0 | None | — | No hardware/docs |
| Airframe/propulsion | 0 | — | — | Not found |

**Conclusion:** The only physically verified hardware is the ArduPilot flight controller on COM9. All other hardware (Raspberry Pi, camera, GPS, obstacle sensors, charging dock, airframe, propulsion) is either documented-but-unverified or completely absent from the repository.
