"""CSI camera backend selection in CameraService.

Covers the picamera2 branch wiring only: dispatch on `cfg.type`, graceful
unavailability when the optional package is missing, and a stubbed end-to-end
capture loop without hardware.
"""
import builtins
import sys
from types import SimpleNamespace

import numpy as np

from drone.perception.stream import CameraService, _camera_kind, _Picamera2Capture

# Captured before any test monkeypatches builtins.__import__: a fake importer
# must delegate to the real one, otherwise delegating re-enters itself.
_REAL_IMPORT = builtins.__import__


def cam_cfg(**kw):
    base = dict(enabled=True, type="auto", width=1280, height=720, fps=15, device="")
    base.update(kw)
    return SimpleNamespace(**base)


# ---------------------------------------------------------------- dispatch
def test_camera_kind_parses_type():
    assert _camera_kind(cam_cfg(type="picamera2")) == "picamera2"
    assert _camera_kind(cam_cfg(type="CSI")) == "csi"
    assert _camera_kind(cam_cfg()) == "auto"
    assert _camera_kind(SimpleNamespace()) == "auto"


def test_picamera2_missing_is_graceful(monkeypatch):
    """No picamera2 package -> CAMERA_UNAVAILABLE, never a crash or import."""
    def fake_import(name, *a, **k):
        if name == "picamera2":
            raise ImportError("no picamera2")
        return _REAL_IMPORT(name, *a, **k)

    monkeypatch.setattr("builtins.__import__", fake_import)
    svc = CameraService(cam_cfg(type="picamera2"), record_dir="data/recordings")
    cap = svc._open_capture(cv2=None)  # the picamera2 branch never touches cv2
    assert cap is None


def test_picamera2_branch_uses_libcamera_not_v4l2(monkeypatch):
    """type=picamera2 must pick _Picamera2Capture and never call the V4L2 sweep."""

    def fake_import(name, *a, **k):
        if name == "picamera2":
            return sys.modules["tests_fake_picamera2"]
        return _REAL_IMPORT(name, *a, **k)

    class FakeCam:
        def __init__(self):
            self.conf = None

        def create_video_configuration(self, main, controls):
            self.conf = dict(main=main, controls=controls)
            return self.conf

        def configure(self, conf):
            pass

        def start(self):
            pass

        def capture_array(self, wait=None):
            return np.zeros((480, 640, 3), np.uint8)

        def stop(self):
            pass

        def close(self):
            pass

    cam = FakeCam()
    fake = SimpleNamespace(Picamera2=lambda: cam)
    monkeypatch.setitem(sys.modules, "tests_fake_picamera2", fake)
    monkeypatch.setattr("builtins.__import__", fake_import)

    svc = CameraService(cam_cfg(type="picamera2", width=640, height=480))
    cap = svc._open_capture(cv2=None)
    assert isinstance(cap, _Picamera2Capture)
    ok, frame = cap.read()
    assert ok and frame.shape == (480, 640, 3)
    assert cam.conf is not None  # configured through libcamera path
    cap.release()


def test_picamera2_frames_are_returned_as_bgr(monkeypatch):
    """libcamera's BGR888 stream carries RGB bytes - they must be exchanged.

    Verified against `rpicam-still` on the OV5647: the raw array's first
    channel holds RED, so handing it to OpenCV unchanged shows blue objects as
    red and red objects as blue. The whole pipeline (JPEG encoding, the
    disease model, hazard detection) speaks BGR, so the backend has to swap.
    """
    def fake_import(name, *a, **k):
        if name == "picamera2":
            return sys.modules["tests_fake_picamera2"]
        return _REAL_IMPORT(name, *a, **k)

    # A frame that is unambiguously blue in RGB order.
    rgb_blue = np.zeros((4, 4, 3), np.uint8)
    rgb_blue[..., 2] = 255  # red channel high -> the object is blue

    class FakeCam:
        def create_video_configuration(self, main, controls):
            return SimpleNamespace(main=main, controls=controls)

        def configure(self, conf):
            pass

        def start(self):
            pass

        def capture_array(self, wait=None):
            return rgb_blue

        def stop(self):
            pass

        def close(self):
            pass

    fake = SimpleNamespace(Picamera2=lambda: FakeCam())
    monkeypatch.setitem(sys.modules, "tests_fake_picamera2", fake)
    monkeypatch.setattr("builtins.__import__", fake_import)

    svc = CameraService(cam_cfg(type="picamera2", width=640, height=480))
    cap = svc._open_capture(cv2=None)
    ok, frame = cap.read()
    assert ok
    # In BGR the blue channel carries the blue value.
    assert int(frame[0, 0, 0]) == 255, "blue must land in the BGR blue channel"
    assert int(frame[0, 0, 2]) == 0, "red must not leak into the BGR red channel"
    assert frame.flags["C_CONTIGUOUS"], "OpenCV needs a contiguous array"
    cap.release()


