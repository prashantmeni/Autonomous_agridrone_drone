#!/usr/bin/env bash
set -e
echo "== AgriDrone Pi install =="
python3 --version
pip install -e ".[dev]" || pip install -e .
cp -n .env.example .env || true

# The Raspberry Pi runs the 4-bit `MatMulNBits` kernel of the India model,
# which onnxruntime does not accelerate on ARM64. Rebuild the model with the
# slow nodes rewritten as plain fp32 MatMul over the same dequantised weights:
# identical predictions, roughly twice the speed, 153 MB of weights.
#
# Best effort: the app still works with the original model if this fails.
FAST_MODEL="ai_disease_detection/models/india_v1_fast.onnx"
if [ -f ai_disease_detection/models/india_v1.onnx ] && [ ! -f "$FAST_MODEL" ]; then
  echo "-- building the ARM64-friendly model --"
  pip install --quiet onnx onnxruntime >/dev/null 2>&1 || true
  python3 ai_disease_detection/scripts/build_fast_model.py \
    --src ai_disease_detection/models/india_v1.onnx \
    --dst "$FAST_MODEL" --convert fc2 \
    || echo "!! fast-model build failed; falling back to the original model"
fi

# Free the Pi's 40-pin GPIO UART (GPIO14/15) for a Pixhawk TELEM wire. On a
# Pi 4 the PL011 UART on the header is handed to Bluetooth and the mini-UART
# takes the serial console, so /dev/ttyAMA0 never appears and a telemetry
# link cannot work.
#
# Needs a reboot to take effect, so it is opt-in via ENABLE_PI_UART=1.
if [ "${ENABLE_PI_UART:-0}" = "1" ]; then
  echo "-- enabling the GPIO UART for the FC telemetry link --"
  if [ "$(id -u)" = "0" ]; then
    bash scripts/enable_pi_uart.sh || echo "!! UART setup failed; reboot and run it by hand"
  else
    sudo bash scripts/enable_pi_uart.sh || echo "!! UART setup failed; reboot and run it by hand"
  fi
  echo "   reboot for this to take effect: sudo reboot"
fi

python3 scripts/check_mavlink.py || true

# Publish the stack on port 80 and make every part of it start at boot:
# the backend (systemd), the port-80 proxy (nginx) and the mDNS name that
# gives the dashboard its default URL (avahi).
#
# Best effort: the app still serves on :8000 if this fails.
echo "-- installing the port-80 proxy and the boot units --"
if [ "$(id -u)" = "0" ]; then
  bash scripts/install_pi_nginx.sh || echo "!! proxy setup failed; :8000 still works"
else
  sudo bash scripts/install_pi_nginx.sh || echo "!! proxy setup failed; :8000 still works"
fi

echo "Install done. Dashboard: http://agridrone.local/  (also http://agridrone/)"
