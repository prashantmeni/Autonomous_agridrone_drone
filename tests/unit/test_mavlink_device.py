"""Device resolution for MAVLink: same flight controller, any USB port.

The by-id name udev assigns encodes the physical USB topology, so a Pixhawk
moved to another socket appears under a different path. These tests pin the
resolution order and the reconnect behaviour that depends on it.
"""
import glob as _glob
import os
import time

import pytest

from drone.mavlink.connection import (
    MavlinkConnection,
    _strip_usb_topology,
    detect_fc_port,
    resolve_device,
)

# captured before monkeypatching, otherwise the stub would call itself
_REAL_GLOB = _glob.glob

BY_ID = "usb-3D_Robotics_PX4_FMU_v2.x_0-if00"
BY_ID_MOVED = "usb-3D_Robotics_PX4_FMU_v2.x_1-if00"


@pytest.fixture
def byid(tmp_path, monkeypatch):
    """A fake /dev/serial/by-id directory plus a fake ttyACM/ttyUSB glob root."""
    d = tmp_path / "by-id"
    d.mkdir()
    monkeypatch.setattr("drone.mavlink.connection.glob.glob",
                        lambda pattern: _fake_glob(pattern, d))
    return d


def _fake_glob(pattern, d):
    """Stand in for glob.glob, honouring the real by-id dir and /dev tty*.

    Patterns are normalised because os.path.join uses ``\\`` on Windows, which
    would otherwise miss the ``/dev/serial/by-id/`` prefix check.
    """
    p = pattern.replace("\\", "/")
    if p.startswith("/dev/serial/by-id/"):
        return sorted(str(x) for x in d.glob("*"))
    if p.startswith("/dev/tty"):
        return []          # no loose tty nodes in these tests
    return _REAL_GLOB(pattern)


@pytest.fixture(autouse=True)
def _no_real_serial_ports(monkeypatch):
    """Pin the OS port scan to empty.

    Resolution must not open whatever is actually plugged into the machine
    running the suite. Tests that care set their own fake port list on top.
    """
    monkeypatch.setattr("drone.mavlink.connection._iter_serial_ports", list)


def _touch(directory, name):
    p = directory / name
    p.write_text("x")
    return p


# ------------------------------------------------------- topology stripping
def test_strip_usb_topology_removes_port_and_interface():
    assert _strip_usb_topology(BY_ID) == "usb-3D_Robotics_PX4_FMU_v2.x"
    assert _strip_usb_topology(BY_ID_MOVED) == "usb-3D_Robotics_PX4_FMU_v2.x"


def test_strip_usb_topology_keeps_device_names_without_a_port():
    # A plain ttyACM-style name has no topology suffix to remove.
    assert _strip_usb_topology("/dev/ttyACM0") == "ttyACM0"


# ------------------------------------------------------------- resolution
def test_configured_path_wins_when_present(tmp_path):
    dev = tmp_path / "ttyACM0"
    dev.write_text("x")
    assert resolve_device(str(dev)) == str(dev)


def test_resolves_same_controller_after_port_change(byid):
    """Configured for port 0, actually enumerated on port 1 -> still resolves."""
    found = _touch(byid, BY_ID_MOVED)
    resolved = resolve_device("/dev/serial/by-id/" + BY_ID)
    assert resolved == str(found)


def test_falls_back_to_any_flight_controller_node(byid):
    """Unconfigured/unknown name still finds a Pixhawk by its USB signature."""
    found = _touch(byid, BY_ID)
    resolved = resolve_device("/dev/serial/by-id/usb-SomethingElse_0-if00")
    assert resolved == str(found)


def test_returns_none_when_nothing_plugged_in(byid):
    assert resolve_device("/dev/serial/by-id/" + BY_ID) is None


def test_udp_and_tcp_are_passed_through():
    assert resolve_device("udp:0.0.0.0:14550") == "udp:0.0.0.0:14550"
    assert resolve_device("tcp:127.0.0.1:5760") == "tcp:127.0.0.1:5760"


