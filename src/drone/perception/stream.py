"""Live camera service: frame capture, MJPEG streaming, on-disk video recording.

Honest by design: when no camera device exists every call reports
CAMERA_UNAVAILABLE instead of inventing frames. Recording writes real
MP4 files under data/recordings.
"""
from __future__ import annotations

import logging
import platform
import threading
import time
from datetime import datetime
from pathlib import Path

import numpy as np

log = logging.getLogger("drone.perception.stream")


def _v4l2_target(dev):
    """Turn ``/dev/videoN`` into the index OpenCV's V4L2 backend accepts.

    OpenCV 5.x refuses to open a V4L2 device by name ("backend is generally
    available but can't be used to capture by name") and only takes an index.
    Passing the path therefore never yields frames even on a working camera.
    """
    if isinstance(dev, str) and dev.startswith("/dev/video"):
        tail = dev[len("/dev/video"):]
        if tail.isdigit():
            return int(tail)
    return dev


class _V4L2BayerCapture:
    """Raw capture for 10-bit Bayer V4L2 sensors (e.g. Raspberry Pi OV5647).

    OpenCV cannot decode those natively: the buffer is pulled with
    CONVERT_RGB disabled and demosaiced here. Falls back upstream when the
    device does not negotiate the GB10 format (plain USB webcams).
    """

    def __init__(self, cv2, dev: str, size):
        import numpy as np

        self._cv2 = cv2
        self._np = np
        self.w, self.h = size
        cap = cv2.VideoCapture(_v4l2_target(dev), cv2.CAP_V4L2)
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"GB10"))
        cap.set(cv2.CAP_PROP_CONVERT_RGB, 0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.w)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.h)
        self._cap = cap
        self._bayer = int(cap.get(cv2.CAP_PROP_FOURCC)) == int(
            cv2.VideoWriter_fourcc(*"GB10")
        )

    def negotiated(self) -> bool:
        return self._bayer and self._cap.isOpened()

    def isOpened(self) -> bool:
        return self._cap.isOpened()

    def read(self):
        ok, raw = self._cap.read()
        if not ok or raw is None:
            return False, None
        buf = raw.reshape(-1)
        need = self.w * self.h * 2
        if buf.size < need:
            return False, None
        raw16 = self._np.frombuffer(buf[:need].tobytes(), dtype=self._np.uint16).reshape(
            self.h, self.w
        )
        bgr16 = self._cv2.cvtColor(raw16, self._cv2.COLOR_BayerGB2BGR)
        return True, (bgr16 >> 2).astype(self._np.uint8)

    def release(self) -> None:
        self._cap.release()


