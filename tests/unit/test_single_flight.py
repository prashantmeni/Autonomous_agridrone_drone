"""Tests for the single-flight guard around disease analysis.

A tiled scan costs ~40 s on a Raspberry Pi, so overlapping scans peg the CPU
and can trip the under-voltage warning. The guard must run one scan and hand
its result to every caller that was waiting.
"""
from __future__ import annotations

import threading
import time

from drone.perception.crop_ai import _SingleFlight


def test_concurrent_callers_share_one_scan():
    guard = _SingleFlight()
    calls = {"n": 0, "active": 0, "max_active": 0}
    lock = threading.Lock()

    def work():
        with lock:
            calls["n"] += 1
            calls["active"] += 1
            calls["max_active"] = max(calls["max_active"], calls["active"])
        time.sleep(0.4)
        with lock:
            calls["active"] -= 1
        return {"n": calls["n"]}

    results: list = []
    threads = [threading.Thread(target=lambda: results.append(guard.run(work)))
               for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert calls["n"] == 1
    assert calls["max_active"] == 1
    assert len(results) == 5
    assert all(r["n"] == 1 for r in results)


def test_a_later_call_runs_a_fresh_scan():
    guard = _SingleFlight()
    assert guard.run(lambda: {"n": 1}) == {"n": 1}
    assert guard.run(lambda: {"n": 2}) == {"n": 2}


def test_the_guard_is_released_when_the_scan_fails():
    guard = _SingleFlight()

    def boom():
        raise RuntimeError("scan failed")

    try:
        guard.run(boom)
    except RuntimeError:
        pass

    # A failed scan must not leave the guard stuck: the next call runs.
    assert guard.busy is False
    assert guard.run(lambda: {"ok": True}) == {"ok": True}


def test_busy_reports_a_running_scan():
    guard = _SingleFlight()
    started = threading.Event()
    release = threading.Event()

    def work():
        started.set()
        release.wait(timeout=5)
        return {"ok": True}

    t = threading.Thread(target=lambda: guard.run(work))
    t.start()
    started.wait(timeout=5)
    assert guard.busy is True
    release.set()
    t.join(timeout=5)
    assert guard.busy is False