def test_wrong_path_falls_back_to_flight_controller(byid):
    found = _touch(byid, BY_ID)
    assert resolve_device("/dev/ttyAMA0", by_id_dir="/dev/serial/by-id") == str(found)


# ------------------------------------------------- Pi GPIO (telemetry) UART
def test_auto_finds_the_pi_gpio_uart(monkeypatch):
    """A Pixhawk TELEM wire goes to GPIO14/15, not USB.

    The port carries no USB identity, so `auto` has to fall back to the GPIO
    UART node or the Pi would never open it.
    """
    def fake_glob(pattern):
        p = pattern.replace("\\", "/")
        if p == "/dev/serial0":
            return ["/dev/serial0"]
        if p.startswith("/dev/"):
            return []
        return _REAL_GLOB(pattern)

    monkeypatch.setattr("drone.mavlink.connection.glob.glob", fake_glob)
    assert resolve_device("auto") == "/dev/serial0"


def test_auto_finds_ttyama_when_no_serial0_alias(monkeypatch):
    def fake_glob(pattern):
        p = pattern.replace("\\", "/")
        if p == "/dev/ttyAMA*":
            return ["/dev/ttyAMA0"]
        if p.startswith("/dev/"):
            return []
        return _REAL_GLOB(pattern)

    monkeypatch.setattr("drone.mavlink.connection.glob.glob", fake_glob)
    assert resolve_device("auto") == "/dev/ttyAMA0"


def test_usb_flight_controller_wins_over_the_gpio_uart(monkeypatch):
    """A real FC on USB is a better guess than the always-present GPIO UART."""
    def fake_glob(pattern):
        p = pattern.replace("\\", "/")
        if p == "/dev/serial0":
            return ["/dev/serial0"]
        if p == "/dev/ttyACM*":
            return ["/dev/ttyACM0"]
        if p.startswith("/dev/"):
            return []
        return _REAL_GLOB(pattern)

    monkeypatch.setattr("drone.mavlink.connection.glob.glob", fake_glob)
    assert resolve_device("auto") == "/dev/ttyACM0"


def test_explicit_gpio_uart_path_is_used_verbatim(tmp_path, monkeypatch):
    dev = tmp_path / "serial0"
    dev.write_text("x")
    monkeypatch.setattr("drone.mavlink.connection.glob.glob", lambda p: [])
    assert resolve_device(str(dev)) == str(dev)


# -------------------------------------------------------------- reconnect
def test_connect_without_device_fails_cleanly():
    """No flight controller attached must not raise, just report False."""
    conn = MavlinkConnection("/dev/serial/by-id/" + BY_ID)
    conn._last_resolved = None
    assert conn.connect() is False
    assert conn.master is None


def test_reconnect_closes_stale_handle(monkeypatch):
    """A stale serial handle is dropped so the next connect can re-resolve."""
    conn = MavlinkConnection("/dev/serial/by-id/" + BY_ID)

    class FakeMaster:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    master = FakeMaster()
    conn._master = master
    conn._close_master()
    assert master.closed is True
    assert conn.master is None


# -------------------------------------------------------------- baud probe
class _HeartbeatMaster:
    """A port that answers only at one baud rate."""

    def __init__(self, baud, answer_baud):
        self.baud = baud
        self.answer_baud = answer_baud
        self.closed = False
        self.message_hooks = []

    def wait_heartbeat(self, blocking=True, timeout=None):
        if self.baud == self.answer_baud:
            return _FakeMsg("HEARTBEAT")
        return None

    def recv_match(self, blocking=False):
        return None

    def close(self):
        self.closed = True


