"""Flight-health evaluation. Never reports READY without real data."""
from __future__ import annotations


def evaluate(snap, cfg, pi_stats: dict, link_timeout_s: float = 15.0) -> dict:
    checks: dict[str, str] = {}
    checks["pixhawk"] = "PASS" if snap.connected else "FAIL"
    gps_ok = (snap.gps_fix or 0) >= 3 and snap.satellites >= cfg.min_satellites
    checks["gps"] = "PASS" if gps_ok else ("FAIL" if cfg.gps_required else "WARN")
    if snap.battery_remaining_pct is None or snap.battery_remaining_pct < 0:
        # No battery telemetry at all (e.g. the FC is powered over USB on a
        # bench). Unknown must not be reported as FAIL.
        checks["battery"] = "UNKNOWN"
    else:
        checks["battery"] = ("PASS" if snap.battery_remaining_pct >= cfg.minimum_battery_percent
                             else "FAIL")
    checks["ekf"] = "UNKNOWN"  # extended when EKF_STATUS_REPORT parsed
    # Link health comes from the connection's own frame clock, not from the
    # snapshot's parse time. The snapshot only advances when a message was
    # parsed into it, and the message queue is shared with the command
    # helpers - so a perfectly healthy link could look stale.
    age = getattr(snap, "link_age_s", None)
    if age is None:
        checks["link"] = "FAIL"       # no frame from the FC has ever arrived
    else:
        checks["link"] = "PASS" if age < link_timeout_s else "FAIL"
    rc_ok, rc_age = snap.rc_status()
    if rc_ok:
        checks["rc"] = "PASS"
    elif rc_age < 0 and not snap.rc_receiver_ok:
        checks["rc"] = "UNKNOWN"  # no RC stream seen yet (MAVLink-control setups have none)
    else:
        checks["rc"] = "WARN"  # receiver seen before but signal stale
    # A companion metric that could not be read is UNKNOWN, not PASS: an
    # unreadable CPU or temperature sensor must not be reported as healthy.
    cpu = pi_stats.get("cpu_pct")
    checks["pi_cpu"] = "UNKNOWN" if cpu is None else ("PASS" if cpu < 90 else "FAIL")
    temp = pi_stats.get("temp_c")
    checks["pi_temp"] = "UNKNOWN" if temp is None else ("PASS" if temp < 75 else "FAIL")
    disk = pi_stats.get("disk_free_pct")
    checks["pi_disk"] = "UNKNOWN" if disk is None else ("PASS" if disk > 10 else "FAIL")
    # A sagging 5 V rail stalls the whole Pi: the camera freezes, the API
    # stops answering and the board eventually resets. That is a power fault,
    # not a camera fault, so it gets its own check instead of being invisible.
    uv = pi_stats.get("undervoltage")
    uv_boot = pi_stats.get("undervoltage_since_boot")
    if uv is None and uv_boot is None:
        checks["pi_power"] = "UNKNOWN"  # not a Raspberry Pi, or vcgencmd absent
    elif uv:
        checks["pi_power"] = "FAIL"     # under-voltage right now
    elif uv_boot:
        checks["pi_power"] = "WARN"     # it happened earlier in this boot
    else:
        checks["pi_power"] = "PASS"
    required = [checks["pixhawk"], checks["battery"]]
    if cfg.gps_required: required.append(checks["gps"])
    if checks["pi_power"] == "FAIL": required.append("FAIL")
    status = "READY" if all(v == "PASS" for v in required) else "DEGRADED"
    if checks["pixhawk"] == "FAIL": status = "FAULT"
    return {"status": status, "checks": checks}