class _Picamera2Capture:
    """CSI (MIPI) capture via libcamera/picamera2 — Raspberry Pi camera modules.

    OpenCV's raw V4L2 reads of a unicam device (OV5647/IMX219...) are not
    reliable: the node is a raw Bayer/ISP source that can stall entire
    pipelines, and rgb/sensor buffers are negotiated by libcamera. picamera2
    handles the full ISP path, so this backend is used whenever `type` is
    picamera2/csi/pi. Returns BGR frames (BGR888), matching the pipeline.

    picamera2 is an optional dependency; without it the service reports
    CAMERA_UNAVAILABLE instead of importing a heavy stack.
    """

    def __init__(self, size, fps: int):
        self._size = size
        self._fps = max(1, int(fps))
        self._cam = None

    def open(self) -> bool:
        try:
            from picamera2 import Picamera2
        except Exception as e:
            log.warning("picamera2 backend unavailable: %s", e)
            return False
        try:
            cam = Picamera2()
            w, h = self._size
            # FrameDurationLimits pins the sensor's frame time. Without it the
            # auto-exposure can stretch a frame over a long exposure and the
            # live view looks like it has frozen between updates.
            frame_us = int(1_000_000 / self._fps)
            cam.configure(cam.create_video_configuration(
                main={"size": (w, h), "format": "BGR888"},
                controls={
                    "FrameRate": float(self._fps),
                    "FrameDurationLimits": (frame_us, frame_us),
                },
            ))
            cam.start()
        except Exception as e:
            # No camera fitted: libcamera raises on Picamera2()/configure().
            # This is expected and must not escape as a hard failure - the
            # caller retries until a module is actually connected.
            log.debug("picamera2 open failed (no camera?): %s", e)
            try:
                cam.close()
            except Exception:
                pass
            return False
        self._cam = cam
        return True

    def isOpened(self) -> bool:
        return self._cam is not None

    def read(self, timeout_s: float = 1.5):
        """One frame, with a bounded wait.

        capture_array() blocks forever when the sensor wedges, which freezes
        the capture thread and the live view with it. picamera2 accepts a
        timeout in seconds as the `wait` argument and raises TimeoutError when
        the frame does not arrive, so a stalled camera is reported as a failed
        read and the device gets reopened.
        """
        if self._cam is None:
            return False, None
        try:
            try:
                arr = self._cam.capture_array(wait=timeout_s)
            except TypeError:
                # Older picamera2: wait must be True/False/None. Queue the
                # capture and resolve the Job with the timeout ourselves.
                job = self._cam.capture_array(wait=False)
                getter = getattr(job, "get_result", None) or getattr(job, "result", None)
                arr = getter(timeout=timeout_s) if getter is not None else job
        except TimeoutError:
            log.warning("picamera2 read timed out after %.1fs", timeout_s)
            return False, None
        except Exception as e:
            log.warning("picamera2 read failed: %s", e)
            return False, None
        if arr is None or getattr(arr, "size", 0) == 0:
            return False, None
        # libcamera's "BGR888" main stream carries RGB bytes. Verified against
        # rpicam-still on the OV5647: the array's first channel holds RED, so
        # handing the array to OpenCV unchanged shows blue objects as red and
        # red objects as blue. Everything downstream (JPEG encoding, the
        # disease model, hazard detection) speaks BGR, so the channels are
        # exchanged once, here.
        arr = np.ascontiguousarray(arr[..., ::-1])
        return True, arr  # RGB -> BGR, matches the pipeline expectation

    def release(self) -> None:
        cam, self._cam = self._cam, None
        if cam is not None:
            try:
                cam.stop()
                cam.close()
            except Exception as e:
                log.debug("picamera2 release failed: %s", e)


def _camera_kind(cfg) -> str:
    return (getattr(cfg, "type", "auto") or "auto").strip().lower()


def _is_blank_frame(frame) -> bool:
    """True for an all-black/constant frame.

    Windows laptops commonly expose an IR/Windows-Hello camera at index 0 that
    opens successfully but only ever returns black frames. Accepting it would
    make the live view and disease detection useless, so device selection
    skips it in favour of the next index.
    """
    try:
        return float(frame.mean()) < 5.0 and float(frame.std()) < 1.0
    except Exception:
        return False


