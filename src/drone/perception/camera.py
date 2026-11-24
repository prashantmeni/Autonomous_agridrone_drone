"""Camera abstraction. Returns CAMERA_UNAVAILABLE when no device. Never crashes app."""
from __future__ import annotations

import logging
import platform

log = logging.getLogger("drone.perception.camera")


def _is_blank(frame) -> bool:
    """All-black frame: an IR/Windows-Hello or privacy-shuttered device."""
    try:
        return float(frame.mean()) < 5.0 and float(frame.std()) < 1.0
    except Exception:
        return False


class CameraInterface:
    def open(self) -> bool: raise NotImplementedError
    def read(self): raise NotImplementedError
    def close(self): pass
    @property
    def status(self) -> str: return "UNAVAILABLE"


class OpenCVCamera(CameraInterface):
    def __init__(self, index=0, width=1280, height=720, fps=15):
        self.index, self.w, self.h, self.fps = index, width, height, fps
        self._cap = None
        self.used_index = index

    def open(self) -> bool:
        try:
            import cv2

            is_windows = platform.system() == "Windows"
            # On laptops index 0 is often an IR camera that opens but only
            # returns black frames; try the RGB webcam first.
            if is_windows and self.index == 0:
                candidates = [1, 0, 2, 3, 4]
            else:
                candidates = [self.index]

            backend = getattr(cv2, "CAP_DSHOW", None) if is_windows else None
            for idx in candidates:
                cap = (cv2.VideoCapture(idx, backend) if backend is not None
                       else cv2.VideoCapture(idx))
                if not cap.isOpened():
                    cap.release()
                    continue
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.w)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.h)
                ok, frame = cap.read()
                if ok and frame is not None and not _is_blank(frame):
                    self._cap = cap
                    self.used_index = idx
                    log.info("camera open: True (index %s, %sx%s)",
                             idx, frame.shape[1], frame.shape[0])
                    return True
                cap.release()
            log.warning("camera unavailable: no device produced frames")
            return False
        except Exception as e:
            log.warning(f"camera unavailable: {e}")
            return False

    def read(self):
        if self._cap is None: return None
        ok, f = self._cap.read()
        return f if ok else None

    @property
    def status(self): return "READY" if self._cap and self._cap.isOpened() else "UNAVAILABLE"


class CameraManager:
    def __init__(self, cfg):
        self.cfg = cfg
        self.backend: CameraInterface = OpenCVCamera(width=cfg.width, height=cfg.height, fps=cfg.fps)
        self.available = False

    def start(self) -> str:
        if not self.cfg.enabled: return "UNAVAILABLE"
        self.available = self.backend.open()
        return "READY" if self.available else "CAMERA_UNAVAILABLE"
