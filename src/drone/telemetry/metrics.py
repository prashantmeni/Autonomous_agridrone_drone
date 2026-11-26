"""Raspberry Pi stats via psutil. Degraded gracefully when sensors missing.

A metric that cannot be read is reported as ``None``, never as a flattering
default: a missing sensor must not look like an idle CPU or a cool SoC.

The power state is read too. A Pi whose 5 V rail sags reports
"Undervoltage detected!" and then stalls - the camera freezes, the API stops
answering, and eventually the board resets. That looks like a software fault
from the outside, so the under-voltage flags travel with the stats and the
health check turns them into a visible WARN/FAIL.
"""
from __future__ import annotations
import re
import shutil
import subprocess
import time
try: import psutil
except ImportError: psutil = None

# vcgencmd get_throttled bit layout (Raspberry Pi firmware).
_UV_NOW = 0x1              # under-voltage right now
_UV_SOFT_NOW = 0x2         # soft under-voltage right now
_THROTTLED_NOW = 0x4       # clock throttled right now
_UV_BOOT = 0x10000         # under-voltage since boot
_UV_SOFT_BOOT = 0x20000    # soft under-voltage since boot
_THROTTLED_BOOT = 0x40000  # throttled since boot

_throttle_cache: tuple[float, int | None] = (0.0, None)


def _throttled_flags(max_age_s: float = 2.0) -> int | None:
    """Raw ``vcgencmd get_throttled`` flags, or None when unreadable.

    The call forks a helper binary, so the result is cached briefly: the
    dashboard polls health every few seconds and the flags cannot change
    faster than the power rail can sag.
    """
    global _throttle_cache
    now = time.time()
    ts, cached = _throttle_cache
    if cached is not None and now - ts < max_age_s:
        return cached
    flags: int | None = None
    try:
        out = subprocess.run(
            ["vcgencmd", "get_throttled"],
            capture_output=True, text=True, timeout=2.0,
        ).stdout or ""
        m = re.search(r"throttled=(0x[0-9a-fA-F]+)", out)
        if m:
            flags = int(m.group(1), 16)
    except Exception:
        flags = None
    _throttle_cache = (now, flags)
    return flags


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
                 "temp_c": None, "undervoltage": None,
                 "undervoltage_since_boot": None, "throttled_since_boot": None}
    if psutil:
        try:
            # interval=None: the average since the previous call, with no
            # sleep. The old interval=0.1 blocked the API's event loop for
            # 100 ms per health request, which is long enough to stall the
            # MJPEG stream and every other endpoint.
            out["cpu_pct"] = float(psutil.cpu_percent(interval=None))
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
    try:
        flags = _throttled_flags()
        if flags is None:
            pass  # keep the None defaults: unreadable is not "healthy"
        else:
            out["undervoltage"] = bool(flags & (_UV_NOW | _UV_SOFT_NOW))
            out["undervoltage_since_boot"] = bool(flags & (_UV_BOOT | _UV_SOFT_BOOT))
            out["throttled_since_boot"] = bool(flags & _THROTTLED_BOOT)
    except Exception:
        pass
    return out
