# 03_ARDUPILOT_CONFIGURATION.md

# ArduPilot Configuration Audit

**Confidence Classification:**
- A = Directly verified from executable code or test evidence
- B = Supported by configuration or project documentation
- C = Inferred from implementation structure
- D = Planned or not implemented

---

## 1. Flight Controller Identification (Live Probe — Confidence A)

The connected flight controller was probed directly via pymavlink on COM9:

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| Port | `COM9` | `serial.tools.list_ports.comports()` | A |
| Description | `ArduPilot (COM9)` | Live port enumeration | A |
| VID:PID | `0x1209 : 0x5741` | `list_ports` hwid | A |
| Serial | `2E0034000651353430383030` | hwid `SER=` field | A |
| Location | `1-4` | hwid `LOCATION=` field | A |
| Driver status | `OK` | `Get-PnpDevice` | A |

**Critical note:** The repository documentation (`README.md`, `docs/hardware.md`, `docs/pixhawk-setup.md`) consistently refers to **PX4/Pixhawk**, but the actual connected flight controller runs **ArduPilot**. This is a documentation inconsistency.

---

## 2. Autopilot and Vehicle Type (Live Probe — Confidence A)

| Field | Value | Meaning | Source | Confidence |
|-------|-------|---------|--------|------------|
| `hb.autopilot` | `3` | `MAV_AUTOPILOT_ARDUPILOTMEGA` (ArduPilot) | `mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA` | A |
| `hb.type` | `2` | `MAV_TYPE_QUADROTOR` (ArduCopter) | `mavutil.mavlink.MAV_TYPE_QUADROTOR` | A |
| `hb.custom_mode` | `0` | `STABILIZE` (current mode) | `mode_mapping()[0] == "STABILIZE"` | A |
| `hb.base_mode` | `81` | Bit 7 (0x80) = armed flag not set → disarmed | Live probe | A |

---

## 3. Mode Mapping (Live Probe — Confidence A)

The FC's `mode_mapping()` returned the complete ArduCopter mode table:

| ArduPilot Mode | custom_mode Value | Source |
|----------------|-------------------|--------|
| STABILIZE | 0 | `m.mode_mapping()` live probe |
| ACRO | 1 | Live probe |
| ALT_HOLD | 2 | Live probe |
| AUTO | 3 | Live probe |
| GUIDED | 4 | Live probe |
| LOITER | 5 | Live probe |
| RTL | 6 | Live probe |
| CIRCLE | 7 | Live probe |
| POSITION | 8 | Live probe |
| LAND | 9 | Live probe |
| OF_LOITER | 10 | Live probe |
| DRIFT | 11 | Live probe |
| SPORT | 13 | Live probe |
| FLIP | 14 | Live probe |
| AUTOTUNE | 15 | Live probe |
| POSHOLD | 16 | Live probe |
| BRAKE | 17 | Live probe |
| THROW | 18 | Live probe |
| AVOID_ADSB | 19 | Live probe |
| GUIDED_NOGPS | 20 | Live probe |
| SMART_RTL | 21 | Live probe |
| FLOWHOLD | 22 | Live probe |
| FOLLOW | 23 | Live probe |
| ZIGZAG | 24 | Live probe |
| SYSTEMID | 25 | Live probe |
| AUTOROTATE | 26 | Live probe |
| TURTLE | 28 | Live probe |
| RATE_ACRO | 29 | Live probe |

**Note:** Modes 12, 27 are not in the table. No `HOLD`, `ALTCTL`, `POSCTL`, `TAKEOFF` modes exist in ArduCopter — these are PX4 spellings mapped via aliases (`HOLD→LOITER`, `POSCTL→POSHOLD`, `ALTCTL→ALT_HOLD`).

---

## 4. Firmware Version and Build

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| Firmware version | **NOT FOUND** | No `.bin`, `.ver`, or version strings in repo | D |
| Build target | **NOT FOUND** | No build artifacts | D |
| Firmware installation method | **NOT FOUND** | No flashing scripts | D |
| ArduPilot variant (Copter/Plane/Rover) | Copter (inferred from `type=2`) | Live heartbeat probe | A |

**Finding:** No firmware version information exists anywhere in the repository. The firmware version running on the connected FC cannot be determined from repository files.

---

## 5. Flight Modes Configured in Software

The software supports these operator-level modes (mapped to ArduPilot via `_ARDUPILOT_ALIASES`):

