# 13_FIGURE_AND_DIAGRAM_PLAN.md

# Figure and Diagram Plan

**Rule applied:** Only diagrams based on verified architecture are recommended. Diagrams requiring absent hardware (charging dock, circuits) are flagged as NOT AVAILABLE.

**Mermaid source provided for verified architecture only.**

---

## 1. Overall System Block Diagram (Verified — Confidence A)

```mermaid
flowchart TD
    Dashboard[Dashboard / Browser<br/>React + Vite, :5173]
    API[FastAPI API<br/>Python, :8000]
    App[DroneApp<br/>Lifecycle + FSM]
    MAV[MavlinkConnection<br/>Serial 115200 baud]
    FC[ArduPilot Flight Controller<br/>COM9 on PC / /dev/ttyACM0 on Pi]
    Motors[ESCs / Motors]
    Sensors[GPS / IMU / Sensors]

    Dashboard <-->|HTTP + WebSocket| API
    API <--> App
    App --> MAV
    MAV <-->|MAVLink| FC
    FC --> Motors
    FC --> Sensors

    style FC fill:#e1f5e1
    style MAV fill:#e1f5e1
    style Dashboard fill:#fff3e0
    style API fill:#fff3e0
```

**Source:** `docs/architecture.md`, `docs/hardware.md`, live verification on COM9.

---

## 2. ArduPilot Flight-Control Architecture (Verified — Confidence A)

```mermaid
flowchart TD
    HB[HEARTBEAT Message<br/>autopilot, type, base_mode, custom_mode]
    Branch{conn.autopilot ==<br/>MAV_AUTOPILOT_ARDUPILOTMEGA?}
    AP[ArduPilot Path<br/>Plain custom_mode<br/>from mode_mapping()]
    PX4[PX4 Path<br/>Packed 32-bit<br/>(sub << 24) \| (main << 16)]
    SMS[set_mode_send<br/>MAV_MODE_FLAG_CUSTOM_MODE_ENABLED]

    HB --> Branch
    Branch -->|Yes (3)| AP
    Branch -->|No (12/None)| PX4
    AP --> SMS
    PX4 --> SMS

    style Branch fill:#ffcccc
    style AP fill:#e1f5e1
    style PX4 fill:#fff3e0
```

**Source:** `src/drone/mavlink/commands.py:157-199`, live verified on ArduPilot FC.

---

## 3. Hardware Connection Diagram (Partially Verified — Confidence A/B)

```mermaid
flowchart TD
    FC[ArduPilot FC<br/>VID:PID 1209:5741<br/>COM9 on PC]
    USB[USB Cable]
    PC[PC Host<br/>Python 3.14<br/>FastAPI :8000]
    Vite[Vite Dashboard<br/>:5173]
    Pi[Raspberry Pi<br/>Documented, not present<br/>/dev/ttyACM0]

    FC -- USB serial 115200 --> PC
    PC -- HTTP/WS --> Vite
    FC -.->|Documented only<br/>not verified on Pi| Pi

    style FC fill:#e1f5e1
    style PC fill:#e1f5e1
    style Vite fill:#fff3e0
    style Pi fill:#ffcccc
```

**Verified:** PC ↔ FC on COM9 (live). **Not verified:** Pi ↔ FC (no Pi in repository).

---

## 4. Telemetry Data Flow (Verified — Confidence A)

```mermaid
flowchart LR
    FC[MAVLink Messages<br/>HEARTBEAT, SYS_STATUS,<br/>GPS_RAW_INT, VFR_HUD, ATTITUDE]
    Conn[MavlinkConnection<br/>recv_match(blocking=False)]
    Store[TelemetryStore<br/>TelemetrySnapshot]
    Recorder[TelemetryRecorder<br/>JSONL to data/logs/]
    Publisher[WebSocket Publisher<br/>Broadcast to /ws/telemetry]
    API[FastAPI HTTP<br/>/api/health, /api/drone/*]
    Dash[Dashboard<br/>React + Vite]

    FC -->|serial 115200| Conn
    Conn --> Store
    Store --> Recorder
    Store --> Publisher
    Store --> API
    Publisher --> Dash
    API --> Dash
```

**Source:** `src/drone/core/lifecycle.py:_telemetry_loop()`, `src/drone/telemetry/recorder.py`, `src/drone/telemetry/publisher.py`.

---

## 5. Autonomous Mission Flow (Implemented, Not Flight-Tested — Confidence B/C)

