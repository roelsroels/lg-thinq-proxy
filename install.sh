#!/bin/sh
set -eu
cd "$(dirname "$0")"
[ "$(id -u)" -eq 0 ] || { echo "Run as root" >&2; exit 1; }
if ! id lg-thinq-proxy >/dev/null 2>&1; then
    useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin lg-thinq-proxy
fi
install -o root -g root -m 0755 lg-thinq-proxy.py /usr/local/sbin/lg-thinq-proxy.py
if [ ! -e /etc/lg-thinq-proxy.conf ]; then
    install -o root -g lg-thinq-proxy -m 0640 lg-thinq-proxy.conf.example /etc/lg-thinq-proxy.conf
fi
install -o root -g root -m 0644 systemd/lg-thinq-proxy.service /etc/systemd/system/lg-thinq-proxy.service
systemctl daemon-reload
echo "Review /etc/lg-thinq-proxy.conf before enabling or restarting the service."