| Operator Mode | ArduPilot Target | custom_mode | Source | Confidence |
|---------------|------------------|-------------|--------|------------|
| HOLD | LOITER | 5 | `commands.py:_ARDUPILOT_ALIASES` + live verified | A |
| POSCTL / POSITION | POSHOLD | 16 | `commands.py:_ARDUPILOT_ALIASES` | C (not live-tested) |
| ALTCTL / ALTITUDE | ALT_HOLD | 2 | `commands.py:_ARDUPILOT_ALIASES` + live verified | A |
| STABILIZED | STABILIZE | 0 | `commands.py:_ARDUPILOT_ALIASES` + live verified | A |
| AUTO / MISSION | AUTO | 3 | `commands.py:_ARDUPILOT_ALIASES` + live verified | A |
| RTL | RTL | 6 | `commands.py:_ARDUPILOT_ALIASES` | C (not live-tested) |
| LAND | LAND | 9 | `commands.py:_ARDUPILOT_ALIASES` | C (not live-tested) |
| STABILIZE | STABILIZE | 0 | Direct passthrough + live verified | A |
| LOITER | LOITER | 5 | Direct passthrough | C |
| ACRO | ACRO | 1 | Direct passthrough | C |
| GUIDED | GUIDED | 4 | Direct passthrough | C |
| CIRCLE | CIRCLE | 7 | Direct passthrough | C |
| BRAKE | BRAKE | 17 | Direct passthrough | C |
| SMART_RTL | SMART_RTL | 21 | Direct passthrough | C |

**Modes NOT supported by ArduCopter (correctly rejected):** `TAKEOFF` — takeoff is a MAV_CMD command (22), not a mode. Verified live: `POST /api/drone/mode {"mode":"TAKEOFF"}` → 400 rejected with full mode list.

---

## 6. Frame Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| Frame type | Quadcopter (inferred) | `hb.type=2` = MAV_TYPE_QUADROTOR | A |
| Frame class | Not specified | No `FRAME_CLASS` parameter found | D |
| Frame type (ArduPilot) | Not specified | No `FRAME_TYPE` parameter found | D |
| Motor numbering | Not documented | No motor mapping found | D |
| Motor rotation | Not documented | No rotation data found | D |

**Finding:** Frame configuration beyond "quadcopter" type is not in the repository.

---

## 7. GPS Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| GPS required | `true` (default), `false` (simulation) | `config/default.yaml`, `config/simulation.yaml` | B |
| Min satellites | `8` | `config/default.yaml` | B |
| Max HDOP | `1.5` | `config/default.yaml` | B |
| Actual GPS fix | `0` (no fix) | Live telemetry on bench | A |
| Actual satellites | `0` | Live telemetry on bench | A |

**Finding:** GPS is configured but has no fix on the bench. Preflight correctly blocks arming due to `gps: FAIL`.

---

## 8. Compass Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| Compass calibration | Not found | No compass data in repo | D |
| Compass orientation | Not found | — | D |
| Compass learning | Not found | — | D |

**Finding:** No compass configuration exists in the repository.

---

## 9. Sensor Calibration Evidence

| Calibration Type | Status | Evidence | Confidence |
|------------------|--------|----------|------------|
| Accelerometer | Not found | No cal data | D |
| Compass | Not found | No cal data | D |
| Gyroscope | Not found | No cal data | D |
| Level/ground alignment | Not found | No cal data | D |
| RC calibration | Not found | No RC data | D |
| ESC calibration | Not found | No ESC data | D |

**Finding:** Zero sensor calibration evidence exists in the repository.

---

## 10. Radio Receiver Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| RC_RECEIVER sensor bit | `0x00010000` | `telemetry.py:_SYS_BITS` | B |
| RC input via MAVLink | Supported | `telemetry.py` parses `RC_CHANNELS` | B |
| Actual RC status | `UNKNOWN` (no stream seen) | Live health: `rc: UNKNOWN` | A |

---

## 11. ESC Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| ESC model | Not found | — | D |
| ESC rating | Not found | — | D |
| Motor output mapping | Not found | — | D |
| MOT_OUTPUTS sensor bit | `0x00008000` | `telemetry.py:_SYS_BITS` | B |

---

## 12. Battery Monitoring Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| Min battery % | `25` | `config/default.yaml` | B |
| Critical battery % | `15` | `config/default.yaml` | B |
| RTL battery % | `25` | `config.py` SafetyConfig | B |
| Land battery % | `15` | `config.py` SafetyConfig | B |
| BATTERY sensor bit | `0x02000000` | `telemetry.py:_SYS_BITS` | B |
| Actual battery | `UNKNOWN` (-1) | Live bench: USB power, no battery telemetry | A |
| Battery voltage | `0.0` | Live bench | A |

---

## 13. Failsafe Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| GPS required | `true` (default/prod), `false` (sim) | `config/*.yaml` | B |
| Geofence required | `false` | `config.py` | B |
| Geofence margin | `5.0 m` | `config/default.yaml` | B |
| Link timeout | `5.0 s` | `config/default.yaml` | B |
| Reconnect delay | `2.0 s` | `config/default.yaml` | B |
| Startup timeout | `15.0 s` | `config.py` | B |
| Low-battery action | RTL at 25%, LAND at 15% | `config.py` | B |