def test_auto_type_keeps_v4l2_sweep(monkeypatch):
    """type=auto must route to the V4L2/Bayer sweep (device probe), not picamera2."""
    calls = []

    def fake_import(name, *a, **k):
        if name == "picamera2":
            raise ImportError("must not be imported for auto")
        return _REAL_IMPORT(name, *a, **k)

    monkeypatch.setattr("builtins.__import__", fake_import)
    svc = CameraService(cam_cfg(type="auto"), record_dir="data/recordings")

    # The sweep calls cv2.VideoCapture; a stub that always fails to open means
    # "no camera" — and crucially no picamera2 import was attempted.
    class FakeCV2:
        CAP_V4L2 = 0
        CAP_PROP_FOURCC = 1
        CAP_PROP_CONVERT_RGB = 2
        CAP_PROP_FRAME_WIDTH = 3
        CAP_PROP_FRAME_HEIGHT = 4
        CAP_PROP_BUFFERSIZE = 5

        @staticmethod
        def VideoWriter_fourcc(*a):
            return 0

        @staticmethod
        def VideoCapture(*a, **k):
            calls.append("VideoCapture")
            return SimpleNamespace(
                isOpened=lambda: False,
                release=lambda: None,
                set=lambda *a, **k: False,
                get=lambda *a, **k: 0,
            )

    cap = svc._open_capture(cv2=FakeCV2)
    assert cap is None
    assert "VideoCapture" in calls


# ------------------------------------------------------- Windows device pick
def test_windows_skips_blank_camera_index(monkeypatch):
    """An IR/black device at index 0 must not shadow the real webcam at index 1."""
    import drone.perception.stream as stream_mod

    monkeypatch.setattr(stream_mod.platform, "system", lambda: "Windows")
    opened = []

    class FakeCap:
        def __init__(self, index):
            self.index = index
            self.released = False

        def isOpened(self):
            return not self.released

        def set(self, *a, **k):
            return True

        def get(self, prop):
            return 1280 if prop == FakeCV2.CAP_PROP_FRAME_WIDTH else 720

        def read(self):
            frame = np.zeros((48, 64, 3), np.uint8)
            if self.index != 0:
                frame[:] = 120  # a real, non-blank image
            return True, frame

        def release(self):
            self.released = True

    class FakeCV2:
        CAP_DSHOW = 700
        CAP_PROP_FOURCC = 1
        CAP_PROP_CONVERT_RGB = 2
        CAP_PROP_FRAME_WIDTH = 3
        CAP_PROP_FRAME_HEIGHT = 4
        CAP_PROP_BUFFERSIZE = 5

        @staticmethod
        def VideoWriter_fourcc(*a):
            return 0

        @staticmethod
        def VideoCapture(index, backend=None):
            opened.append(index)
            return FakeCap(index)

    svc = CameraService(cam_cfg(device="0"))
    cap = svc._open_capture(cv2=FakeCV2)

    assert cap is not None
    assert svc._device_hint == 1, "should pick the real webcam at index 1"
    assert opened[0] == 1, "index 1 is probed first to avoid the IR/black device"


def test_windows_returns_none_when_all_devices_blank(monkeypatch):
    import drone.perception.stream as stream_mod

    monkeypatch.setattr(stream_mod.platform, "system", lambda: "Windows")

    class BlankCap:
        def isOpened(self):
            return True

        def set(self, *a, **k):
            return True

        def get(self, prop):
            return 640

        def read(self):
            return True, np.zeros((8, 8, 3), np.uint8)

        def release(self):
            pass

    class FakeCV2:
        CAP_DSHOW = 700
        CAP_PROP_FOURCC = 1
        CAP_PROP_CONVERT_RGB = 2
        CAP_PROP_FRAME_WIDTH = 3
        CAP_PROP_FRAME_HEIGHT = 4
        CAP_PROP_BUFFERSIZE = 5

        @staticmethod
        def VideoWriter_fourcc(*a):
            return 0

        @staticmethod
        def VideoCapture(index, backend=None):
            return BlankCap()

    svc = CameraService(cam_cfg(device="0"))
    assert svc._open_capture(cv2=FakeCV2) is None


