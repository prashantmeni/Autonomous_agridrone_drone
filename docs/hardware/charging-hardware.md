# Contact-Based Charging Hardware

This document describes the contact-based charging system for the Autonomous Smart Farming Drone. The charging system uses an external **IMAX B6 3S LiPo balanced charger** with conductive contact charging (not inductive wireless charging).

## Charging System Architecture

```
External Charger (IMAX B6 3S LiPo balanced)
    │
    Conductive contact
    ┌─────────────────────────────────┐
    │  Landing Platform               │
    │  • Copper contact pads (+/-)    │
    │  • Insulating gap between pads  │
    └─────────────────────────────────┘
    │
    Conductive contact
    ┌─────────────────────────────────┐
    │  Drone Underside                │
    │  • Onboard electrodes (+/-)     │
    │  • Aligned with platform pads   │
    └─────────────────────────────────┘
    │
    Battery connection
    ┌─────────────────────────────────┐
    │  3S LiPo Battery                │
    │  • Charging via balanced charger│
    └─────────────────────────────────┘
```

## Components

| Component | Description | Type | Status |
|-----------|-------------|------|--------|
| External Charger | IMAX B6 3S LiPo balanced charger | Physical hardware | External to drone |
| Contact Pads | Copper contact pads on landing platform | Physical hardware | Not in repo |
| Onboard Electrodes | Corresponding electrodes under drone | Physical hardware | Not in repo |
| Touchdown Detection | Software inference from flight state | Software | Implemented in `perception/charging.py` |
| Charging Detection | Voltage-trend inference (30s median-of-halves, 10s settle, 0.02V rise threshold) | Software | Implemented in `perception/charging.py` |

## Charging Sequence

1. Drone returns to landing area
2. Visual alignment using ArUco marker (where available)
3. Drone lands on platform
4. Touchdown detected (disarmed, altitude < 0.25m, FSM in LANDED/DISARMED)
5. Contact and electrical safety conditions checked
6. External IMAX B6 charger connected via conductive contacts
7. Charger regulates 3S LiPo battery charging
8. Charging stops at termination condition or fault detection

## Safety Interlocks

- Charging only enabled after touchdown verification
- Relay/MOSFET switching controls charger connection (physical implementation not in repo)
- Reverse-polarity protection (physical circuit, not in repo)
- Overcurrent/overvoltage protection (physical circuit, not in repo)

## Software Detection Logic

The `WirelessChargingStation` class in `src/drone/perception/charging.py` infers charging status from battery voltage trends:

- **Docked condition:** `not armed` AND `altitude < 0.25m` AND `FSM in (LANDED, DISARMED)`
- **Settle period:** 10 seconds (ignore post-motor voltage rebound)
- **Detection window:** 30 seconds
- **Rise threshold:** 0.02V median-of-halves trend
- **Minimum samples:** 5

## Important Distinctions

| Aspect | Status | Evidence |
|--------|--------|----------|
| Software voltage-trend detection | Implemented | `src/drone/perception/charging.py` |
| Physical charging dock hardware | Physical, not in repo | Copper pads, electrodes not in repository |
| IMAX B6 3S LiPo balanced charger | Physical hardware, external | External charger, not controlled by software |
| Automatic charging operation | NOT CLAIMED | No physical test evidence |
| Conductive contact charging | Physical design | Not inductive wireless charging |

**Important:** Automatic contact charging is **not** claimed as operational without physical test evidence. The software detection logic is implemented, but the physical charging dock, copper contact pads, onboard electrodes, relay/MOSFET switching, and IMAX B6 charger integration have not been physically tested in this repository.
