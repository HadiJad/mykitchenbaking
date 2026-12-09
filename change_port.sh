#!/usr/bin/env bash
# =====================================================================
# My Kitchen Baking - change the PUBLIC port of a running installation
# ---------------------------------------------------------------------
# Usage:
#   sudo ./change_port.sh <new-port>
#   e.g.  sudo ./change_port.sh 9000
#
# What it does:
#   1. Reads the current public port from the Nginx config
#   2. Rewrites  /etc/nginx/sites-available/mykitchen  (listen <port>)
#   3. Opens the new port / closes the old port in UFW (if active)
#   4. Updates the PUBLIC_PORT variable inside install.sh so that any
#      future re-run of install.sh keeps the new port
#   5. Reloads Nginx
#
# The internal Gunicorn port (127.0.0.1:8005) does NOT change - visitors
# only use the public port. After the script finishes the site is
# available at  http://SERVER_IP:<new-port>/
#
# If you run the site BEHIND a cloud provider (AWS / Azure / Hetzner ...),
# also open the new port in the provider's firewall / security group.
# =====================================================================
set -euo pipefail

PROJECT_NAME="mykitchen"
NGINX_FILE="/etc/nginx/sites-available/${PROJECT_NAME}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ---------------------------------------------------------------------
# 0) Arguments & root check
# ---------------------------------------------------------------------
if [[ $# -ne 1 ]]; then
    echo "Usage: sudo ./change_port.sh <new-port>"
    echo "Example: sudo ./change_port.sh 9000"
    exit 1
fi

NEW_PORT="$1"
if ! [[ "$NEW_PORT" =~ ^[0-9]+$ ]] || [[ "$NEW_PORT" -lt 1 ]] || [[ "$NEW_PORT" -gt 65535 ]]; then
    echo "ERROR: '$NEW_PORT' is not a valid TCP port (1-65535)."
    exit 1
fi
if [[ "$NEW_PORT" -lt 1024 ]]; then
    echo "NOTE: Ports below 1024 are privileged - running as root is required."
fi

if [[ $EUID -ne 0 ]]; then
    echo "==> This script needs root privileges. Re-running with sudo..."
    exec sudo bash "$0" "$@"
fi

if [[ ! -f "$NGINX_FILE" ]]; then
    echo "ERROR: Nginx config not found at $NGINX_FILE"
    echo "       Run ./install.sh first - change_port.sh only works on an installed site."
    exit 1
fi

# ---------------------------------------------------------------------
# 1) Detect the current public port
# ---------------------------------------------------------------------
OLD_PORT=$(grep -oP '^\s*listen\s+\K[0-9]+' "$NGINX_FILE" | head -1 || true)
if [[ -z "$OLD_PORT" ]]; then
    echo "ERROR: Could not detect the current 'listen' port in $NGINX_FILE"
    exit 1
fi

if [[ "$OLD_PORT" == "$NEW_PORT" ]]; then
    echo "The public port is already ${NEW_PORT} - nothing to do."
    exit 0
fi

echo "=============================================="
echo " Changing public port: ${OLD_PORT}  ->  ${NEW_PORT}"
echo "=============================================="

# ---------------------------------------------------------------------
# 2) Rewrite the Nginx config
# ---------------------------------------------------------------------
echo "==> Updating $NGINX_FILE ..."
sed -i "s/^\(\s*listen\s\+\)${OLD_PORT}\s*;/\1${NEW_PORT};/" "$NGINX_FILE"

if ! grep -qP "^\s*listen\s+${NEW_PORT}\s*;" "$NGINX_FILE"; then
    echo "ERROR: Nginx config update failed - file left unchanged?"
    exit 1
fi

# ---------------------------------------------------------------------
# 3) Firewall (UFW) - open the new port, close the old one
# ---------------------------------------------------------------------
if command -v ufw >/dev/null 2>&1 && ufw status 2>/dev/null | grep -q "Status: active"; then
    echo "==> Updating UFW rules (open ${NEW_PORT}, close ${OLD_PORT}) ..."
    ufw allow "${NEW_PORT}/tcp" >/dev/null || true
    ufw delete allow "${OLD_PORT}/tcp" >/dev/null || true
else
    echo "==> UFW not active - skipping firewall rules."
fi

# ---------------------------------------------------------------------
# 4) Persist the new port inside install.sh (for future re-runs)
# ---------------------------------------------------------------------
if [[ -f "$SCRIPT_DIR/install.sh" ]]; then
    echo "==> Updating PUBLIC_PORT in $SCRIPT_DIR/install.sh ..."
    sed -i "s/^PUBLIC_PORT=\"[0-9]*\"/PUBLIC_PORT=\"${NEW_PORT}\"/" "$SCRIPT_DIR/install.sh"
fi

# ---------------------------------------------------------------------
# 5) Test & reload Nginx
# ---------------------------------------------------------------------
nginx -t
systemctl reload nginx

echo ""
echo "=============================================="
echo "  DONE"
echo "=============================================="
SERVER_IP=$(hostname -I 2>/dev/null | awk '{print $1}')
[[ -z "${SERVER_IP:-}" ]] && SERVER_IP="127.0.0.1"
echo ""
echo "  Website         : http://${SERVER_IP}:${NEW_PORT}/"
echo "  Panel (login)   : http://${SERVER_IP}:${NEW_PORT}/panel/login/"
echo "  Django admin    : http://${SERVER_IP}:${NEW_PORT}/django-admin/"
echo ""
echo "  If the site is not reachable:"
echo "    - check the cloud provider firewall / security group for port ${NEW_PORT}"
echo "    - sudo systemctl status nginx"
echo "    - sudo nginx -t"
echo "=============================================="