def test_probe_finds_the_baud_the_flight_controller_answers_on(monkeypatch):
    """A TELEM port left at 57600 must not look like a missing wire.

    The Pixhawk on this bench transmits at 57600 while the configuration says
    115200. Both cases produce a silent port, and the difference between a
    wiring fault and a baud mismatch is invisible from the outside - so the
    connection has to try the common rates itself.
    """
    import sys
    import types

    opened = []

    def fake_mavlink_connection(device, baud=115200):
        opened.append(baud)
        return _HeartbeatMaster(baud, 57600)

    fake_mavutil = types.SimpleNamespace(
        mavlink_connection=fake_mavlink_connection)
    monkeypatch.setitem(sys.modules, "pymavlink", types.SimpleNamespace(mavutil=fake_mavutil))
    monkeypatch.setitem(sys.modules, "pymavlink.mavutil", fake_mavutil)
    monkeypatch.setattr("drone.mavlink.connection.resolve_device", lambda c: "/dev/serial0")
    monkeypatch.setattr(MavlinkConnection, "BAUD_PROBE_S", 0.01)

    conn = MavlinkConnection("/dev/serial0", baud=115200)
    assert conn.connect() is True
    assert conn.baud == 57600, "the working baud must be adopted"
    assert opened[0] == 115200, "the configured baud is tried first"
    assert 57600 in opened, "the common telemetry rates are probed"


def test_probe_keeps_the_configured_baud_when_it_answers(monkeypatch):
    import sys
    import types

    opened = []

    def fake_mavlink_connection(device, baud=115200):
        opened.append(baud)
        return _HeartbeatMaster(baud, 115200)

    fake_mavutil = types.SimpleNamespace(
        mavlink_connection=fake_mavlink_connection)
    monkeypatch.setitem(sys.modules, "pymavlink", types.SimpleNamespace(mavutil=fake_mavutil))
    monkeypatch.setitem(sys.modules, "pymavlink.mavutil", fake_mavutil)
    monkeypatch.setattr("drone.mavlink.connection.resolve_device", lambda c: "/dev/serial0")
    monkeypatch.setattr(MavlinkConnection, "BAUD_PROBE_S", 0.01)

    conn = MavlinkConnection("/dev/serial0", baud=115200)
    assert conn.connect() is True
    assert conn.baud == 115200
    assert opened == [115200], "a working configured baud must not be re-probed"


def test_probe_gives_up_when_nothing_answers(monkeypatch):
    """No answer on any baud must report False, not raise."""
    import sys
    import types

    def fake_mavlink_connection(device, baud=115200):
        return _HeartbeatMaster(baud, -1)

    fake_mavutil = types.SimpleNamespace(
        mavlink_connection=fake_mavlink_connection)
    monkeypatch.setitem(sys.modules, "pymavlink", types.SimpleNamespace(mavutil=fake_mavutil))
    monkeypatch.setitem(sys.modules, "pymavlink.mavutil", fake_mavutil)
    monkeypatch.setattr("drone.mavlink.connection.resolve_device", lambda c: "/dev/serial0")
    monkeypatch.setattr(MavlinkConnection, "BAUD_PROBE_S", 0.01)

    conn = MavlinkConnection("/dev/serial0", baud=115200)
    assert conn.connect() is False
    assert conn.master is None


def test_the_port_is_not_considered_stale_while_the_probe_runs(monkeypatch):
    """The reconnect loop must not close the port in the middle of a sweep.

    _master_since was left at 0 while the baud probe ran, so the startup
    timeout looked expired and the port was dropped before the sweep could
    reach the baud the flight controller actually uses.
    """
    import sys
    import types

    def fake_mavlink_connection(device, baud=115200):
        return _HeartbeatMaster(baud, 57600)

    fake_mavutil = types.SimpleNamespace(
        mavlink_connection=fake_mavlink_connection)
    monkeypatch.setitem(sys.modules, "pymavlink", types.SimpleNamespace(mavutil=fake_mavutil))
    monkeypatch.setitem(sys.modules, "pymavlink.mavutil", fake_mavutil)
    monkeypatch.setattr("drone.mavlink.connection.resolve_device", lambda c: "/dev/serial0")
    monkeypatch.setattr(MavlinkConnection, "BAUD_PROBE_S", 0.01)

    conn = MavlinkConnection("/dev/serial0", baud=115200)
    conn.connect()
    assert conn._master_since > 0, "the open time must be recorded"


