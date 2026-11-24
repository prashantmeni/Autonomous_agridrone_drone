# Raspberry Pi Setup

This page covers the Raspberry Pi companion-computer setup for the project.

## Purpose

The Pi is responsible for running the Python application, exposing the API, recording telemetry, and coordinating mission logic. The project expects it to be connected to a Pixhawk 2.4.8 flight controller running ArduPilot over MAVLink.

## Prerequisites

- Raspberry Pi OS (64-bit recommended)
- Network access for package installation
- Python 3.11+
- Git
- Access to the repo

## Step-by-step

### 1. Update the Pi

```bash
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3-pip git
```

### 2. Clone and install the project

```bash
git clone https://github.com/prashantmeni/Autonomous_agridrone_drone.git
cd Autonomous_agridrone_drone
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e ".[dev]"
```

### 3. Prepare environment variables

```bash
cp .env.example .env
nano .env
```

Recommended settings for a physical Pi:

```dotenv
MAVLINK_CONNECTION=/dev/ttyACM0
MAVLINK_BAUD=115200
DRONE_CONFIG=config/production.yaml
API_HOST=0.0.0.0
API_PORT=8000
```

### 4. Verify MAVLink path

```bash
python3 scripts/check_mavlink.py
```

This script checks whether the configured local device or UDP/TCP target exists and whether a MAVLink heartbeat is seen.

### 5. Run the app

```bash
python -m drone.main --config config/production.yaml
```

### 6. Start via systemd

The repo includes service files in `systemd/`. For a checkout with its own
virtualenv use `systemd/agridrone.service` (edit the paths and the
`User=`/`Group=` lines to match the account):

```bash
sudo cp systemd/agridrone.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now agridrone.service
```

The account must own the data and log trees:

```bash
sudo chown -R agridrone123:agridrone123 ~/agridrone/data ~/agridrone/logs
```

### 7. Publish the dashboard on port 80

This is what gives the dashboard its **default URL**, and what makes every
part of the stack start at boot:

```bash
sudo ./scripts/install_pi_nginx.sh
```

It installs nginx, puts `deploy/nginx/agridrone.conf` in place, removes
Debian's default site (which also claims port 80), and enables three units:

| Unit | Role |
| --- | --- |
| `agridrone.service` | backend, API, WebSocket, camera, crop monitor |
| `nginx.service` | port-80 proxy in front of the backend |
| `avahi-daemon.service` | publishes the `agridrone.local` mDNS name |

After that the dashboard has a fixed address:

| URL | Notes |
| --- | --- |
| **`http://agridrone.local/`** | the default; survives an IP change |
| `http://agridrone/` | same, without the `.local` suffix |
| `http://<pi-ip>/` | by IP |
| `http://<pi-ip>:8000/` | backend directly, no proxy |

### 8. Fit and verify the camera

**Fit the hardware first, with the Pi powered off.** A CSI camera module goes
into the connector labelled **CAMERA**, not the one labelled **DISPLAY**; the
two are physically identical and the wrong one leaves the sensor completely
invisible to the Pi. Lift the plastic clip, slide the ribbon in until it is
square and fully seated, then press the clip back down. A USB webcam needs no
special handling — plug it into any USB port.

Then install the software:

```bash
sudo ./scripts/install_pi_camera.sh
```

The script installs `python3-picamera2` and the libcamera tools, makes the
distro package importable from the project virtualenv (it lands in
`/usr/lib/python3/dist-packages`, which a venv without system site-packages
does not see), and then proves that a real frame arrives by capturing one.

Enable the camera in `config/production.yaml`:

```yaml
camera:
  enabled: true
  type: picamera2   # libcamera first; falls back to a USB webcam automatically
  width: 640
  height: 480
  fps: 15
```

Confirm the sensor is visible **before** blaming the application:

```bash
rpicam-vid --list-cameras     # authoritative: must print at least one camera
vcgencmd get_camera           # legacy stack only; not conclusive on its own
curl -s http://agridrone.local/api/camera/status
```

`/api/camera/status` must report `"status":"READY"` with `frame_age_s` under a
second. While the camera is missing the service reports
`CAMERA_UNAVAILABLE`, retries in the background, and preflight raises a WARN —
it never invents frames.

`type: picamera2` does not exclude a USB webcam: libcamera is tried first and,
when it reports no CSI sensor, the service sweeps the V4L2 capture nodes and
uses the webcam it finds. The Pi's `bcm2835` ISP/codec/hevc nodes are skipped
by name because opening them stalls.

If `rpicam-vid --list-cameras` prints `No cameras available!` the problem is
hardware, not software — see
[troubleshooting.md](troubleshooting.md#camera-not-detected).

Two things the firmware does that are worth knowing:

- The connectors are probed **during boot**, so a camera that has just been
  re-seated stays invisible until the Pi restarts (`sudo reboot`).
- `camera_auto_detect` must stay `1` in `/boot/firmware/config.txt`. With it
  set to `0` this firmware never instantiates the CSI receiver, so a working
  camera is still reported as absent.

The OV5647 module (Camera Module v1) is supported and streams at 640x480
through picamera2.

### 9. Verify the boot behaviour

```bash
sudo reboot
# once it is back:
systemctl is-active agridrone.service nginx avahi-daemon
curl -s http://agridrone.local/api/health
```

Expected: all three units report `active`, and the API answers with the
hardware checks. `status: FAULT` while no flight controller is attached is
normal on a bench Pi.

## Safety note

The Pi should not be treated as a substitute for ArduPilot flight safety. It is a monitoring and orchestration layer.

## Related docs

- [installation.md](installation.md)
- [pixhawk-setup.md](pixhawk-setup.md)
- [mavlink.md](mavlink.md)
