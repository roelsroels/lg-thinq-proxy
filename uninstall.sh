#!/bin/sh
set -eu
[ "$(id -u)" -eq 0 ] || { echo "Run as root" >&2; exit 1; }
systemctl disable --now lg-thinq-proxy.service
rm -f /etc/systemd/system/lg-thinq-proxy.service /usr/local/sbin/lg-thinq-proxy.py
systemctl daemon-reload
echo "Configuration, service drop-ins and service account retained for manual review."
