"""Mode encoding must match the autopilot that is actually flying.

The heartbeat declares the autopilot (3 = ArduPilot, 12 = PX4) and each speaks
a different dialect: PX4 packs main/sub modes into one 32-bit custom_mode
((sub << 24) | (main << 16)), while ArduPilot uses a plain per-vehicle mode
number (Copter 5 = LOITER, Plane 10 = AUTO). Sending PX4 packing to an
ArduPilot board is silently ignored — the dashboard would show the click
succeed while the vehicle never changes mode.
"""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pymavlink import mavutil

from drone.mavlink import commands as C
from drone.mavlink.telemetry import TelemetryStore

# The real ArduCopter table (a subset), as returned by mode_mapping().
COPTER_MODES = {
    "STABILIZE": 0, "ACRO": 1, "ALT_HOLD": 2, "AUTO": 3, "GUIDED": 4,
    "LOITER": 5, "RTL": 6, "CIRCLE": 7, "LAND": 9, "POSHOLD": 16, "BRAKE": 17,
}


class RecordingMav:
    def __init__(self):
        self.sent = []

    def set_mode_send(self, *a):
        # (target_system, base_mode, custom_mode)
        self.sent.append((a[1], a[2]))


class FakeMaster:
    def __init__(self, mapping=COPTER_MODES):
        self.mav = RecordingMav()
        self._mapping = mapping

    def mode_mapping(self):
        return self._mapping


def conn(autopilot=3, mapping=COPTER_MODES):
    """A connected stand-in; omit autopilot (None) to model an unknown board."""
    c = SimpleNamespace(master=FakeMaster(mapping), connected=True,
                        target_system=1, target_component=1, px4_status=[])
    if autopilot is not None:
        c.autopilot = autopilot
    return c


def last_sent(c):
    assert c.master.mav.sent, "no set_mode was sent"
    return c.master.mav.sent[-1]


# ------------------------------------------------------- ArduPilot encoding
def test_ardupilot_hold_sends_plain_loiter_number():
    """HOLD is a PX4 spelling; ArduPilot calls it LOITER and numbers it 5."""
    c = conn(autopilot=mavutil.mavlink.MAV_AUTOPILOT_ARDUPILOTMEGA)
    assert C.set_mode(c, "HOLD") is True
    base_mode, custom = last_sent(c)
    assert custom == COPTER_MODES["LOITER"] == 5, "must be the plain number"
    assert custom != 0x03040000, "must not be PX4-packed"
    assert base_mode == mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED


def test_ardupilot_position_mode_maps_to_poshold():
    c = conn()
    assert C.set_mode(c, "POSCTL") is True
    assert last_sent(c)[1] == COPTER_MODES["POSHOLD"] == 16


def test_ardupilot_altitude_mode_maps_to_alt_hold():
    c = conn()
    assert C.set_mode(c, "ALTCTL") is True
    assert last_sent(c)[1] == COPTER_MODES["ALT_HOLD"] == 2


def test_ardupilot_stabilized_maps_to_stabilize():
    c = conn()
    assert C.set_mode(c, "STABILIZED") is True
    assert last_sent(c)[1] == COPTER_MODES["STABILIZE"] == 0


def test_ardupilot_passthrough_modes():
    """AUTO/RTL/LAND are spelled the same on both autopilots."""
    for name, want in (("AUTO", 3), ("RTL", 6), ("LAND", 9), ("LOITER", 5)):
        c = conn()
        assert C.set_mode(c, name) is True, name
        assert last_sent(c)[1] == want, name


def test_ardupilot_px4_submode_spelling_resolves_by_submode():
    """AUTO/MISSION (PX4 spelling) must resolve to ArduPilot's AUTO."""
    c = conn()
    assert C.set_mode(c, "AUTO/MISSION") is True
    assert last_sent(c)[1] == COPTER_MODES["AUTO"] == 3


def test_ardupilot_rejects_mode_it_does_not_have():
    """ArduCopter has no TAKEOFF mode (takeoff is a command) — say so."""
    c = conn()
    assert C.set_mode(c, "TAKEOFF") is False
    assert c.master.mav.sent == [], "must not send a made-up number"


def test_ardupilot_rejects_when_vehicle_reports_no_table():
    """A board that never identified itself must not be guessed at."""
    c = conn(mapping=None)
    assert C.set_mode(c, "HOLD") is False
    assert c.master.mav.sent == []


# --------------------------------------------------------- PX4 encoding
def test_px4_packing_is_unchanged():
    """Regression guard: PX4 boards still get the packed main/sub layout."""
    c = conn(autopilot=mavutil.mavlink.MAV_AUTOPILOT_PX4)
    assert C.set_mode(c, "HOLD") is True
    base_mode, custom = last_sent(c)
    assert custom == 0x03040000, "(sub=3 LOITER << 24) | (main=4 AUTO << 16)"
    assert base_mode == mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED


def test_unknown_autopilot_keeps_px4_behaviour():
    """Conns without an autopilot id (legacy fakes) must keep working."""
    c = conn(autopilot=None)
    assert C.set_mode(c, "HOLD") is True
    assert last_sent(c)[1] == 0x03040000


def test_no_connection_rejected():
    c = conn()
    c.connected = False
    assert C.set_mode(c, "HOLD") is False
    assert c.master.mav.sent == []


# ------------------------------------------------------- telemetry naming
def hb(**fields):
    m = SimpleNamespace(_type="HEARTBEAT", **fields)
    m.get_type = lambda: "HEARTBEAT"
    return m


def test_heartbeat_names_ardupilot_copter_modes():
    store = TelemetryStore()
    store.update_from_msg(hb(autopilot=3, type=2, base_mode=81, custom_mode=5))
    assert store.snap.mode == "LOITER"
    store.update_from_msg(hb(autopilot=3, type=2, base_mode=81, custom_mode=0))
    assert store.snap.mode == "STABILIZE"
    store.update_from_msg(hb(autopilot=3, type=2, base_mode=81, custom_mode=16))
    assert store.snap.mode == "POSHOLD"


def test_heartbeat_keeps_unknown_ardupilot_number_raw():
    """A number outside the table is shown raw, never given a wrong name."""
    store = TelemetryStore()
    store.update_from_msg(hb(autopilot=3, type=2, base_mode=81, custom_mode=999))
    assert store.snap.mode == "MODE_999"


def test_heartbeat_names_px4_modes_unchanged():
    store = TelemetryStore()
    store.update_from_msg(hb(autopilot=12, type=2, base_mode=81,
                             custom_mode=(3 << 24) | (4 << 16)))
    assert store.snap.mode == "AUTO/LOITER"


def test_heartbeat_unidentified_autopilot_shows_raw_number():
    store = TelemetryStore()
    store.update_from_msg(hb(autopilot=0, type=2, base_mode=81, custom_mode=7))
    assert store.snap.mode == "MODE_7"
