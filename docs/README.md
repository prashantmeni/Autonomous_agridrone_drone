# Documentation

Guides for installing, operating, testing and extending the Autonomous
Agricultural Drone. Start with the [README](../README.md) for the project
overview, then use the tables below.

## Getting started

| Guide | What it covers |
|---|---|
| [`installation.md`](installation.md) | Python environment, dependencies and first run |
| [`raspberry-pi-setup.md`](raspberry-pi-setup.md) | Raspberry Pi OS, camera, UART and deployment |
| [`pixhawk-setup.md`](pixhawk-setup.md) | Pixhawk/ArduPilot wiring and configuration |
| [`pixhawk-usb-recovery.md`](pixhawk-usb-recovery.md) | Recovering a flight controller over USB |

## Architecture and operation

| Guide | What it covers |
|---|---|
| [`architecture.md`](architecture.md) | Components, data flow and the authority split |
| [`flight-modes.md`](flight-modes.md) | Flight-state machine and mode handling |
| [`mission-planning.md`](mission-planning.md) | Waypoint missions and supervision |
| [`farm-surveying.md`](farm-surveying.md) | Coverage surveying workflows |
| [`boundary-mapping.md`](boundary-mapping.md) | Boundary import and generation |
| [`mavlink.md`](mavlink.md) | MAVLink connections, baud discovery and diagnostics |
| [`telemetry.md`](telemetry.md) | Telemetry, logging and health metrics |

## Perception and autonomy

| Guide | What it covers |
|---|---|
| [`plant-disease-detection.md`](plant-disease-detection.md) | Crop-disease detection in the main application |
| [`precision-landing.md`](precision-landing.md) | ArUco landing and fallback behaviour |
| [`obstacle-avoidance.md`](obstacle-avoidance.md) | Range sensors and avoidance rules |

The standalone AI module has its own guide:
[`ai_disease_detection/README.md`](../ai_disease_detection/README.md).

## Hardware

| Guide | What it covers |
|---|---|
| [`hardware.md`](hardware.md) | Hardware overview and expectations |
| [`hardware/physical-hardware.md`](hardware/physical-hardware.md) | Frame, propulsion, avionics and camera |
| [`hardware/software-integration.md`](hardware/software-integration.md) | Wiring the flight controller to the Pi |
| [`hardware/hardware-testing.md`](hardware/hardware-testing.md) | Bench and pre-flight checks |
| [`hardware/charging-hardware.md`](hardware/charging-hardware.md) | Charging-dock design notes |

## Safety and support

| Guide | What it covers |
|---|---|
| [`safety.md`](safety.md) | Mandatory safety rules and failsafe policy |
| [`troubleshooting.md`](troubleshooting.md) | Common failures and bench diagnostics |

## Contributing to the docs

Documentation fixes are welcome. Keep guides focused, use relative links so the
tree works offline, and update [`CHANGELOG.md`](../CHANGELOG.md) when behaviour
changes. See [`CONTRIBUTING.md`](../CONTRIBUTING.md) for the full workflow.
