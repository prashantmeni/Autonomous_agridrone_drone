#!/usr/bin/env python3
"""Check Pixhawk serial + heartbeat. Honest output, no faking."""
import os
import sys

dev = os.environ.get("MAVLINK_CONNECTION", "auto")
print(f"Checking {dev} ...")
try:
    sys.path.insert(0, "src")
    from drone.mavlink.connection import MavlinkConnection, resolve_device
    resolved = resolve_device(dev)
    if resolved is None:
        print(f"MISSING {dev} (no flight controller found)")
        sys.exit(2)
    print(f"FOUND {resolved}" + ("" if resolved == dev else f" (configured {dev})"))
    c = MavlinkConnection(dev, int(os.environ.get("MAVLINK_BAUD", "115200")))
    c.connect()
    ok = c.wait_heartbeat(5.0)
    print("HEARTBEAT " + ("OK" if ok else "TIMEOUT"))
    sys.exit(0 if ok else 1)
except Exception as e:  # noqa: BLE001 - report honestly, never traceback
    print(f"ERROR {e}"); sys.exit(1)
