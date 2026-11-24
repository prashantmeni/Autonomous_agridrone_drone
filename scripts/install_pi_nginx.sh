#!/usr/bin/env bash
# Publish the AgriDrone stack on port 80 on the Raspberry Pi, and make sure
# every part of it comes up automatically at boot.
#
#   sudo ./scripts/install_pi_nginx.sh
#
# Result: http://agridrone.local/  (also http://agridrone/ and http://<ip>/)
set -euo pipefail

APP="${APP:-/home/agridrone123/agridrone}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "==> installing nginx"
apt-get update -qq
apt-get install -y -qq nginx
systemctl enable nginx

echo "==> installing the AgriDrone proxy config"
install -m 644 "$REPO_ROOT/deploy/nginx/agridrone.conf" /etc/nginx/conf.d/agridrone.conf

# Debian's default site also claims port 80, which would make nginx refuse
# to start with "duplicate default server".
rm -f /etc/nginx/sites-enabled/default

echo "==> checking the config"
nginx -t

echo "==> (re)starting the stack"
systemctl enable agridrone.service
systemctl restart agridrone.service
systemctl restart nginx

echo "==> waiting for the API to answer"
for _ in $(seq 1 30); do
    if curl -fsS --max-time 5 http://127.0.0.1:8000/api/health >/dev/null 2>&1; then
        break
    fi
    sleep 2
done

echo
echo "==> status"
systemctl is-enabled agridrone.service
systemctl is-active  agridrone.service
systemctl is-enabled nginx
systemctl is-active  nginx

echo
echo "==> default URL checks"
curl -s -o /dev/null -w "  http://127.0.0.1/            -> HTTP %{http_code}\n" --max-time 20 http://127.0.0.1/
curl -s -o /dev/null -w "  http://127.0.0.1:8000/       -> HTTP %{http_code}\n" --max-time 20 http://127.0.0.1:8000/
curl -s -o /dev/null -w "  http://agridrone.local/      -> HTTP %{http_code}\n" --max-time 20 http://agridrone.local/

echo
echo "Done. Open http://agridrone.local/ in a browser."