---

## 14. RTL Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| RTL mode | Available (custom_mode=6) | `mode_mapping()` live probe | A |
| RTL trigger | Battery < 25% | `config.py` SafetyConfig | B |
| RTL altitude | Not specified in ArduPilot params | `RTL_RETURN_ALT_PARAM` referenced in `modes.py` | C |

---

## 15. Geofence Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| Geofence required | `false` | `config.py` | B |
| Geofence margin | `5.0 m` | `config/default.yaml` | B |
| GEOFENCE sensor bit | `0x00100000` | `telemetry.py:_SYS_BITS` | B |

---

## 16. Mission-Planning Implementation

| Component | File | Status | Confidence |
|-----------|------|--------|------------|
| Mission manager | `autonomy/mission_manager.py` | Implemented, unit-tested against fake FC | B |
| Waypoint manager | `autonomy/waypoint_manager.py` | Implemented | B |
| Return to home | `autonomy/return_to_home.py` | Implemented | B |
| Geofence | `autonomy/geofence.py` | Implemented | B |
| Flight manager | `autonomy/flight_manager.py` | Implemented | B |
| Survey planner | `mapping/survey_planner.py` | Implemented | B |
| Boundary mapper | `mapping/boundary_mapper.py` | Implemented | B |
| Coverage planner | `mapping/coverage_planner.py` | Implemented | B |
| Waypoint generator | `mapping/waypoint_generator.py` | Implemented | B |
| Sample mission | `data/missions/example.yaml` | Present | B |
| Sample boundary | `data/boundaries/example.geojson` | Present | B |

---

## 17. Waypoint Navigation

| Feature | Implementation | Status | Confidence |
|---------|---------------|--------|------------|
| Waypoint upload | `mission_manager.py` MISSION_COUNT/MISSION_ITEM_INT exchange | Unit-tested | B |
| Waypoint navigation | Delegated to FC in AUTO mode | Not flight-tested | C |
| Mission progress | `MISSION_CURRENT`, `MISSION_ITEM_REACHED` parsing | Implemented | B |
| Mission abort | `MISSION_SET_CURRENT` + command | Implemented | B |

---

## 18. Landing Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| LAND mode | Available (custom_mode=9) | `mode_mapping()` live probe | A |
| Precision landing marker | `aruco` | `config/default.yaml` | B |
| Max descent speed | `0.8 m/s` | `config/default.yaml` | B |
| Marker lost timeout | `2.0 s` | `config/default.yaml` | B |
| Precision landing enabled | `false` (dev/prod), `true` (sim) | `config/*.yaml` | B |
| Landing marker detection | `perception/landing_marker.py` | Code exists, not camera-tested | C |

---

## 19. Precision Landing Configuration

| Field | Value | Source | Confidence |
|-------|-------|--------|------------|
| Enabled | `false` (dev/prod) | `config/development.yaml`, `config/production.yaml` | B |
| Enabled | `true` (simulation) | `config/simulation.yaml` | B |
| Marker type | `aruco` | `config/default.yaml` | B |
| Vision pipeline | `perception/landing_marker.py` | Code exists | C |

---

## 20. Parameter Files Search Results

| File Type | Searched | Found | Evidence |
|-----------|----------|-------|----------|
| `.param` | Full repo | 0 | No parameter files |
| `.parm` | Full repo | 0 | No parameter files |
| `.waypoints` | Full repo | 0 | No waypoint files |
| `.plan` | Full repo | 0 | No plan files |
| `.tlog` | Full repo | 0 | No telemetry logs (MAVLink format) |
| `.bin` | Full repo | 0 | No firmware binaries |
| `.log` | `data/logs/` | Many | JSONL telemetry logs, not MAVLink |

**Finding:** No ArduPilot parameter files exist in the repository. All configuration is in YAML files under `config/`.

---

## 21. ArduPilot Terminology Consistency Check

| Document | Terminology Used | Issue |
|----------|-----------------|-------|
| `README.md` | "PX4/Pixhawk", "Flash PX4 using QGroundControl" | **INCORRECT** — actual FC is ArduPilot |
| `docs/hardware.md` | "Pixhawk-compatible controller runs PX4" | **INCORRECT** — actual FC is ArduPilot |
| `docs/pixhawk-setup.md` | "Flash PX4", "PX4 remains responsible" | **INCORRECT** — actual FC is ArduPilot |
| `docs/mavlink.md` | Correctly identifies `udp:` syntax, auto-detect | OK |
| `src/drone/mavlink/commands.py` | Correctly branches ArduPilot vs PX4 | OK |
| `src/drone/mavlink/telemetry.py` | Correctly decodes ArduPilot modes | OK |

**Finding:** Documentation inconsistently uses PX4 terminology for an ArduPilot-based project. This must be corrected in the academic report.
