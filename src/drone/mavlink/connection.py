"""MAVLink connection with reconnect. Supports serial/udp/tcp. Never hard-codes device.

On a PC the flight controller arrives as a USB virtual COM port; ``auto`` (or an
explicit ``COM5``) resolves it by USB identity so the link survives replugging.
"""
from __future__ import annotations

import asyncio
import glob
import logging
import os
import time
from collections import deque
from typing import Any

log = logging.getLogger("drone.mavlink")

# Substrings that identify a flight controller's USB-serial node. Checked in
# order against /dev/serial/by-id entries when the configured device is absent.
_FC_MARKERS = ("3D_Robotics", "PX4", "PX4_FMU", "ArduPilot", "APM", "FMU")

# pymavlink understands these prefixes as network endpoints; anything else is
# opened as a serial device (and would be given the baud rate).
_NET_PREFIXES = (
    "udp:", "udpin:", "udpout:", "udpbcast:", "tcp:", "tcpin:",
    "uds:", "unix:", "ws:", "wss:", "wsserver:", "mcast:",
)

# Text a flight controller exposes in its port description/hwid (Windows shows
# e.g. "PX4 FMU v5.x" / "VID_26AC&PID_0011"; Linux shows the product string).
_FC_NAME_MARKERS = (
    "px4", "pixhawk", "ardupilot", "fmu", "cuav", "cubepilot", "cube", "holybro",
)

# Known FC USB vendor:product pairs, used when the text gives nothing away.
# STM32's VCP (0483:5740) is shared by many Pixhawk-compatible boards.
_FC_USB_IDS = {
    (0x26AC, 0x0011), (0x26AC, 0x0012), (0x26AC, 0x0001),  # 3D Robotics / Pixhawk
    (0x2DAE, 0x1001), (0x2DAE, 0x1002),                   # CubePilot Cube
    (0x0483, 0x5740),                                     # STM32 virtual COM port
}


def _iter_serial_ports() -> list[Any]:
    """Every serial port the OS reports. Never raises (pyserial may be absent)."""
    try:
        from serial.tools import list_ports
        return list(list_ports.comports())
    except Exception:  # noqa: BLE001 - no ports is a valid answer
        return []


def detect_fc_port(ports: list[Any] | None = None) -> str | None:
    """Identify a flight controller among attached serial ports.

    Text markers win over USB ids: a Pixhawk's own product string is a
    stronger signal than a generic STM32 VCP pair shared with unrelated
    boards. Returns the device string (``COM5`` on Windows) or ``None``.
    """
    if ports is None:
        ports = _iter_serial_ports()
    for p in ports:
        text = f"{getattr(p, 'description', '')} {getattr(p, 'hwid', '')}".lower()
        if any(marker in text for marker in _FC_NAME_MARKERS):
            return p.device
    for p in ports:
        vid, pid = getattr(p, "vid", None), getattr(p, "pid", None)
        if vid is not None and (vid, pid) in _FC_USB_IDS:
            return p.device
    return None


def _is_com_port(name: str) -> bool:
    """True for an explicit Windows-style ``COM<n>`` spelling."""
    return len(name) > 3 and name[:3].upper() == "COM" and name[3:].isdigit()


def _strip_usb_topology(name: str) -> str:
    """Drop the USB topology suffix from a by-id name.

    udev encodes the physical port in by-id names, e.g.
    ``usb-3D_Robotics_PX4_FMU_v2.x_0-if00``: the ``_0`` is the USB port and
    ``if00`` the interface. The same controller in another socket becomes
    ``..._1-if00``, so both parts must go for the prefix to be port-stable.
    """
    base = os.path.basename(name)
    if "-if" in base:
        base = base.split("-if", 1)[0]
    head, sep, tail = base.rpartition("_")
    if sep and tail.isdigit() and head:
        base = head
    return base


