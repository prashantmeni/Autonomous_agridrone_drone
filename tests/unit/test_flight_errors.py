"""Flight-error parsing: ArduPilot prearm + PX4 statustext -> structured errors
with remediation guidance."""
from __future__ import annotations

import time

from drone.mavlink.errors import FlightErrorMonitor, _classify


def _err(text: str, firmware: int = 3):
    m = FlightErrorMonitor(firmware=firmware)
    m.ingest(text, time.time())
    return m.active()[0]


# ------------------------------------------------------------------ ArduPilot
def test_ardupilot_prearm_gps_bad_fix():
    e = _err("PreArm: GPS 1: Bad fix", 3)
    assert e.code == "PREARM_GPS_BAD_FIX"
    assert e.severity == "ERROR"
    assert e.fixable is True
    assert any("open area" in s.lower() for s in e.remediation)


def test_ardupilot_prearm_safety_switch():
    e = _err("PreArm: Hardware safety switch", 3)
    assert e.code == "PREARM_SAFETY_SWITCH"
    assert e.severity == "WARN"
    assert any("safety button" in s.lower() for s in e.remediation)


def test_ardupilot_prearm_gcs_failsafe():
    e = _err("PreArm: GCS failsafe on", 3)
    assert e.code == "PREARM_GCS_FAILSAFE"
    assert e.severity == "WARN"


def test_ardupilot_battery_failsafe():
    e = _err("Battery failsafe", 3)
    assert e.code == "BATTERY_FAILSAFE"
    assert e.severity == "CRITICAL"


def test_ardupilot_ekf_error():
    e = _err("PreArm: EKF yaw alignment", 3)
    assert e.code == "PREARM_EKF_YAW"


def test_ardupilot_unknown_still_surfaced():
    e = _err("Some weird ArduPilot message we do not recognise", 3)
    assert e.code == "STATUSTEXT_UNKNOWN"
    assert e.fixable is True
    assert len(e.remediation) > 0


# ------------------------------------------------------------------ PX4
def test_px4_gps_error():
    e = _err("gps 1: bad fix", 12)
    assert e.code == "PX4_GPS_ERROR"
    assert e.severity == "ERROR"


def test_px4_preflight_fail():
    e = _err("preflight check failed: compass", 12)
    assert e.code == "PX4_PREFLIGHT_FAIL"


def test_px4_battery_warning():
    e = _err("battery voltage low", 12)
    assert e.code == "PX4_BATTERY_ERROR"
    assert e.severity == "WARN"


# ------------------------------------------------------------------ noise filtering
def test_routine_arming_message_is_not_an_error():
    m = FlightErrorMonitor(firmware=3)
    m.ingest("Arming motors", time.time())
    assert len(m.active()) == 0


def test_mode_change_is_not_an_error():
    m = FlightErrorMonitor(firmware=3)
    m.ingest("mode: LOITER", time.time())
    assert len(m.active()) == 0


# ------------------------------------------------------------------ expiry / dedup
def test_duplicate_message_increments_count():
    m = FlightErrorMonitor(firmware=3)
    now = time.time()
    m.ingest("PreArm: GPS 1: Bad fix", now)
    m.ingest("PreArm: GPS 1: Bad fix", now + 1)
    active = m.active(now + 1)
    assert len(active) == 1
    assert active[0].count == 2


def test_error_expires_after_30s():
    m = FlightErrorMonitor(firmware=3)
    now = time.time()
    m.ingest("PreArm: GPS 1: Bad fix", now)
    assert len(m.active(now + 31)) == 0


# ------------------------------------------------------------------ snapshot
def test_snapshot_contains_remediation_and_age():
    m = FlightErrorMonitor(firmware=3)
    now = time.time()
    m.ingest("PreArm: GPS 1: Bad fix", now)
    snap = m.snapshot(now + 2)
    assert len(snap) == 1
    assert snap[0]["code"] == "PREARM_GPS_BAD_FIX"
    assert snap[0]["severity"] == "ERROR"
    assert snap[0]["remediation"][0].startswith("Move")
    assert 1.0 <= snap[0]["age_s"] <= 3.0