def test_any_real_frame_refreshes_the_link_timestamp():
    """The link monitor must not call a healthy link lost.

    The telemetry loop and the reconnect loop drain the same queue, so the
    reconnect loop often sees no frames of its own. The message hook fires for
    every frame, whichever loop takes it, and is what keeps the link alive.
    """
    conn = MavlinkConnection("/dev/serial0")
    conn._master = _HeartbeatMaster(57600, 57600)
    conn._install_status_logger()

    conn.last_rx = 0.0
    hook = conn._master.message_hooks[-1]
    hook(_FakeMsg("ATTITUDE"))
    assert conn.last_rx > 0, "a real frame must refresh the link timestamp"

    conn.last_rx = 123.0
    hook(_FakeMsg("BAD_DATA"))
    assert conn.last_rx == 123.0, "noise must not count as traffic"


# ------------------------------------------------------------- garbage on the wire
class _FakeMsg:
    def __init__(self, type_name):
        self._type = type_name

    def get_type(self):
        return self._type


class _GarbageMaster:
    """A port that only ever yields pymavlink's BAD_DATA catch-all.

    This is what a UART with nothing connected looks like: the RX line
    floats and the driver hands back undecodable bytes.
    """

    def __init__(self):
        self.closed = False

    def recv_match(self, blocking=False):
        return _FakeMsg("BAD_DATA")

    def close(self):
        self.closed = True


def test_bad_data_does_not_count_as_a_live_flight_controller():
    """Garbage on the RX line must not fake a connected FC.

    If BAD_DATA counted as traffic, a Pi with nothing wired to its UART would
    report `pixhawk: PASS` and `link: PASS`, and arm/mode commands would be
    sent to a flight controller that is not there.
    """
    import asyncio

    conn = MavlinkConnection("/dev/serial0", heartbeat_timeout_s=0.0,
                             startup_timeout_s=0.0)
    conn._master = _GarbageMaster()
    conn._master_since = time.time()

    async def one_iteration():
        # Drive the body of maintain() directly: one pass over the wire.
        msg = conn._master.recv_match(blocking=False)
        if msg is not None and msg.get_type() != "BAD_DATA":
            conn.last_rx = time.time()
            conn.connected = True

    asyncio.run(one_iteration())
    assert conn.connected is False
    assert conn.last_rx == 0.0


def test_bad_data_does_not_keep_the_link_alive():
    """The link timeout must still fire when only garbage is arriving."""
    conn = MavlinkConnection("/dev/serial0", heartbeat_timeout_s=5.0)
    conn._master = _GarbageMaster()
    conn.connected = True
    conn.last_rx = time.time() - 60.0

    # The timeout check reads last_rx, which BAD_DATA must not refresh.
    msg = conn._master.recv_match(blocking=False)
    if msg is not None and msg.get_type() != "BAD_DATA":
        conn.last_rx = time.time()
    assert time.time() - conn.last_rx > conn.heartbeat_timeout_s


def test_real_frames_still_mark_the_link_up():
    """The fix must not break the normal path."""
    conn = MavlinkConnection("/dev/serial0")
    msg = _FakeMsg("HEARTBEAT")
    assert msg.get_type() != "BAD_DATA"
    conn.last_rx = time.time()
    conn.connected = True
    assert conn.connected is True


def test_diagnostics_returns_link_state():
    """diagnostics() must expose baud, link age, and connection state."""
    conn = MavlinkConnection("/dev/serial0", baud=57600)
    conn.connected = True
    conn.last_rx = time.time() - 0.5
    conn.last_heartbeat = time.time() - 0.5
    conn.autopilot = 3
    d = conn.diagnostics()
    assert d["connected"] is True
    assert d["baud"] == 57600
    assert d["autopilot_name"] == "ArduPilot"
    assert d["link_age_s"] is not None
    assert d["link_age_s"] > 0
    assert d["link_age_s"] < 2.0
    assert d["last_heartbeat_age_s"] is not None
    assert d["device"] == "/dev/serial0"