def test_snapshot_requires_ready_status():
    """Never hand back a cached black warm-up frame as a snapshot."""
    svc = CameraService(cam_cfg(), record_dir="data/recordings")
    svc._running = True
    svc._status = "STARTING"
    svc._jpeg = b"not-a-real-jpeg"
    assert svc.snapshot(wait_s=0.2) is None


# ------------------------------------------------- CSI configured, USB fitted
def test_picamera2_falls_back_to_a_usb_webcam(monkeypatch):
    """type=picamera2 must not rule out a USB webcam when libcamera is empty.

    A Pi with `camera.type: picamera2` and a USB camera plugged in used to
    report CAMERA_UNAVAILABLE forever: the libcamera branch returned early and
    the V4L2 sweep that would have found the webcam never ran.
    """
    def fake_import(name, *a, **k):
        if name == "picamera2":
            # libcamera is installed but reports "No cameras available!".
            def no_camera():
                raise RuntimeError("No camera number 0 found")
            return SimpleNamespace(Picamera2=no_camera)
        return _REAL_IMPORT(name, *a, **k)

    monkeypatch.setattr("builtins.__import__", fake_import)

    opened = []

    class FakeCap:
        def isOpened(self):
            return True

        def set(self, *a, **k):
            return True

        def get(self, prop):
            return 640 if prop == FakeCV2.CAP_PROP_FRAME_WIDTH else 480

        def read(self):
            return True, np.full((48, 64, 3), 90, np.uint8)

        def release(self):
            pass

    class FakeCV2:
        CAP_V4L2 = 200
        CAP_PROP_FOURCC = 1
        CAP_PROP_CONVERT_RGB = 2
        CAP_PROP_FRAME_WIDTH = 3
        CAP_PROP_FRAME_HEIGHT = 4
        CAP_PROP_BUFFERSIZE = 5

        @staticmethod
        def VideoWriter_fourcc(*a):
            return 0

        @staticmethod
        def VideoCapture(dev, backend=None):
            opened.append(dev)
            return FakeCap()

    svc = CameraService(cam_cfg(type="picamera2", width=640, height=480))
    cap = svc._open_capture(cv2=FakeCV2)

    assert cap is not None, "the USB webcam should have been found"
    assert opened, "the V4L2 sweep must run after libcamera finds nothing"


def test_candidate_devices_skip_isp_and_codec_nodes(tmp_path, monkeypatch):
    """Only real capture sources are probed; pipeline stages stall on open."""
    import drone.perception.stream as stream_mod

    # Build a fake /sys/class/video4linux plus /dev/video* listing.
    sysroot = tmp_path / "video4linux"
    names = {
        "video0": "unicam-image",
        "video10": "bcm2835-codec-decode",
        "video13": "bcm2835-isp-output0",
        "video18": "bcm2835-codec-image_fx",
        "video19": "rpi-hevc-dec",
        "video2": "USB2.0 Camera",
    }
    for node, name in names.items():
        d = sysroot / node
        d.mkdir(parents=True)
        (d / "name").write_text(name + "\n")

    monkeypatch.setattr("glob.glob", lambda p: ["/dev/" + n for n in names])
    real_open = open

    def fake_open(path, *a, **k):
        p = str(path)
        if p.startswith("/sys/class/video4linux/"):
            node = p.split("/sys/class/video4linux/", 1)[1].split("/", 1)[0]
            return real_open(sysroot / node / "name", *a, **k)
        return real_open(path, *a, **k)

    monkeypatch.setattr("builtins.open", fake_open)

    svc = CameraService(cam_cfg(type="picamera2"))
    devs = svc._candidate_devices("")

    assert "/dev/video0" in devs, "a CSI capture node is a real source"
    assert "/dev/video2" in devs, "a USB webcam node is a real source"
    for pipeline in ("/dev/video10", "/dev/video13", "/dev/video18",
                     "/dev/video19"):
        assert pipeline not in devs, f"{pipeline} is a pipeline stage"