def resolve_device(configured: str, by_id_dir: str = "/dev/serial/by-id") -> str | None:
    """Find the device to open for MAVLink, tolerating USB port changes.

    Resolution order:
      1. ``auto``: any port that identifies as a flight controller (Windows
         COM as well as Linux USB), then the generic chain below;
      2. network targets (``udp:``, ``tcp:``, ``udpin:`` ...) verbatim;
      3. ``serial:`` prefix stripped, then the concrete device below;
      4. an explicit ``COM<n>``, matched case-insensitively, when present;
      5. the configured path verbatim, when it exists;
      6. any by-id entry sharing the configured name's stable prefix (same
         flight controller, different USB port);
      7. any by-id entry that looks like a flight controller;
      8. ``/dev/ttyACM*`` then ``/dev/ttyUSB*``;
      9. on Windows (no /dev nodes at all), a USB scan for an FC.

    Returns ``None`` when nothing is plugged in. Never raises.
    """
    cfg = (configured or "").strip()

    if cfg.lower() == "auto":
        port = detect_fc_port()
        if port:
            return port
        cfg = ""  # nothing identified yet: fall through to the generic chain

    if cfg.startswith(_NET_PREFIXES):
        return cfg

    if cfg.startswith("serial:"):
        cfg = cfg[7:].strip()

    if _is_com_port(cfg):
        ports = _iter_serial_ports()
        for p in ports:
            if p.device.upper() == cfg.upper():
                return p.device
        # The asked-for COM port is absent (unplugged / other COM number):
        # fall back to any detected flight controller, the same tolerance the
        # Linux chain has for a wrong /dev path.
        return detect_fc_port(ports)

    if cfg and os.path.exists(cfg):
        return cfg

    if cfg.startswith(by_id_dir.rstrip("/") + "/"):
        prefix = _strip_usb_topology(cfg)
        matches = sorted(glob.glob(os.path.join(by_id_dir, prefix + "*")))
        if matches:
            return matches[0]

    try:
        entries = sorted(glob.glob(os.path.join(by_id_dir, "*")))
    except OSError:
        entries = []
    for entry in entries:
        if any(marker.lower() in os.path.basename(entry).lower() for marker in _FC_MARKERS):
            return entry

    for pattern in ("/dev/ttyACM*", "/dev/ttyUSB*"):
        matches = sorted(glob.glob(pattern))
        if matches:
            return matches[0]

    # The Pi's 40-pin GPIO UART (GPIO14 TX / GPIO15 RX), which is how a
    # Pixhawk's TELEMETRY port is usually wired to a Pi: no USB adapter in
    # between, so nothing identifies the port by name. `/dev/serial0` is the
    # stable alias for it (it points at /dev/ttyAMA0 on a Pi 4 once
    # `dtoverlay=miniuart-bt` has moved Bluetooth off the PL011).
    for pattern in ("/dev/serial0", "/dev/ttyAMA*"):
        matches = sorted(glob.glob(pattern))
        if matches:
            return matches[0]

    # Windows has no /dev nodes, so an unresolved path ends in the USB scan.
    if os.name == "nt":
        return detect_fc_port()
    return None


