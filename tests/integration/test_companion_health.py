"""The companion-computer (Pi) health data must reach the dashboard.

The dashboard renders the CPU load, SoC temperature and free disk from
``/api/health`` - it reads ``pi.cpu_pct``, ``pi.temp_c`` and
``pi.disk_free_pct``. The endpoint used to return only the PASS/FAIL checks,
so every one of those panels showed "Companion stats unavailable" even
though the Pi was reporting perfectly good numbers.
"""
import pytest
from fastapi.testclient import TestClient

from drone.main import build_app
from drone.mavlink.health import evaluate


def _client():
    cfg, dapp, api = build_app("config/development.yaml")
    return TestClient(api), dapp


def test_health_response_carries_the_companion_numbers():
    c, _ = _client()
    body = c.get("/api/health").json()

    assert "pi" in body, "the dashboard reads /api/health -> pi.*, so it must exist"
    pi = body["pi"]
    for key in ("cpu_pct", "temp_c", "disk_free_pct"):
        assert key in pi, f"missing companion metric {key}"


def test_health_response_still_has_the_checks():
    c, _ = _client()
    body = c.get("/api/health").json()
    for key in ("pixhawk", "gps", "battery", "link", "pi_cpu", "pi_temp", "pi_disk"):
        assert key in body["checks"]


def test_unreadable_companion_metrics_are_unknown_not_pass():
    """A missing sensor must not be reported as a healthy Pi."""
    cfg, dapp, api = build_app("config/development.yaml")
    snap = dapp.tstore.snap

    checks = evaluate(snap, cfg.safety, {"cpu_pct": None, "temp_c": None,
                                         "disk_free_pct": None})["checks"]
    assert checks["pi_cpu"] == "UNKNOWN"
    assert checks["pi_temp"] == "UNKNOWN"
    assert checks["pi_disk"] == "UNKNOWN"


def test_measured_companion_metrics_are_still_graded():
    cfg, dapp, api = build_app("config/development.yaml")
    snap = dapp.tstore.snap

    ok = evaluate(snap, cfg.safety, {"cpu_pct": 12.0, "temp_c": 48.0,
                                     "disk_free_pct": 55.0})["checks"]
    assert (ok["pi_cpu"], ok["pi_temp"], ok["pi_disk"]) == ("PASS", "PASS", "PASS")

    bad = evaluate(snap, cfg.safety, {"cpu_pct": 99.0, "temp_c": 90.0,
                                      "disk_free_pct": 2.0})["checks"]
    assert (bad["pi_cpu"], bad["pi_temp"], bad["pi_disk"]) == ("FAIL", "FAIL", "FAIL")


def test_pi_stats_never_invents_a_value():
    """Metrics that cannot be read come back as None, not as a happy default."""
    from drone.telemetry import metrics

    stats = metrics.pi_stats()
    assert set(stats) == {"cpu_pct", "ram_pct", "disk_free_pct", "temp_c",
                          "undervoltage", "undervoltage_since_boot",
                          "throttled_since_boot"}
    for key, value in stats.items():
        assert value is None or isinstance(value, (int, float)), key
        if value is not None:
            assert value >= 0, key


def test_power_state_is_reported_and_graded():
    """A sagging 5 V rail must be visible, not silent.

    Under-voltage makes the Pi stall: the camera freezes, the API stops
    answering and the board eventually resets. That is a power fault, and the
    health endpoint has to say so instead of leaving the camera looking broken.
    """
    cfg, dapp, api = build_app("config/development.yaml")
    snap = dapp.tstore.snap

    unknown = evaluate(snap, cfg.safety, {})["checks"]
    assert unknown["pi_power"] == "UNKNOWN", "an unreadable power flag is not healthy"

    now = evaluate(snap, cfg.safety, {"undervoltage": True})["checks"]
    assert now["pi_power"] == "FAIL"

    earlier = evaluate(snap, cfg.safety, {"undervoltage": False,
                                          "undervoltage_since_boot": True})["checks"]
    assert earlier["pi_power"] == "WARN"

    fine = evaluate(snap, cfg.safety, {"undervoltage": False,
                                       "undervoltage_since_boot": False})["checks"]
    assert fine["pi_power"] == "PASS"


def test_undervoltage_degrades_the_overall_status():
    cfg, dapp, api = build_app("config/development.yaml")
    snap = dapp.tstore.snap
    snap.connected = True

    report = evaluate(snap, cfg.safety, {"undervoltage": True})
    assert report["status"] in ("DEGRADED", "FAULT"), \
        "a Pi running below its voltage limit is not ready to fly"