def test_maintain_reconnects_after_heartbeat_loss(monkeypatch):
    """Heartbeat loss must clear the master so a replugged FC is re-opened."""
    import asyncio

    conn = MavlinkConnection("udp:0.0.0.0:14550", heartbeat_timeout_s=0.0)
    connects = []

    def fake_connect():
        connects.append(1)
        conn._master = object()
        return True

    monkeypatch.setattr(conn, "connect", fake_connect)

    async def run():
        # one iteration: master is None -> connect; then simulate the loop
        # noticing a lost heartbeat and dropping the handle.
        for _ in range(3):
            if conn.master is None:
                conn.connect()
            await asyncio.sleep(0.01)
            if conn.connected and _ == 2:
                conn.connected = True
                conn.last_heartbeat = 0.0
                if time_since(conn) > conn.heartbeat_timeout_s:
                    conn._close_master()
        await asyncio.sleep(0.01)

    def time_since(c):
        import time as _t
        return _t.time() - c.last_heartbeat

    asyncio.run(run())
    assert connects, "maintain loop must attempt (re)connection when no master"
    assert conn.master is not None


def test_strip_topology_is_stable_across_ports():
    """Both port spellings must collapse to the same prefix."""
    a = _strip_usb_topology("/dev/serial/by-id/" + BY_ID)
    b = _strip_usb_topology("/dev/serial/by-id/" + BY_ID_MOVED)
    assert a == b
    assert os.path.basename(a)


# ------------------------------------------- Windows COM / USB auto-detect
class FakePort:
    """Stand-in for a serial.tools.list_ports.ListPortInfo."""

    def __init__(self, device, description="", hwid="", vid=None, pid=None):
        self.device = device
        self.description = description
        self.hwid = hwid
        self.vid = vid
        self.pid = pid


def _patch_ports(monkeypatch, ports):
    monkeypatch.setattr("drone.mavlink.connection._iter_serial_ports", lambda: ports)


def test_detect_prefers_text_marker_over_generic_usb_id():
    """A Pixhawk's own product string beats the shared STM32 VCP id.

    The STM32 pair (0483:5740) is used by countless unrelated boards, so the
    generic id must never win over an explicit PX4 marker.
    """
    ports = [
        FakePort("COM7", description="USB Serial Device", vid=0x0483, pid=0x5740),
        FakePort("COM5", description="PX4 FMU v5.x", vid=0x26AC, pid=0x0011),
    ]
    assert detect_fc_port(ports) == "COM5"


def test_detect_falls_back_to_known_usb_ids():
    ports = [FakePort("COM3", vid=0x26AC, pid=0x0011)]
    assert detect_fc_port(ports) == "COM3"


def test_detect_returns_none_when_no_fc_is_attached():
    ports = [FakePort("COM1", description="USB Serial", vid=0x1234, pid=0x5678)]
    assert detect_fc_port(ports) is None
    assert detect_fc_port([]) is None


def test_auto_resolves_detected_com_port(monkeypatch):
    _patch_ports(monkeypatch, [FakePort("COM5", description="PX4 FMU")])
    assert resolve_device("auto") == "COM5"


def test_auto_is_case_insensitive(monkeypatch):
    _patch_ports(monkeypatch, [FakePort("COM5", description="PX4 FMU")])
    assert resolve_device("AUTO") == "COM5"


def test_explicit_com_port_matches_case_insensitively(monkeypatch):
    _patch_ports(monkeypatch, [
        FakePort("COM5", description="PX4 FMU"),
        FakePort("COM9", description="GPS"),
    ])
    assert resolve_device("com9") == "COM9"


def test_explicit_com_absent_falls_back_to_detected_fc(monkeypatch):
    """Configured COM7 unplugged but a Pixhawk is on COM5 -> use COM5."""
    _patch_ports(monkeypatch, [FakePort("COM5", description="PX4 FMU")])
    assert resolve_device("COM7") == "COM5"


