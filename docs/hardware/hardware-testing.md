# Hardware Testing Matrix

This document records hardware testing results for the Autonomous Smart Farming Drone. Testing status is separated into three categories:

1. **PASS** — Tested and verified
2. **PARTIAL** — Partially tested or verified under limited conditions
3. **NOT TESTED** — Not yet tested

## Test Results

| Component | Test Performed | Result | Evidence | Status |
|-----------|--------------|--------|----------|--------|
| Pixhawk 2.4.8 (ArduPilot) | Heartbeat detection on COM9 | PASS | Live probe: `autopilot=3`, `type=2`, VID:PID `1209:5741` | PASS |
| Pixhawk 2.4.8 (ArduPilot) | Mode switching (HOLD→LOITER, POSCTL→POSHOLD, AUTO→AUTO, ALTCTL→ALT_HOLD) | PASS | Live API + FC heartbeat confirm | PASS |
| MAVLink link | Auto-detect, reconnect on replug | PASS | Live log: `heartbeat restored` | PASS |
| Disease detection model | PC inference (~20ms) | PASS | Direct Python test on `cropguard.static-int8.onnx` | PASS |
| Disease detection (field) | Healthy corn 88%, leaf scorch 82% | PASS | User field test screenshots | PASS |
| Camera | Live feed 640×480 | PASS | User field test screenshot | PASS |
| GPS | Field acquisition | PASS | User field test | PASS |
| Battery | Field telemetry | PASS | User field test | PASS |
| Charging (IMAX B6) | Physical charging test | NOT TESTED | No charging test data in repo | NOT TESTED |
| Wi-Fi connectivity | Network connectivity | NOT TESTED | No Wi-Fi test data in repo | NOT TESTED |
| Servo pan-tilt | Camera gimbal control | NOT TESTED | No gimbal test data in repo | NOT TESTED |

## Test Notes

- **Flight testing:** The drone has been armed and flown outdoors in field testing. Flight logs (.tlog/.bin) have not been committed to the repository.
- **Disease detection:** Verified on Raspberry Pi with camera during field testing. Model file `cropguard.static-int8.onnx` (23.8 MB) verified loading and inference (~20ms) on PC.
- **Charging:** The IMAX B6 3S LiPo balanced charger is physical hardware. Software voltage-trend detection is implemented. Physical charging tests have **not** been performed.
- **Wi-Fi:** API runs on port 8000. Wi-Fi connectivity testing has not been documented in the repository.
- **Servo pan-tilt:** Camera gimbal control has not been tested in the repository.
