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

### 8. Verify the boot behaviour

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