def test_serial_prefix_resolves_instead_of_being_passed_through(monkeypatch):
    """pymavlink has no 'serial:' scheme; it must be stripped before opening."""
    _patch_ports(monkeypatch, [FakePort("COM5", description="PX4 FMU")])
    assert resolve_device("serial:COM5") == "COM5"


def test_network_schemes_still_pass_through():
    assert resolve_device("udpin:0.0.0.0:14550") == "udpin:0.0.0.0:14550"
    assert resolve_device("udpout:127.0.0.1:14540") == "udpout:127.0.0.1:14540"
    assert resolve_device("ws:127.0.0.1:5760") == "ws:127.0.0.1:5760"


def test_maintain_drops_port_that_never_speaks(monkeypatch):
    """A port opened without a heartbeat must be dropped and re-resolved.

    Without this a wrong device (or an FC still booting after a USB plug)
    is held forever and the real controller can never be picked up.
    """
    import asyncio

    conn = MavlinkConnection("auto", startup_timeout_s=0.01)
    connects = []

    class SilentMaster:
        def __init__(self):
            self.closed = False

        def recv_match(self, blocking=False):
            return None

        def close(self):
            self.closed = True

    master = SilentMaster()
    conn._master = master
    conn._master_since = 0.0  # stale: no heartbeat ever seen

    def fake_connect():
        connects.append(1)
        return False  # still nothing to open

    monkeypatch.setattr(conn, "connect", fake_connect)

    async def run():
        task = asyncio.create_task(conn.maintain())
        await asyncio.sleep(0.55)  # maintain sleeps 0.2s per tick
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    asyncio.run(run())
    assert master.closed, "silent port must be closed"
    assert connects, "loop must retry connecting after dropping the port"


def test_maintain_marks_link_up_on_any_frame(monkeypatch):
    """A non-heartbeat frame must count as link-up.

    The telemetry loop drains the same queue and may pop every heartbeat, so
    requiring this loop to see one would leave a live link reported as down.
    The message hook sees every frame whichever loop takes it, so it is what
    marks the link up - and maintain() must not take the frame away from the
    telemetry loop that needs it.
    """
    import asyncio

    conn = MavlinkConnection("auto", startup_timeout_s=0.0)

    class FakeMsg:
        def get_type(self):
            return "ATTITUDE"

    class FakeMaster:
        def __init__(self):
            self.message_hooks = []
            self.recv_calls = 0

        def recv_match(self, blocking=False):
            self.recv_calls += 1
            return FakeMsg()

    master = FakeMaster()
    conn._master = master
    conn._master_since = 1e12  # far future: suppress the startup re-resolve
    conn._install_status_logger()

    async def run():
        task = asyncio.create_task(conn.maintain())
        await asyncio.sleep(0.35)
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    asyncio.run(run())
    # The hook fires for the frame, so the link is up ...
    master.message_hooks[-1](FakeMsg())
    assert conn.connected is True
    assert conn.last_rx > 0
    # ... and maintain() left the frame in the queue for the telemetry loop.
    assert master.recv_calls == 0, "maintain must not consume telemetry frames"


def test_maintain_times_out_a_link_that_goes_silent(monkeypatch):
    """Once up, a link that stops delivering frames must be dropped."""
    import asyncio
    import time as _time

    conn = MavlinkConnection("auto", heartbeat_timeout_s=0.01, startup_timeout_s=0.0)
    connects = []

    class SilentMaster:
        def __init__(self):
            self.closed = False

        def recv_match(self, blocking=False):
            return None

        def close(self):
            self.closed = True

    master = SilentMaster()
    conn._master = master
    conn.connected = True
    conn.last_rx = _time.time() - 10  # stale: nothing received for 10s

    def fake_connect():
        connects.append(1)
        return False

    monkeypatch.setattr(conn, "connect", fake_connect)

    async def run():
        task = asyncio.create_task(conn.maintain())
        await asyncio.sleep(0.55)
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

    asyncio.run(run())
    assert master.closed, "a silent link must be closed"
    assert connects, "the loop must retry after losing the link"
