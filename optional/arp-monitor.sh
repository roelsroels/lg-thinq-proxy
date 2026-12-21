#!/bin/bash
set -euo pipefail

# Pass configuration as arguments; never store SSH credentials here.
if [[ $# != 5 ]]; then
    echo "Usage: $0 SSH_USER GATEWAY TV_IP TV_MAC INTERFACE" >&2
    exit 2
fi
SSH_USER=$1 GATEWAY=$2 TV_IP=$3 TV_MAC=${4,,} INTERFACE=$5
[[ $SSH_USER =~ ^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$ && $GATEWAY =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*$ && $TV_IP =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ && $TV_MAC =~ ^([0-9a-f]{2}:){5}[0-9a-f]{2}$ && $INTERFACE =~ ^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$ ]] || { echo "Invalid configuration" >&2; exit 2; }

if ! RESULT=$(ssh -o BatchMode=yes -o ConnectTimeout=5 \
    -o StrictHostKeyChecking=yes -o ServerAliveInterval=5 \
    -o ServerAliveCountMax=2 "${SSH_USER}@${GATEWAY}" "/bin/sh -s" 2>&1 <<EOF
set -eu
ENTRY=\$(/usr/sbin/ip -4 neigh show ${TV_IP} dev ${INTERFACE})
case "\$ENTRY" in
    "${TV_IP} lladdr ${TV_MAC} PERMANENT") exit 0 ;;
esac
/usr/sbin/ip neigh replace ${TV_IP} lladdr ${TV_MAC} nud permanent dev ${INTERFACE}
/usr/sbin/ip -4 neigh show ${TV_IP} dev ${INTERFACE}
EOF
); then
    echo "ERROR: Unable to verify or restore ARP entry: ${RESULT}" >&2
    exit 1
fi
if [[ -n "$RESULT" ]]; then
    echo "INFO: ARP monitor: $RESULT"
fi
