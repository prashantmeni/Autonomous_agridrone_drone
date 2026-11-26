"""Flight-controller error parsing for both ArduPilot and PX4.

STATUSTEXT / PREARM messages are turned into structured, front-end-ready
error records: code, message, severity, source firmware, and a
human-readable "how to fix" remediation list. Nothing here commands the
aircraft — it only interprets what the flight controller already reports.

ArduPilot prearm messages look like:
    "PreArm: GPS 1: Bad fix"
    "PreArm: Hardware safety switch"
    "PreArm: EKF yaw alignment"
    "PreArm: Baro unhealthy"
    "GCS failsafe on"
    "Battery failsafe"

PX4 messages are free-form but often contain keywords like
"preflight", "check failed", "gps", "battery", "ekf", "compass".
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Any

log = logging.getLogger("drone.mavlink.errors")

# Severity order: INFO < WARN < ERROR < CRITICAL
_SEVERITY_RANK = {"INFO": 0, "WARN": 1, "ERROR": 2, "CRITICAL": 3}


@dataclass
class FlightError:
    code: str
    message: str
    severity: str            # INFO | WARN | ERROR | CRITICAL
    source: str              # "ArduPilot" | "PX4" | "system"
    firmware: int | None     # 3 = ArduPilot, 12 = PX4
    fixable: bool            # operator can act on it without re-flashing
    remediation: list[str]   # "how to solve" steps
    first_seen: float
    last_seen: float
    count: int = 1


# -----------------------------------------------------------------------
# ArduPilot prearm / statustext error catalogue
# Each entry: (regex, code, severity, fixable, [remediation steps])
_ARDUPILOT_ERRORS: list[tuple[re.Pattern, str, str, bool, list[str]]] = [
    (re.compile(r"prearm.*gps.*bad fix", re.I),
     "PREARM_GPS_BAD_FIX", "ERROR", True,
     ["Move to an open area with clear sky view (no trees/buildings overhead).",
      "Wait for GPS fix type 3 (3D) and 8+ satellites.",
      "Check the GPS/MN-L cable is seated in the GPS port (not TELEM)."]),
    (re.compile(r"prearm.*safety switch", re.I),
     "PREARM_SAFETY_SWITCH", "WARN", True,
     ["Press the physical safety button on the flight controller until the LED stops flashing red.",
      "Or disable with: `SET PARAM FS_SAFETY_SWITCH 0` then reboot."]),
    (re.compile(r"prearm.*gcs failsafe", re.I),
     "PREARM_GCS_FAILSAFE", "WARN", True,
     ["Connect a Ground Control Station (Mission Planner / QGroundControl) to the telemetry link.",
      "Or disable with: `SET PARAM FS_GCS_FAILSAFE 0` (not recommended for flight)."]),
    (re.compile(r"prearm.*fence.*position", re.I),
     "PREARM_FENCE_POSITION", "ERROR", True,
     ["The geofence needs a home position: arm once with GPS fix, or set `FENCE_ENABLE 0` to disable."]),
    (re.compile(r"prearm.*ekf.*yaw", re.I),
     "PREARM_EKF_YAW", "WARN", True,
     ["Rotate the vehicle slowly through yaw while stationary so the EKF aligns.",
      "Ensure the compass is calibrated and not near metal/magnets."]),
    (re.compile(r"prearm.*ahrs.*align", re.I),
     "PREARM_AHRS_ALIGN", "WARN", True,
     ["Keep the vehicle completely still for 10–20 seconds after power-up.",
      "Calibrate the accelerometer (Mission Planner → Calibrate → Accel Calibration)."]),
    (re.compile(r"prearm.*baro.*unhealthy", re.I),
     "PREARM_BARO_UNHEALTHY", "ERROR", False,
     ["Barometer is unhealthy — likely a hardware fault.",
      "Check the baro sensor connection; may need FC repair or replacement."]),
    (re.compile(r"prearm.*compass", re.I),
     "PREARM_COMPASS", "ERROR", True,
     ["Run compass calibration (Mission Planner → Calibrate → Compass Calibration).",
      "Move away from metal objects, magnets, and current-carrying wires."]),
    (re.compile(r"prearm.*accel", re.I),
     "PREARM_ACCEL", "ERROR", True,
     ["Run accelerometer calibration (Mission Planner → Calibrate → Accel Calibration).",
      "Keep the vehicle level and still during calibration."]),
    (re.compile(r"battery failsafe", re.I),
     "BATTERY_FAILSAFE", "CRITICAL", True,
     ["Return to land immediately — battery is critically low.",
      "Check battery voltage in the dashboard; replace or recharge the battery."]),
    (re.compile(r"gcs failsafe", re.I),
     "GCS_FAILSAFE", "ERROR", True,
     ["Restore the telemetry link (check radio/USB connection to the FC).",
      "Verify the GCS is running and on the correct baud rate/port."]),
    (re.compile(r"rc failsafe", re.I),
     "RC_FAILSAFE", "ERROR", True,
     ["Turn on the RC transmitter and check throttle channel.",
      "Verify RC calibration in Mission Planner."]),
    (re.compile(r"mode failsafe", re.I),
     "MODE_FAILSAFE", "ERROR", True,
     ["Set a valid failsafe mode: `SET PARAM FS_THR_MODE 1` (RTL) or 0 (hold)."]),
    (re.compile(r"ekf", re.I),
     "EKF_ERROR", "ERROR", True,
     ["Calibrate compass and accelerometer.",
      "Check GPS quality; move away from magnetic interference.",
      "Ensure the FC is isolated from vibration (soft mounts)."]),
    (re.compile(r"vibration", re.I),
     "HIGH_VIBRATION", "WARN", True,
     ["Check motor mounting and propeller balance.",
      "Add soft damping between the FC and the frame."]),
    (re.compile(r"low battery", re.I),
     "LOW_BATTERY", "WARN", True,
     ["Return to land and replace/recharge the battery."]),
]


# -----------------------------------------------------------------------
# PX4 error catalogue (keyword-based, since messages are free-form)
_PX4_ERRORS: list[tuple[re.Pattern, str, str, bool, list[str]]] = [
    (re.compile(r"gps|global position", re.I),
     "PX4_GPS_ERROR", "ERROR", True,
     ["Move to an open area with clear sky view.",
      "Wait for GPS lock; check the GPS cable and compass calibration."]),
    (re.compile(r"preflight.*check|prearm", re.I),
     "PX4_PREFLIGHT_FAIL", "ERROR", True,
     ["Run the preflight check in QGroundControl and resolve each red item.",
     "Common causes: compass, gyro, accelerometer not calibrated."]),
    (re.compile(r"compass", re.I),
     "PX4_COMPASS_ERROR", "ERROR", True,
     ["Calibrate the compass (QGroundControl → Sensors → Compass).",
      "Move away from metal/magnetic interference."]),
    (re.compile(r"gyro|imu", re.I),
     "PX4_IMU_ERROR", "ERROR", True,
     ["Calibrate the gyro/IMU (QGroundControl → Sensors → Gyro Calibration).",
      "Keep the vehicle still during calibration."]),
    (re.compile(r"battery", re.I),
     "PX4_BATTERY_ERROR", "WARN", True,
     ["Return to land; check battery voltage and replace/recharge."]),
    (re.compile(r"ekf|estimator", re.I),
     "PX4_EKF_ERROR", "ERROR", True,
     ["Calibrate compass, accelerometer, and gyro.",
      "Check GPS fix and move away from magnetic interference."]),
    (re.compile(r"link|telemetry|datalink", re.I),
     "PX4_LINK_ERROR", "ERROR", True,
     ["Restore the telemetry link; check radio/USB connection to the FC."]),
    (re.compile(r"arm|disarm", re.I),
     "PX4_ARM_ERROR", "ERROR", True,
     ["Resolve all preflight checks before arming.",
      "Check that the safety switch is not engaged (if fitted)."]),
]


def _match(text: str, table: list[tuple[re.Pattern, str, str, bool, list[str]]]
           ) -> tuple[str, str, bool, list[str]] | None:
    """Return (code, severity, fixable, remediation) for the first matching rule."""
    for pattern, code, severity, fixable, remediation in table:
        if pattern.search(text):
            return code, severity, fixable, remediation
    return None


def _classify(text: str, firmware: int | None) -> FlightError | None:
    """Classify one STATUSTEXT line into a FlightError, or None if noise."""
    lower = text.lower()
    # Skip informational noise that is not an error/prearm condition.
    noise = ("arming", "disarmed", "mode:", "mission", "waypoint", "home set",
             "parameter", "reset", "arming check", "estop", "throttle")
    if any(n in lower for n in noise) and not any(k in lower for k in
                                                  ("fail", "error", "bad", "unsafe", "critical")):
        return None

    table = _ARDUPILOT_ERRORS if firmware == 3 else _PX4_ERRORS
    match = _match(text, table)
    if match is None:
        # Unknown statustext — still surface it so the operator sees it.
        return FlightError(
            code="STATUSTEXT_UNKNOWN",
            message=text,
            severity="WARN",
            source="PX4" if firmware == 12 else "ArduPilot",
            firmware=firmware,
            fixable=True,
            remediation=["Review the message in Mission Planner / QGroundControl.",
                         "If it persists, search the ArduPilot / PX4 docs for this text."],
            first_seen=0.0, last_seen=0.0,
        )
    code, severity, fixable, remediation = match
    return FlightError(
        code=code,
        message=text,
        severity=severity,
        source="ArduPilot" if firmware == 3 else "PX4",
        firmware=firmware,
        fixable=fixable,
        remediation=remediation,
        first_seen=0.0, last_seen=0.0,
    )


class FlightErrorMonitor:
    """Tracks active flight-controller errors from STATUSTEXT.

    Errors expire after EXPIRE_S of silence from the FC. Duplicate messages
    increment count and refresh last_seen instead of creating new records.
    """

    EXPIRE_S = 30.0

    def __init__(self, firmware: int | None = None):
        self.firmware = firmware
        self._errors: dict[str, FlightError] = {}
        self._order: list[str] = []  # insertion order, newest first

    def set_firmware(self, firmware: int | None) -> None:
        if self.firmware != firmware:
            self.firmware = firmware
            # Re-classify is not possible without history; just clear.
            self._errors.clear()
            self._order = []

    def ingest(self, text: str, ts: float | None = None) -> None:
        """Process one STATUSTEXT line."""
        if ts is None:
            import time
            ts = time.time()
        err = _classify(text, self.firmware)
        if err is None:
            return
        if err.code in self._errors:
            existing = self._errors[err.code]
            existing.count += 1
            existing.last_seen = ts
            # Escalate severity if repeated often.
            if existing.count >= 5 and _SEVERITY_RANK[existing.severity] < _SEVERITY_RANK["ERROR"]:
                existing.severity = "ERROR"
        else:
            err.first_seen = ts
            err.last_seen = ts
            self._errors[err.code] = err
            self._order.insert(0, err.code)

    def active(self, now: float | None = None) -> list[FlightError]:
        """Return currently-active errors (not expired), sorted by severity."""
        import time
        if now is None:
            now = time.time()
        active = [e for e in self._errors.values()
                  if now - e.last_seen <= self.EXPIRE_S]
        active.sort(key=lambda e: (_SEVERITY_RANK.get(e.severity, 0), e.last_seen),
                    reverse=True)
        return active

    def snapshot(self, now: float | None = None) -> list[dict]:
        """JSON-serialisable snapshot of active errors."""
        return [
            {
                "code": e.code,
                "message": e.message,
                "severity": e.severity,
                "source": e.source,
                "firmware": e.firmware,
                "fixable": e.fixable,
                "remediation": e.remediation,
                "first_seen": e.first_seen,
                "last_seen": e.last_seen,
                "count": e.count,
                "age_s": round((now or __import__("time").time()) - e.last_seen, 1),
            }
            for e in self.active(now)
        ]

    def clear(self) -> None:
        self._errors.clear()
        self._order = []
