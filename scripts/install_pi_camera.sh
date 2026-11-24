#!/usr/bin/env bash
# Install and verify the Raspberry Pi CSI camera stack.
#
# A camera module on the CSI connector shows up as /dev/video0 (unicam), but
# that node is a raw Bayer/ISP source: OpenCV's V4L2 reads on it stall, so the
# project uses libcamera through picamera2 instead. This script installs the
# libcamera stack, makes it importable from the project's virtualenv and
# proves that real frames arrive.
#
# Usage:  sudo ./scripts/install_pi_camera.sh
set -uo pipefail

APP="${APP:-/home/agridrone123/agridrone}"
VENV="${VENV:-$APP/.venv}"
PY="$VENV/bin/python"

echo "== 1/4 package availability =="
have_apt_pkg=0
if apt-cache policy python3-picamera2 2>/dev/null | grep -q 'Candidate: [0-9]'; then
    have_apt_pkg=1
    echo "   python3-picamera2 is available in apt"
else
    echo "   python3-picamera2 is NOT in apt"
fi

echo
echo "== 2/4 installing libcamera + picamera2 =="
export DEBIAN_FRONTEND=noninteractive
if [ "$have_apt_pkg" = "1" ]; then
    apt-get update -qq || true
    apt-get install -y --no-install-recommends \
        python3-picamera2 libcamera-apps libcamera-dev || true
else
    # libcamera provides the shared libraries; picamera2 itself comes from
    # PyPI when the distro does not package it.
    apt-get update -qq || true
    apt-get install -y --no-install-recommends \
        libcamera-dev libcamera-apps || true
    "$PY" -m pip install --no-cache-dir picamera2 || true
fi

echo
echo "== 3/4 making picamera2 importable from the venv =="
if ! "$PY" -c "import picamera2" >/dev/null 2>&1; then
    # The distro package lands in /usr/lib/python3/dist-packages, which a
    # venv without system-site-packages does not see. Link it in.
    for d in /usr/lib/python3/dist-packages/picamera2 \
             /usr/lib/python3*/dist-packages/picamera2; do
        [ -d "$d" ] || continue
        target="$VENV/lib/python$(ls "$VENV/lib" | grep -E '^python3\.' | head -1)/site-packages"
        [ -d "$target" ] || continue
        ln -sfn "$d" "$target/picamera2"
        echo "   linked $d -> $target/picamera2"
    done
fi
if ! "$PY" -c "import picamera2" >/dev/null 2>&1; then
    echo "   !! picamera2 is still not importable from $PY"
    echo "   !! the camera backend will keep reporting CAMERA_UNAVAILABLE"
else
    "$PY" -c "import picamera2, sys; print('   picamera2 OK ->', picamera2.__file__)"
fi

echo
echo "== 4/4 proving that frames arrive =="
"$PY" - <<'PY'
try:
    from picamera2 import Picamera2
except Exception as e:
    print("   picamera2 unavailable:", e)
    raise SystemExit(0)

try:
    cam = Picamera2()
except Exception as e:
    print("   no camera detected by libcamera:", e)
    raise SystemExit(0)

try:
    w, h = 640, 480
    cam.configure(cam.create_video_configuration(
        main={"size": (w, h), "format": "BGR888"},
        controls={"FrameRate": 15.0}))
    cam.start()
    frame = cam.capture_array()
    print(f"   CAPTURE OK: shape={getattr(frame, 'shape', None)} "
          f"mean={float(frame.mean()):.1f}")
except Exception as e:
    print("   capture failed:", type(e).__name__, e)
finally:
    try:
        cam.close()
    except Exception:
        pass
PY

echo
echo "== done =="
echo "   next: set 'camera.enabled: true' in config/production.yaml and"
echo "   make sure the service user is in the 'video' group:"
echo "     sudo usermod -aG video agridrone123"
