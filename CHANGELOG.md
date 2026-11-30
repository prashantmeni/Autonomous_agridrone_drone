# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Community health files: contributing guide, security policy, code of conduct,
  issue forms, pull-request template, citation metadata and Dependabot config.
- Documentation index at `docs/README.md`.
- Frontend type-check and production-build job in CI.

### Changed

- Package metadata now describes the ArduPilot deployment and links the
  repository, documentation and issue tracker.
- `make test` runs the same unit + integration suite as CI.
- Docker image builds a non-editable install and hides buffering for logs.

### Fixed

- `docker-compose.yml` was invalid YAML (`image:` was missing a space).
- Removed the stale internal `docs/project-report-audit/` notes that referenced
  files no longer in the repository.

## [0.1.0] - 2026-11-30

### Added

- Raspberry Pi companion computer that talks to ArduPilot over MAVLink 2, with a
  hard authority boundary: ArduPilot owns stabilisation and failsafes.
- Autonomous waypoint missions and boundary-derived boustrophedon survey
  planning (GeoJSON/KML import, coverage generation, mission upload).
- FastAPI backend (REST + four WebSocket channels) and a React/Vite dashboard
  with live video, drone view, mission planner, plant health, disease gallery,
  flight health and logs pages.
- On-device crop-disease detection with ONNX Runtime: a 387-class DINOv2 ViT-B/14
  production model and a 38-class int8 ResNet-50 field-verified model, with
  image-quality gating, tiled inference and vegetation-masked lesion marking.
- ArUco precision landing, geofencing, return-to-home, preflight checks, failsafe
  supervision and health monitoring with honest degraded-state reporting.
- Charging supervision from live flight state and a battery-voltage trend
  (physical charging station is specified, not built).
- Automated test suite (322 unit and integration tests), Ruff linting and a
  GitHub Actions CI workflow.
- Documentation for architecture, hardware, installation, Pi setup, Pixhawk
  setup and recovery, MAVLink, flight modes, missions, surveying, boundary
  mapping, precision landing, obstacle avoidance, disease detection, telemetry,
  safety and troubleshooting.

[Unreleased]: https://github.com/prashantmeni/Autonomous_agridrone_drone/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/prashantmeni/Autonomous_agridrone_drone/releases/tag/v0.1.0