class CameraService:
    def __init__(self, cfg, record_dir: str = "data/recordings"):
        self.cfg = cfg
        self.record_dir = Path(record_dir)
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._running = False
        self._cap = None
        self._frame = None          # latest raw BGR frame (ndarray)
        self._jpeg: bytes | None = None
        self._frame_ts = 0.0
        self._status = "NOT_STARTED"
        self._size = (int(cfg.width), int(cfg.height))
        self._fps = max(1, int(cfg.fps))
        self._writer = None
        self._recording = False
        self._recording_path: str | None = None
        self._recording_started = 0.0
        self._frames_written = 0
        self._retrying = False
        self._reconnects = 0
        self._device_hint: int | str | None = None
        # The node the capture was actually opened on, for logs and status.
        self._device: str | None = None

    # ------------------------------------------------------------------ start
    def start(self) -> str:
        if not self.cfg.enabled:
            self._status = "UNAVAILABLE"
            return self._status
        with self._lock:
            if self._running:
                return self._status
            self._running = True
            self._status = "STARTING"
        self._thread = threading.Thread(target=self._run, name="camera-capture", daemon=True)
        self._thread.start()
        time.sleep(0.4)
        return self._status

    # Candidate capture geometries, most preferred first. The configured
    # resolution is tried first, then common sensor fallbacks: CSI sensors
    # such as the IMX219/OV5647 refuse modes they cannot produce and the
    # kernel aborts the whole pipeline with -EINVAL rather than rescaling.
    _FALLBACK_SIZES = ((1280, 720), (1024, 768), (960, 540), (800, 600), (640, 480), (320, 240))

    # Only sensor capture nodes are probed. The bcm2835-isp / rkisp nodes
    # (video10+, video21+) are pipeline stages with no source of their own:
    # opening one just stalls on select() until it times out.
    _DEFAULT_DEVICE = "/dev/video0"

    def _open_capture(self, cv2):
        """Open the camera, negotiating a geometry the sensor actually supports.

        Types picamera2/csi/pi use libcamera first (the reliable path for
        Raspberry Pi camera modules). Everything else, and the fallback when
        libcamera reports no CSI sensor, uses the V4L2 sweep below. Returns an
        opened capture, or None when no geometry yields frames. The granted
        size is written back to self._size so status and recording agree with
        the real frames.
        """
        kind = _camera_kind(self.cfg)
        if kind in ("picamera2", "csi", "pi"):
            cap = _Picamera2Capture(
                (int(self.cfg.width), int(self.cfg.height)), self._fps
            )
            if cap.open():
                log.info("picamera2 camera opened at %sx%s", *self._size)
                return cap
            cap.release()
            # libcamera found no CSI sensor. A USB webcam is still a perfectly
            # good camera, so fall through to the V4L2 sweep instead of
            # reporting UNAVAILABLE just because the configured backend is CSI.
            log.info("picamera2 found no CSI camera; trying V4L2 capture nodes")

        configured = str(getattr(self.cfg, "device", "") or "").strip()
        if platform.system() == "Windows":
            return self._open_windows_capture(cv2, configured or self._DEFAULT_DEVICE)

        # Preferred order: configured geometry first, then fallbacks.
        want = (int(self.cfg.width), int(self.cfg.height))
        sizes = [want] + [s for s in self._FALLBACK_SIZES if s != want]

        for dev in self._candidate_devices(configured):
            for w, h in sizes:
                cap = self._try_geometry(cv2, dev, w, h)
                if cap is not None:
                    self._size = self._negotiated_size(cv2, cap, w, h)
                    self._device = dev
                    log.info("camera opened on %s at %sx%s", dev, *self._size)
                    return cap
        return None

    def _candidate_devices(self, configured: str = "") -> list[str]:
        """Capture nodes to probe, configured device first.

        A USB webcam appears as /dev/videoN next to the Pi's ISP and codec
        pipeline nodes, which have no sensor behind them and stall on open.
        The node's name is the only reliable discriminator, so pipeline
        stages are filtered out and real capture sources are kept.
        """
        import glob as _glob

        devs: list[str] = []
        if configured.startswith("/dev/"):
            devs.append(configured)
        elif configured.isdigit():
            devs.append(f"/dev/video{configured}")

        for node in sorted(_glob.glob("/dev/video*")):
            base = node.rsplit("/", 1)[-1]
            try:
                name = open(
                    f"/sys/class/video4linux/{base}/name"
                ).read().strip().lower()
            except Exception:
                name = ""
            if any(tag in name for tag in
                   ("codec", "isp", "hevc", "stats", "image_fx")):
                continue
            if node not in devs:
                devs.append(node)

        if not devs:
            devs = [self._DEFAULT_DEVICE]
        return devs

    def _open_windows_capture(self, cv2, dev):
        """Probe Windows camera indices until one yields non-blank frames.

        A laptop often exposes several capture devices: an IR/Windows-Hello
        camera, a virtual camera, and the real RGB webcam. Only one of them
        produces usable images. The configured device is tried first, then the
        remaining indices 0-4, and a blank (all-black) device is skipped. The
        winning index is cached so reconnects go straight back to it.
        """
        candidates: list = []
        if self._device_hint is not None:
            candidates.append(self._device_hint)
        raw = str(getattr(self.cfg, "device", "") or "").strip()
        configured = int(raw) if raw.isdigit() else raw
        # Index 0 is frequently an IR / Windows-Hello camera on laptops: it
        # opens but only yields black frames. Probe index 1 first unless the
        # user configured another device or we already know a working one.
        preferred = 1 if configured in ("", "0", 0) else configured
        if preferred not in candidates:
            candidates.append(preferred)
        if configured != "" and configured not in candidates:
            candidates.append(configured)
        for index in range(5):
            if index not in candidates:
                candidates.append(index)

        want = (int(self.cfg.width), int(self.cfg.height))
        sizes = [want] + [s for s in ((640, 480),) if s != want]
        backend = getattr(cv2, "CAP_DSHOW", None)

        for index in candidates:
            for w, h in sizes:
                cap = self._try_geometry(
                    cv2, index, w, h, backend=backend, bayer=False, reject_blank=True
                )
                if cap is not None:
                    self._size = self._negotiated_size(cv2, cap, w, h)
                    self._device_hint = index
                    log.info("camera opened on Windows device %s at %sx%s", index, *self._size)
                    return cap
        return None

    # Bound how long one geometry may stall before we move on. V4L2 nodes
    # that cannot stream block in select() for their full timeout, so without
    # this a multi-geometry sweep takes tens of seconds.
    _PROBE_TIMEOUT_S = 2.5

    def _try_geometry(self, cv2, dev, w: int, h: int, backend=None,
                      bayer: bool = True, reject_blank: bool = False):
        """Try raw-Bayer then plain capture at one geometry; None if no frames.

        `reject_blank` makes the probe skip devices that open but only return
        all-black frames (IR / privacy-shuttered / virtual cameras).
        """
        is_windows = platform.system() == "Windows"

        if bayer and not is_windows:
            try:
                raw = _V4L2BayerCapture(cv2, dev, (w, h))
                if raw.negotiated():
                    ok, _ = raw.read()
                    if ok:
                        log.info("raw bayer capture active at %sx%s", w, h)
                        return raw
                raw.release()
            except Exception as e:
                log.debug("raw bayer capture unavailable on %s at %sx%s: %s", dev, w, h, e)

        cap = None
        try:
            if backend is not None:
                cap = cv2.VideoCapture(dev, backend)
            elif is_windows:
                fallback = getattr(cv2, "CAP_DSHOW", None)
                cap = cv2.VideoCapture(dev, fallback) if fallback is not None else cv2.VideoCapture(dev)
            else:
                # V4L2 takes an index, not a /dev path (see _v4l2_target).
                cap = cv2.VideoCapture(_v4l2_target(dev), cv2.CAP_V4L2)
            if not cap.isOpened():
                cap.release()
                return None
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            t0 = time.time()
            blanks = 0
            while time.time() - t0 < self._PROBE_TIMEOUT_S:
                ok, frame = cap.read()
                if ok and frame is not None:
                    if not reject_blank or not _is_blank_frame(frame):
                        return cap
                    blanks += 1
                    if blanks >= 2:
                        log.info("device %s at %sx%s returns blank frames; skipping",
                                 dev, w, h)
                        break
        except Exception as e:
            log.debug("capture failed on %s at %sx%s: %s", dev, w, h, e)
        try:
            if cap is not None:
                cap.release()
        except Exception:
            pass
        return None

    def _negotiated_size(self, cv2, cap, fallback_w: int, fallback_h: int) -> tuple[int, int]:
        """Read back the geometry the driver actually granted."""
        try:
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        except Exception:
            return fallback_w, fallback_h
        return (w, h) if w > 0 and h > 0 else (fallback_w, fallback_h)

    # Re-probe a missing/removed camera instead of giving up. A CSI module on
    # the Pi's unicam is probed once at boot, so a module fitted (or reseated)
    # later only shows up after the device node is re-created. Rather than
    # requiring a reboot we keep polling with a bounded backoff.
    _RECONNECT_MIN_S = 1.0
    _RECONNECT_MAX_S = 15.0
    # Consecutive failed reads before we treat the device as gone and reopen.
    _READ_FAIL_LIMIT = 5
    # No new frame for this long means the sensor is wedged, not merely
    # dropping one: reopen the device instead of serving a frozen picture.
    _STALE_FRAME_S = 6.0

    def _wait_for_camera(self) -> bool:
        """Poll for a camera until one opens. False means stop() was called."""
        delay = self._RECONNECT_MIN_S
        announced = False
        with self._lock:
            self._retrying = True
        try:
            while True:
                with self._lock:
                    if not self._running:
                        return False
                try:
                    import cv2
                    cap = self._open_capture(cv2)
                except Exception as e:
                    log.debug("camera reconnect probe failed: %s", e)
                    cap = None
                if cap is not None:
                    if announced:
                        self._reconnects += 1
                        log.info("camera reconnected")
                    self._cap = cap
                    with self._lock:
                        self._status = "READY"
                        self._frame = None
                        self._jpeg = None
                        self._frame_ts = 0.0
                    return True
                if not announced:
                    announced = True
                    log.warning(
                        "no camera available; will keep probing every %.0fs "
                        "until one is connected", self._RECONNECT_MAX_S,
                    )
                deadline = time.time() + delay
                while time.time() < deadline:
                    with self._lock:
                        if not self._running:
                            return False
                    time.sleep(0.2)
                delay = min(delay * 1.6, self._RECONNECT_MAX_S)
        finally:
            with self._lock:
                self._retrying = False

    def _run(self) -> None:
        try:
            import cv2
        except Exception as e:
            log.warning("opencv unavailable: %s", e)
            with self._lock:
                self._status = "CAMERA_UNAVAILABLE"
                self._running = False
            return

        cap = None
        try:
            try:
                cap = self._open_capture(cv2)
            except Exception as e:
                log.debug("initial camera open failed: %s", e)
            if cap is None:
                # No camera yet: stay alive and retry rather than exiting, so a
                # module connected later is picked up without a reboot.
                if not self._wait_for_camera():
                    return
                cap = self._cap
            else:
                self._cap = cap
                with self._lock:
                    self._status = "READY"
                log.info("camera stream started at %sx%s", *self._size)

            interval = 1.0 / self._fps
            read_fails = 0
            while True:
                with self._lock:
                    if not self._running:
                        break
                t0 = time.time()
                ok, frame = cap.read()
                if not ok:
                    read_fails += 1
                    # One dropped frame is common (auto-exposure, USB hiccup).
                    # Only report the camera as unavailable once reads keep
                    # failing, so the dashboard does not flicker.
                    if read_fails == 1:
                        log.warning("camera read failed; retrying")
                    if read_fails >= self._READ_FAIL_LIMIT:
                        with self._lock:
                            self._status = "CAMERA_UNAVAILABLE"
                        # Unplugged mid-run (or the node went away): drop the
                        # handle and re-probe so a reconnected camera recovers.
                        log.warning("camera lost; attempting to reopen")
                        try:
                            cap.release()
                        except Exception:
                            pass
                        self._cap = None
                        if not self._wait_for_camera():
                            return
                        cap = self._cap
                        read_fails = 0
                        continue
                    time.sleep(0.5)
                    continue
                read_fails = 0
                okk, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                if not okk:
                    continue
                jpeg = bytes(buf)
                with self._lock:
                    self._frame = frame
                    self._jpeg = jpeg
                    self._frame_ts = time.time()
                    self._status = "READY"
                    if self._recording and self._writer is not None:
                        try:
                            self._writer.write(frame)
                            self._frames_written += 1
                        except Exception as e:
                            log.error("record write failed: %s", e)
                            self._recording = False
                dt = time.time() - t0
                if dt < interval:
                    time.sleep(max(0.0, interval - dt))
                # Belt and braces: a sensor that keeps returning the same
                # buffer would never trip the read-failure path, so the age of
                # the last frame is checked as well.
                if time.time() - self._frame_ts > self._STALE_FRAME_S:
                    log.warning("camera frame is stale; reopening the device")
                    try:
                        cap.release()
                    except Exception:
                        pass
                    self._cap = None
                    if not self._wait_for_camera():
                        return
                    cap = self._cap
                    read_fails = 0
        except Exception as e:
            log.error("camera capture loop crashed: %s", e)
            with self._lock:
                self._status = "CAMERA_UNAVAILABLE"
                self._running = False
        finally:
            try:
                if self._cap is not None:
                    self._cap.release()
            except Exception:
                pass

    # ----------------------------------------------------------------- status
    def status(self) -> dict:
        with self._lock:
            age = time.time() - self._frame_ts if self._frame_ts else None
            return {
                "status": self._status,
                "available": self._status == "READY",
                "retrying": self._retrying,
                "reconnects": self._reconnects,
                "width": self._size[0],
                "height": self._size[1],
                "fps": self._fps,
                "frame_age_s": round(age, 2) if age is not None else None,
                "recording": self._recording,
                "recording_path": self._recording_path,
                "recording_s": round(time.time() - self._recording_started, 1)
                if self._recording and self._recording_started
                else 0.0,
                "frames_written": self._frames_written,
            }

    # ---------------------------------------------------------------- streams
    def _await_first_frame(self, timeout_s: float) -> bool:
        """Block until the capture thread produces a frame or the wait expires.

        Probing several geometries can take longer than one HTTP request, so
        callers get a bounded wait instead of an immediate miss.
        """
        deadline = time.time() + max(0.1, timeout_s)
        while time.time() < deadline:
            with self._lock:
                if self._jpeg is not None and self._status == "READY":
                    return True
                if self._status in ("CAMERA_UNAVAILABLE", "UNAVAILABLE") and not self._running:
                    return False
            time.sleep(0.1)
        with self._lock:
            return self._jpeg is not None and self._status == "READY"

    def snapshot(self, wait_s: float = 12.0) -> bytes | None:
        if self.status()["status"] == "NOT_STARTED":
            self.start()
        self._await_first_frame(wait_s)
        with self._lock:
            return self._jpeg if self._status == "READY" else None

    def frame(self):
        if self.status()["status"] == "NOT_STARTED":
            self.start()
        with self._lock:
            return self._frame

    def mjpeg(self):
        """Yield multipart JPEG frames. Shows a real NO SIGNAL slate when unavailable."""
        if self.status()["status"] == "NOT_STARTED":
            self.start()
        try:
            import cv2
        except Exception:
            while True:
                time.sleep(1.0)
                return

        last_sent = 0.0
        while True:
            with self._lock:
                jpeg = self._jpeg
                st = self._status
                ts = self._frame_ts
            age = (time.time() - ts) if ts else None
            if jpeg and st == "READY" and ts != last_sent and \
                    (age is None or age <= self._STALE_FRAME_S):
                last_sent = ts
                yield jpeg
            else:
                if st != "READY" or (age is not None and age > self._STALE_FRAME_S):
                    last_sent = 0.0
                    import numpy as np
                    img = np.zeros((720, 1280, 3), dtype="uint8")
                    title = "NO CAMERA SIGNAL" if st != "READY" else "CAMERA STALLED"
                    cv2.putText(img, title, (300, 340), cv2.FONT_HERSHEY_SIMPLEX,
                                1.2, (60, 70, 90), 2, cv2.LINE_AA)
                    detail = st if st != "READY" else f"no frame for {age:.0f}s"
                    cv2.putText(img, detail, (390, 400), cv2.FONT_HERSHEY_SIMPLEX,
                                0.8, (45, 55, 70), 2, cv2.LINE_AA)
                    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
                    if ok:
                        yield bytes(buf)
                        time.sleep(1.0)
                        continue
                time.sleep(0.05)

    # --------------------------------------------------------------- recording
    # ------------------------------------------------------------------ stop
    def stop(self, timeout_s: float = 5.0) -> None:
        """Stop the capture thread, including a thread parked in reconnect.

        The reconnect loop polls until a camera appears, so shutdown has to be
        able to interrupt that wait - otherwise the thread would keep probing
        the bus after the service is asked to shut down.
        """
        with self._lock:
            self._running = False
            self._status = "NOT_STARTED" if self._status != "UNAVAILABLE" else self._status
            self._retrying = False
        th, self._thread = self._thread, None
        if th is not None and th.is_alive():
            th.join(timeout=max(0.1, timeout_s))
        try:
            if self._cap is not None:
                self._cap.release()
        except Exception:
            pass
        with self._lock:
            self._cap = None

    def start_recording(self) -> dict:
        if self.status()["status"] == "NOT_STARTED":
            self.start()
        with self._lock:
            if self._recording:
                return {"recording": True, "path": self._recording_path}
            if self._status != "READY" or self._frame is None:
                return {"recording": False, "error": "CAMERA_UNAVAILABLE"}
            try:
                import cv2
                self.record_dir.mkdir(parents=True, exist_ok=True)
                path = self.record_dir / f"flight_{datetime.now():%Y%m%d_%H%M%S}.mp4"
                h, w = self._frame.shape[:2]
                writer = cv2.VideoWriter(
                    str(path), cv2.VideoWriter_fourcc(*"mp4v"), float(self._fps), (w, h)
                )
                if not writer.isOpened():
                    return {"recording": False, "error": "RECORDER_UNAVAILABLE"}
                self._writer = writer
                self._recording_path = str(path)
                self._recording_started = time.time()
                self._frames_written = 0
                self._recording = True
                return {"recording": True, "path": self._recording_path}
            except Exception as e:
                log.error("recorder start failed: %s", e)
                return {"recording": False, "error": f"RECORDER_ERROR:{e}"}

    def stop_recording(self) -> dict:
        with self._lock:
            if not self._recording:
                return {"recording": False}
            self._recording = False
            writer, self._writer = self._writer, None
            path = self._recording_path
            frames = self._frames_written
            dur = time.time() - self._recording_started
        try:
            if writer is not None:
                writer.release()
        except Exception as e:
            log.error("recorder stop failed: %s", e)
        log.info("recording stopped: %s (%s frames, %.1fs)", path, frames, dur)
        return {"recording": False, "path": path, "frames": frames, "duration_s": round(dur, 1)}