def test_configured_device_is_probed_first():
    svc = CameraService(cam_cfg(type="auto", device="/dev/video7"))
    assert svc._candidate_devices("/dev/video7")[0] == "/dev/video7"


def test_picamera2_read_is_bounded_by_a_timeout():
    """A wedged sensor must not block the capture thread forever.

    capture_array() waits indefinitely when the sensor stops delivering, which
    froze the live view. The capture is now requested with a timeout, so a
    stalled camera is reported as a failed read and the device is reopened.
    """
    from drone.perception.stream import _Picamera2Capture

    seen = {}

    class StuckCam:
        def capture_array(self, wait=None):
            seen["wait"] = wait
            raise TimeoutError("Timed out")

    cap = _Picamera2Capture((640, 480), 15)
    cap._cam = StuckCam()

    ok, frame = cap.read(timeout_s=0.1)
    assert ok is False
    assert frame is None
    assert seen["wait"] == 0.1, "the timeout must reach picamera2"


def test_picamera2_read_falls_back_for_an_older_api():
    """picamera2 versions that only accept True/False still work."""
    from drone.perception.stream import _Picamera2Capture

    class OldCam:
        def capture_array(self, wait=None):
            if wait not in (True, False, None):
                raise TypeError("wait must be a bool")
            return np.zeros((480, 640, 3), np.uint8)

    cap = _Picamera2Capture((640, 480), 15)
    cap._cam = OldCam()

    ok, frame = cap.read()
    assert ok is True
    assert frame.shape == (480, 640, 3)


def test_picamera2_read_accepts_a_plain_array():
    """Older picamera2 versions return the array directly."""
    from drone.perception.stream import _Picamera2Capture

    class PlainCam:
        def capture_array(self, wait=None):
            return np.zeros((480, 640, 3), np.uint8)

    cap = _Picamera2Capture((640, 480), 15)
    cap._cam = PlainCam()

    ok, frame = cap.read()
    assert ok is True
    assert frame.shape == (480, 640, 3)


def test_v4l2_device_path_becomes_an_index():
    """OpenCV's V4L2 backend refuses a /dev path; it must be given the index.

    Passing the path emits "backend is generally available but can't be used
    to capture by name" and yields no frames even on a working camera, so
    every V4L2 open goes through _v4l2_target first.
    """
    from drone.perception.stream import _v4l2_target

    assert _v4l2_target("/dev/video0") == 0
    assert _v4l2_target("/dev/video2") == 2
    assert _v4l2_target("/dev/video13") == 13
    # Anything that is not a plain video node is passed through untouched.
    assert _v4l2_target("/dev/ttyUSB0") == "/dev/ttyUSB0"
    assert _v4l2_target(0) == 0


def test_try_geometry_opens_v4l2_by_index(monkeypatch):
    """The sweep must hand cv2 an int, not a /dev path, on Linux."""
    import drone.perception.stream as stream_mod

    monkeypatch.setattr(stream_mod.platform, "system", lambda: "Linux")
    seen = []

    class FakeCap:
        def isOpened(self):
            return True

        def set(self, *a, **k):
            return True

        def get(self, prop):
            return 640 if prop == FakeCV2.CAP_PROP_FRAME_WIDTH else 480

        def read(self):
            return True, np.full((8, 8, 3), 80, np.uint8)

        def release(self):
            pass

    class FakeCV2:
        CAP_V4L2 = 200
        CAP_PROP_FOURCC = 1
        CAP_PROP_CONVERT_RGB = 2
        CAP_PROP_FRAME_WIDTH = 3
        CAP_PROP_FRAME_HEIGHT = 4
        CAP_PROP_BUFFERSIZE = 5

        @staticmethod
        def VideoWriter_fourcc(*a):
            return 0

        @staticmethod
        def VideoCapture(target, backend=None):
            seen.append(target)
            return FakeCap()

    svc = CameraService(cam_cfg(type="auto", device="/dev/video4"))
    cap = svc._try_geometry(FakeCV2, "/dev/video4", 640, 480, bayer=False)

    assert cap is not None
    assert seen and seen[0] == 4, f"expected index 4, got {seen[0]!r}"