```mermaid
flowchart TD
    Start[Operator Requests Mode<br/>POST /api/drone/mode or /api/modes/{mode}]
    Check[Preflight Check<br/>connected, armed, GPS, battery]
    Blocked{Preflight Passed?}
    Mode[set_mode()<br/>ArduPilot: mode_mapping()<br/>PX4: packed custom_mode]
    Send[MAVLink set_mode_send<br/>command_long_send]
    Wait[Wait for COMMAND_ACK<br/>hook installed before send]
    Ack{ACK Result}
    Success[Mode Changed<br/>FC heartbeat confirms]
    Fail[Error Returned<br/>400 or log warning]

    Start --> Check
    Check -->|No| Blocked
    Check -->|Yes| Mode
    Mode --> Send
    Send --> Wait
    Wait --> Ack
    Ack -->|Accepted (0)| Success
    Ack -->|Other| Fail
    Blocked -->|Return error| Fail

    style Blocked fill:#ffcccc
    style Fail fill:#ffcccc
    style Success fill:#e1f5e1
```

**Source:** `src/drone/mavlink/commands.py:set_mode()`, `src/drone/autonomy/modes.py`, live verified.

---

## 6. Health Evaluation Flow (Verified — Confidence A)

```mermaid
flowchart TD
    Snap[TelemetrySnapshot]
    Checks[Health Checks:<br/>pixhawk, gps, battery,<br/>ekf, link, rc, pi_*]
    Battery{pct < 0?}
    Unknown[battery: UNKNOWN<br/>Never fakes CRITICAL]
    Pass[battery: PASS/FAIL<br/>vs minimum_battery_percent]
    Required{All required<br/>checks PASS?}
    Status[Status:<br/>READY / DEGRADED / FAULT]
    PixhawkFail{pixhawk == FAIL?}
    Fault[status: FAULT]

    Snap --> Checks
    Checks --> Battery
    Battery -->|Yes| Unknown
    Battery -->|No| Pass
    Unknown --> Required
    Pass --> Required
    Required -->|Yes| Status
    Required -->|No| Status
    PixhawkFail -->|Yes| Fault
    PixhawkFail -->|No| Status
    Status --> Dash[Dashboard / API]

    style Unknown fill:#fff3e0
    style Fault fill:#ffcccc
    style Status fill:#e1f5e1
```

**Source:** `src/drone/mavlink/health.py`, live verified on `/api/health`.

---

## 7. Contact Charging Detection Flow (Software Only — Confidence C)

```mermaid
flowchart TD
    Docked{Docked?<br/>!armed AND alt < 0.25m<br/>FSM in LANDED/DISARMED}
    Settle[10s Settle<br/>Ignore voltage rebound]
    Sample[Collect Voltage Samples<br/>30s window, from SYS_STATUS]
    Trend[Median-of-Halves Trend<br/>median(2nd half) - median(1st half)]
    Charge{trend >= 0.02V<br/>AND samples >= 5?}
    Result[Report Charging Status<br/>source: battery_voltage_trend]

    Docked -->|No| NotDocked[not_docked]
    Docked -->|Yes| Settle
    Settle --> Sample
    Sample --> Trend
    Trend --> Charge
    Charge -->|Yes| Charging[charging: true]
    Charge -->|No| NoCharge[charging: false]
    NotDocked --> Result
    Charging --> Result
    NoCharge --> Result

    style NotDocked fill:#ffcccc
    style NoCharge fill:#fff3e0
```

**WARNING:** This is **software inference only**. No hardware, circuits, relays, or MOSFETs exist in the repository. Source: `src/drone/perception/charging.py`.

---

## 8. Diagrams NOT Available (Required Hardware Missing)

| Diagram | Reason | Confidence |
|---------|--------|------------|
| Power distribution diagram | No power system documentation | D |
| Contact charging dock architecture | No CAD, schematics, or dock docs | D |
| Charging interlock flowchart | No interlock hardware/code | D |
| Circuit diagrams | No circuit files anywhere in repo | D |
| PCB layouts | No PCB files | D |
| Airframe assembly | No airframe documentation | D |

---

## 9. Recommended Additional Diagrams (For Student to Create)

Based on verified architecture, the following diagrams should be created for the academic report:

1. **Overall system block diagram** — Use Mermaid source #1 above
2. **MAVLink communication architecture** — PC/Pi ↔ FC serial link
3. **Flight mode encoding decision tree** — Use Mermaid source #2 above
4. **Telemetry processing pipeline** — Use Mermaid source #4 above
5. **Health evaluation state machine** — Use Mermaid source #6 above
6. **Mission execution flowchart** — Use Mermaid source #5 above
7. **Software module dependency graph** — From file 04_SOFTWARE_ARCHITECTURE.md
8. **Dashboard page navigation** — LiveView, FlightHealth, MissionPlanner, PlantHealth, Logs
