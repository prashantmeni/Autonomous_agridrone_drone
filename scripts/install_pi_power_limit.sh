#!/usr/bin/env bash
# Cap the Raspberry Pi CPU frequency.
#
# A Pi whose 5 V rail sags reports "Undervoltage detected!" and then stalls:
# the camera freezes, the API stops answering and the board eventually resets.
# The usual cause is a supply that cannot deliver the Pi 4's peak current, and
# the peak is reached when the CPU runs flat out - which is exactly what the
# disease-detection inference does.
#
# Capping the clock lowers the peak without changing the model, the accuracy
# or the frame rate. It is a mitigation, not a cure: a 5.1 V / 3 A supply with
# a short, thick USB-C cable is the real fix.
#
# Usage:  sudo ./scripts/install_pi_power_limit.sh [max_mhz]
set -uo pipefail

MAX_MHZ="${1:-1500}"
TARGET="${TARGET_MAX_MHZ:-$((MAX_MHZ * 1000))}"
UNIT=/etc/systemd/system/pi-power-limit.service
SCRIPT=/usr/local/sbin/pi-power-limit

echo "== installing $SCRIPT (max ${MAX_MHZ} MHz) =="
cat > "$SCRIPT" <<EOF
#!/bin/sh
# Cap the CPU clock so a marginal 5 V supply is not pushed into brownout.
# Managed by scripts/install_pi_power_limit.sh.
MAX_KHZ="$TARGET"
for zone in /sys/devices/system/cpu/cpu[0-9]*/cpufreq; do
    [ -w "\$zone/scaling_max_freq" ] || continue
    echo "\$MAX_KHZ" > "\$zone/scaling_max_freq" 2>/dev/null || true
done
EOF
chmod 0755 "$SCRIPT"

echo
echo "== installing $UNIT =="
cat > "$UNIT" <<EOF
[Unit]
Description=Cap the Raspberry Pi CPU frequency (lower peak current)
After=multi-user.target

[Service]
Type=oneshot
ExecStart=$SCRIPT
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable pi-power-limit.service >/dev/null 2>&1
systemctl restart pi-power-limit.service

echo
echo "== result =="
for zone in /sys/devices/system/cpu/cpu0/cpufreq; do
    printf '  governor=%s max=%s kHz\n' \
        "$(cat "$zone/scaling_governor" 2>/dev/null)" \
        "$(cat "$zone/scaling_max_freq" 2>/dev/null)"
done
echo "  to undo: sudo systemctl disable --now pi-power-limit.service"
