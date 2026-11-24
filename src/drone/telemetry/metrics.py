"""Raspberry Pi stats via psutil. Degraded gracefully when sensors missing.

A metric that cannot be read is reported as ``None``, never as a flattering
default: a missing sensor must not look like an idle CPU or a cool SoC.
"""
from __future__ import annotations
import shutil
try: import psutil
except ImportError: psutil = None


def _read_temp() -> float | None:
    """SoC temperature in degrees C, or None when the zone is unreadable."""
    import glob
    for p in sorted(glob.glob("/sys/class/thermal/thermal_zone*/temp")):
        try:
            raw = open(p).read().strip()
            if raw:
                return int(raw) / 1000.0
        except Exception:
            continue
    return None


def pi_stats() -> dict:
    out: dict = {"cpu_pct": None, "ram_pct": None, "disk_free_pct": None,
                 "temp_c": None}
    if psutil:
        try:
            out["cpu_pct"] = float(psutil.cpu_percent(interval=0.1))
        except Exception:
            pass
        try:
            out["ram_pct"] = float(psutil.virtual_memory().percent)
        except Exception:
            pass
        try:
            out["disk_free_pct"] = 100.0 - float(psutil.disk_usage("/").percent)
        except Exception:
            pass
    try:
        out["temp_c"] = _read_temp()
    except Exception:
        pass
    return out