class MavlinkConnection:
    # Telemetry baud rates to try when the configured one gets no answer. A
    # flight controller's TELEM port is often left at 57600 while the
    # configuration says 115200; the symptom is a completely silent link that
    # looks exactly like a wiring fault. Probing turns that into a log line.
    BAUD_PROBES = (115200, 57600, 38400, 230400, 19200, 9600)
    BAUD_PROBE_S = 2.0
    # After a full failed sweep, leave the port alone for a while instead of
    # reopening it every reconnect cycle.
    PROBE_COOLDOWN_S = 15.0
    # Persisted working-baud state file. Survives reboots so the Pi starts at
    # the proven rate instead of probing from 115200 every time.
    BAUD_STATE_FILE = "data/mavlink_baud.json"

    def __init__(self, connection_string: str, baud: int = 115200,
                 heartbeat_timeout_s: float = 5.0, reconnect_delay_s: float = 2.0,
                 startup_timeout_s: float = 15.0):
        self.connection_string = connection_string
        self.baud = baud
        self.heartbeat_timeout_s = heartbeat_timeout_s
        self.reconnect_delay_s = reconnect_delay_s
        # A port that opens but never speaks (wrong device, FC still booting)
        # must be dropped and re-resolved instead of being held forever.
        self.startup_timeout_s = startup_timeout_s
        self._master: Any = None
        self._master_since = 0.0
        self.connected = False
        self.last_heartbeat = 0.0
        # Time of the last frame of any kind seen from the FC. Link-loss
        # detection uses this rather than last_heartbeat: heartbeats are only
        # 1 Hz and the telemetry loop drains the same queue, so waiting for a
        # heartbeat this particular loop happens to pop makes the timeout flappy.
        self.last_rx = 0.0
        # MAV_AUTOPILOT id from the last HEARTBEAT (3=ArduPilot, 12=PX4).
        # None until the first heartbeat arrives; set_mode falls back to PX4
        # packing then, and a reconnect clears it so the next board re-declares.
        self.autopilot: int | None = None
        self._cmd_seq = 0
        self._routers: list[tuple[str, Any]] = []
        self.px4_status: deque = deque(maxlen=20)  # (ts, text) — PX4 STATUSTEXT history
        # Baud rates already proven to answer, most recent first. A working
        # rate is tried before any probe, so a reconnect is instant.
        self._known_bauds: list[int] = []
        self._probe_blocked_until = 0.0
        # Load any baud rate proven on a previous boot.
        self._load_known_baud()
        # Flight-controller error monitor (ArduPilot prearm + PX4 statustext).
        from .errors import FlightErrorMonitor
        self.errors = FlightErrorMonitor()

    def register_router(self, msg_type: str, handler) -> None:
        """Route one MAVLink message type to ``handler(msg)``.

        Routers live on the connection, not the socket, so they survive
        reconnects. They are invoked from the message hook, which fires on
        whichever loop pulls the message off the wire — the telemetry and
        maintain loops drain the link with ``recv_match(blocking=False)`` and
        discard anything they do not use, so a router is the only reliable way
        to observe messages like MISSION_CURRENT.
        """
        self._routers.append((msg_type, handler))

    def clear_routers(self) -> None:
        self._routers.clear()

    @property
    def resolved_device(self) -> str | None:
        """The device currently in use, or the one that would be opened."""
        return getattr(self._master, "port", None) or self._last_resolved

    _last_resolved: str | None = None

    def connect(self) -> bool:
        from pymavlink import mavutil
        device = resolve_device(self.connection_string)
        if device is None:
            ports = ", ".join(p.device for p in _iter_serial_ports()) or "none"
            log.warning("MAVLink: no flight controller found (configured %s); serial ports: %s",
                        self.connection_string, ports)
            self._last_resolved = None
            return False
        if device != self.connection_string:
            log.info("MAVLink: using %s (configured %s)", device, self.connection_string)
        self._last_resolved = device
        try:
            if device.startswith(_NET_PREFIXES):
                self._master = mavutil.mavlink_connection(device)
                self._install_status_logger()
            else:
                baud = self._open_serial_with_baud_probe(mavutil, device)
                if baud is None:
                    return False
                self.baud = baud
            self._master_since = time.time()
            log.info(f"MAVLink connecting: {device} @ {self.baud} baud")
            return True
        except Exception as e:
            log.error(f"MAVLink connect failed {device}: {e}")
            self._master = None
            return False

    def _open_serial_with_baud_probe(self, mavutil, device) -> int | None:
        """Open the serial port at a baud the flight controller answers on.

        The configured baud is tried first, then the common telemetry rates.
        A flight controller whose TELEM port runs at 57600 while the config
        says 115200 is otherwise indistinguishable from a missing wire: both
        look like a silent port.
        """
        candidates: list[int] = []
        for baud in [self.baud] + list(self._known_bauds) + list(self.BAUD_PROBES):
            if baud not in candidates:
                candidates.append(baud)

        for baud in candidates:
            try:
                self._master = mavutil.mavlink_connection(device, baud=baud)
            except Exception as e:
                log.error(f"MAVLink connect failed {device} @ {baud}: {e}")
                self._master = None
                continue
            # The port is open now: the startup timeout must be measured from
            # here. Left at 0 the reconnect loop would consider the port to
            # have been open for ever and close it in the middle of the sweep.
            self._master_since = time.time()
            # A failed attempt must not leave the link flagged as up: at the
            # wrong baud the flight controller's stream can still decode into
            # a few plausible-looking frames.
            self.connected = False
            self._install_status_logger()
            try:
                if self.wait_heartbeat(self.BAUD_PROBE_S):
                    if baud != self.baud:
                        log.info("MAVLink: flight controller answered at %d baud "
                                 "(configured %d) - using %d from now on",
                                 baud, self.baud, baud)
                    self._remember_baud(baud)
                    return baud
            except Exception as e:  # noqa: BLE001 - a bad baud is not fatal
                log.debug("MAVLink probe at %d baud failed: %s", baud, e)
            self._close_master()

        self._probe_blocked_until = time.time() + self.PROBE_COOLDOWN_S
        log.warning("MAVLink: no flight controller answered on %s at any baud "
                    "(%s) - check the telemetry wiring and power",
                    device, ", ".join(str(b) for b in candidates))
        return None

    def _remember_baud(self, baud: int) -> None:
        if baud in self._known_bauds:
            self._known_bauds.remove(baud)
        self._known_bauds.insert(0, baud)
        self._probe_blocked_until = 0.0
        self._save_known_baud()

    def _load_known_baud(self) -> None:
        """Load the last-proven baud rate from disk, if any."""
        import json
        from pathlib import Path
        p = Path(self.BAUD_STATE_FILE)
        if not p.is_file():
            return
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            baud = int(data.get("baud", 0))
            device = data.get("device", "")
            if baud and (device == self.connection_string or device == "any"):
                if baud not in self._known_bauds:
                    self._known_bauds.insert(0, baud)
                log.info("MAVLink: remembered baud %d from previous boot", baud)
        except Exception:  # noqa: BLE001 - corrupt state file is not fatal
            pass

    def _save_known_baud(self) -> None:
        """Persist the proven baud rate so reboots skip the probe sweep."""
        import json
        from pathlib import Path
        if not self._known_bauds:
            return
        p = Path(self.BAUD_STATE_FILE)
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({"baud": self._known_bauds[0],
                                     "device": self.connection_string},
                                    indent=2), encoding="utf-8")
        except Exception:  # noqa: BLE001 - state persistence is best effort
            pass

    def diagnostics(self) -> dict:
        """Return a snapshot of MAVLink link state for the dashboard/health."""
        resolved = self.resolved_device or self.connection_string
        return {
            "device": resolved,
            "connection_string": self.connection_string,
            "baud": self.baud,
            "known_bauds": list(self._known_bauds),
            "connected": self.connected,
            "link_age_s": self.link_age_s,
            "last_heartbeat_age_s": (time.time() - self.last_heartbeat
                                     if self.last_heartbeat else None),
            "autopilot": self.autopilot,
            "autopilot_name": self._autopilot_name(),
            "probe_blocked_until": self._probe_blocked_until,
            "px4_status_count": len(self.px4_status),
            "recent_px4_status": [t for _, t in list(self.px4_status)[-5:]],
            "error_count": len(self.errors.active()),
            "active_errors": self.errors.snapshot(),
        }

    def _close_master(self) -> None:
        """Drop the serial handle so the next connect re-resolves the device.

        Without this a flight controller replugged into another USB port leaves
        us holding a stale file descriptor and reconnect can never succeed.
        """
        master, self._master = self._master, None
        self.connected = False
        self._master_since = 0.0
        self.last_rx = 0.0
        self.autopilot = None
        if master is None:
            return
        for attr in ("close",):
            closer = getattr(master, attr, None)
            if callable(closer):
                try:
                    closer()
                except Exception:  # noqa: BLE001 - closing a dead handle is best effort
                    pass

    def _install_status_logger(self):
        """Dispatch every received message: STATUSTEXT logging plus routers.

        Installed on the raw connection so it fires no matter which loop drains
        the message off the wire, and survives outside command wait windows.
        """
        master = self._master
        hooks = getattr(master, "message_hooks", None) if master is not None else None
        if hooks is None:
            return

        def hook(*args):
            m = args[-1]  # pymavlink calls hook(self, msg)
            try:
                mtype = m.get_type()
            except Exception:
                return
            if mtype == "BAD_DATA":
                # Undecodable bytes: a floating RX line produces these
                # constantly. They are not traffic from a flight controller.
                return
            # Any real frame proves the link is up, whichever loop drains the
            # queue. Without this the link monitor only sees the frames its
            # own recv_match() happens to pop - the telemetry loop drains the
            # same queue - and declares a healthy link lost every few seconds.
            now = time.time()
            self.last_rx = now
            if mtype == "HEARTBEAT":
                self.last_heartbeat = now
                # Which mode encoding this board speaks is declared by its
                # autopilot id. Capturing it here (the hook fires for every
                # frame, whichever loop drains the link) lets set_mode pick
                # the right encoding instead of guessing PX4 and being ignored.
                ap = getattr(m, "autopilot", None)
                if ap is not None:
                    self.autopilot = ap
                    self.errors.set_firmware(ap)
            if not self.connected:
                self.connected = True
                log.info("MAVLink link established - telemetry synchronised")
            if mtype == "STATUSTEXT":
                try:
                    text = str(m.text).rstrip("\x00")
                except Exception:
                    text = ""
                if text:
                    self.px4_status.append((time.time(), text))
                    log.warning(f"{self._autopilot_name()}: {text}")
                    # Feed statustext into the error monitor so the dashboard
                    # can show prearm/GPS/battery errors with remediation.
                    self.errors.ingest(text, now)
            for want, fn in tuple(self._routers):
                if want == mtype:
                    try:
                        fn(m)
                    except Exception as e:  # noqa: BLE001 - a router must not kill the link
                        log.warning(f"router for {mtype} failed: {e}")

        hooks.append(hook)

    def wait_heartbeat(self, timeout: float = 10.0) -> bool:
        if self._master is None:
            return False  # nothing opened (no FC attached) — not an error
        try:
            m = self._master.wait_heartbeat(timeout=timeout)
            if m is not None:
                self.connected = True
                self.last_heartbeat = time.time()
                self.last_rx = self.last_heartbeat
                ap = getattr(m, "autopilot", None)
                if ap is not None:
                    self.autopilot = ap
                return True
        except Exception as e:
            log.error(f"heartbeat wait failed: {e}")
        return False

    async def maintain(self):
        """Background reconnect loop. Never issues duplicate dangerous commands.

        Re-resolves the device on every connect, so moving the flight controller
        to another USB port (or replugging it) recovers without a restart.
        """
        while True:
            if self._master is None:
                if time.time() < self._probe_blocked_until:
                    # A full baud sweep just failed; give the flight
                    # controller some time before opening the port again.
                    await asyncio.sleep(self.reconnect_delay_s)
                    continue
                self.connect()
                await asyncio.sleep(self.reconnect_delay_s)
                continue
            try:
                # No recv_match() here on purpose. The telemetry loop and the
                # command helpers read the same queue, and a third reader
                # throws away the frames the app needs: the snapshot then
                # looks stale, the dashboard reports a lost link, and the
                # telemetry fields stop updating. The message hook sees every
                # frame that arrives, so link health is known without taking
                # a single message away from the code that needs it.
                now = time.time()
                if self.connected and now - self.last_rx > self.heartbeat_timeout_s:
                    self._close_master()
                    log.warning("MAVLINK_RECONNECTING: link lost (no frames for %.0fs)",
                                self.heartbeat_timeout_s)
                if (self.startup_timeout_s > 0 and not self.connected
                        and now - self._master_since > self.startup_timeout_s):
                    # Opened a port that never spoke (FC still booting after a
                    # USB plug, or the wrong device): drop it and re-resolve so
                    # a later plug-in of the real controller is picked up.
                    self._close_master()
                    log.warning("MAVLink: no heartbeat after %.0fs - re-resolving device",
                                self.startup_timeout_s)
            except Exception as e:
                log.error(f"MAVLink loop error: {e}")
                self._close_master()
            await asyncio.sleep(0.2)

    @property
    def master(self): return self._master
    @property
    def link_age_s(self) -> float | None:
        """Seconds since the last frame from the flight controller.

        None until the first frame arrives. This is the link's own clock: it
        is fed by the message hook, so it stays accurate no matter which loop
        drains the message queue.
        """
        if not self.last_rx:
            return None
        return time.time() - self.last_rx
    def _autopilot_name(self) -> str:
        """Label for log lines, from the autopilot id the FC declared."""
        return {3: "ArduPilot", 12: "PX4"}.get(self.autopilot, "MAVLink")
    @property
    def target_system(self): return getattr(self._master, "target_system", 1) if self._master else 1
    @property
    def target_component(self): return getattr(self._master, "target_component", 1) if self._master else 1
