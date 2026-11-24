#!/usr/bin/env bash
# Enable the Raspberry Pi's 40-pin GPIO UART (GPIO14 TX / GPIO15 RX) for a
# flight-controller TELEMETRY link.
#
# On a Pi 4 the PL011 UART on the GPIO header is handed to Bluetooth and the
# mini-UART takes the serial console, so /dev/ttyAMA0 never appears and a
# Pixhawk wired to pins 8/10 cannot talk to the Pi.
#
# The fix is the standard one:
#   * dtoverlay=miniuart-bt  -> Bluetooth moves to the mini-UART, the PL011
#                               (GPIO14/15) is freed for general use
#   * enable_uart=1          -> switch the GPIO UART on
#   * drop console=serial0   -> the kernel console must not hold the UART
#
# After a reboot the port shows up as /dev/serial0 (-> /dev/ttyAMA0).
set -euo pipefail

BOOT="${BOOT:-/boot/firmware}"

echo "== backing up the boot config =="
for f in config.txt cmdline.txt; do
  if [ ! -f "$BOOT/$f.bak.agridrone" ]; then
    cp -a "$BOOT/$f" "$BOOT/$f.bak.agridrone"
    echo "   $BOOT/$f.bak.agridrone"
  else
    echo "   $BOOT/$f.bak.agridrone already exists, keeping it"
  fi
done

echo "== enabling the UART in config.txt =="
if ! grep -q '^dtoverlay=miniuart-bt' "$BOOT/config.txt"; then
    printf '\n# AgriDrone: free the GPIO UART (pins 8/10) for the FC telemetry link\ndtoverlay=miniuart-bt\nenable_uart=1\n' >> "$BOOT/config.txt"
    echo "   added dtoverlay=miniuart-bt + enable_uart=1"
else
    echo "   already present"
fi

echo "== removing the serial console from cmdline.txt =="
if grep -q 'console=serial0' "$BOOT/cmdline.txt"; then
    sed -i 's/console=serial0,[0-9]* *//g' "$BOOT/cmdline.txt"
    echo "   removed console=serial0 (console=tty1 is kept)"
else
    echo "   no serial console configured"
fi
echo "   cmdline is now: $(cat "$BOOT/cmdline.txt")"

echo
echo "== reboot required =="
echo "   sudo reboot   then:  ls -l /dev/serial0 /dev/ttyAMA0"
