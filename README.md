# LG ThinQ app VLAN proxy

Lightweight Linux SSDP and Wake-on-LAN proxy for controlling an LG webOS television from a trusted network while keeping the TV on an isolated VLAN.

![CI](https://github.com/roelsroels/lg-thinq-proxy/actions/workflows/ci.yml/badge.svg)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Linux](https://img.shields.io/badge/Platform-Linux-FCC624?logo=linux&logoColor=black)

![systemd](https://img.shields.io/badge/Service-systemd-555555)
[![Version](https://img.shields.io/badge/Version-0.2.0-blue)](CHANGELOG.md)
![Dependencies](https://img.shields.io/badge/Dependencies-standard%20library-brightgreen)
[![Security policy](https://img.shields.io/badge/Security-policy-blue)](SECURITY.md)

![UniFi](https://img.shields.io/badge/Network-UniFi-0559C9?logo=ubiquiti&logoColor=white)
![LG webOS](https://img.shields.io/badge/TV-LG%20webOS-A50034?logo=lg&logoColor=white)
![SSDP](https://img.shields.io/badge/Discovery-SSDP-2563EB)
![Wake-on-LAN](https://img.shields.io/badge/Wake--on--LAN-UDP%209-7C3AED)
![VLAN](https://img.shields.io/badge/Network-VLAN%20isolation-047857)

## Features

- Discover an LG webOS television from the ThinQ iOS app across VLANs.
- Route remote control and status traffic directly through the gateway.
- Forward validated Wake-on-LAN packets as unicast UDP.
- Preserve guest-to-trusted isolation with narrowly scoped firewall rules.
- Run as a hardened systemd service with no third-party Python dependencies.

## How it works

The proxy answers two LG/UPnP SSDP searches with the television's real description URLs. The app connects directly to the television through narrowly scoped firewall rules. ThinQ broadcast wake packets are validated against configured MAC addresses and forwarded as unicast UDP. No general multicast relay, HTTP proxy or external Python dependencies are required.

## Network topology

![Network topology showing trusted VLAN, Linux proxy, UniFi gateway and isolated LG television](docs/images/network-topology.svg)

All addresses are illustrative. The proxy handles discovery and wake only; television control traffic is routed directly through the gateway. No general cross-VLAN multicast forwarding is required.

## Prerequisites

- Linux host on the trusted VLAN with Python 3.10+ and systemd.
- Stable IPv4 addresses for the proxy and television.
- LG webOS TV with mobile power-on enabled.
- Inter-VLAN routing and the [required firewall rules](docs/unifi-firewall.md).
- Television discovery UUIDs, description ports and wake MAC addresses (see [troubleshooting](docs/troubleshooting.md)).

## Installation

Clone the repository and configure the service:

```sh
git clone https://github.com/roelsroels/lg-thinq-proxy.git
cd lg-thinq-proxy
sudo sh install.sh
sudo vim /etc/lg-thinq-proxy.conf
sudo systemctl enable --now lg-thinq-proxy
```

Replace all example addresses, UUIDs, description ports and MAC addresses with values observed on your own network. See [firewall setup](docs/unifi-firewall.md) and [troubleshooting](docs/troubleshooting.md).

Optional additional systemd restrictions are in systemd/hardening.conf.example. Adapt the addresses and interface before installing as a drop-in.

## Extended standby wake

If the gateway loses its ARP entry while the TV sleeps, unicast wake can fail even when the proxy logs successful forwarding. A permanent neighbour entry resolved this on the tested UXG-Lite. See [extended standby and optional ARP monitor](docs/extended-standby.md) for diagnosis, automatic restoration and independent Home Assistant wake instructions.

## Logging

The service logs to the systemd journal by default using the identifier `lg-thinq-proxy`. Startup, shutdown and validated Wake-on-LAN forwarding are logged at INFO level; routine SSDP responses are logged at DEBUG level and are not shown at the default INFO threshold.

View recent messages or follow the service live:

```sh
sudo journalctl -u lg-thinq-proxy.service -n 50 --no-pager
sudo journalctl -u lg-thinq-proxy.service -f
```

On systems with traditional syslog, the same messages can also appear in `/var/log/syslog` when journal-to-syslog integration is configured:

```sh
sudo grep 'lg-thinq-proxy' /var/log/syslog
```

If messages appear in the journal but not in syslog, check whether rsyslog is active and receiving local journal messages. For installations using the system syslog socket, verify that journald has `ForwardToSyslog=yes` and that rsyslog's existing `imuxsock` module does not disable the system socket with `SysSock.Use="off"`. Installations using `imjournal` instead do not require socket forwarding. Do not enable both ingestion paths indiscriminately, as this can duplicate messages.

Test local syslog delivery independently of the proxy:

```sh
logger -t lg-thinq-proxy-test "Syslog integration test"
sudo journalctl -t lg-thinq-proxy-test -n 5 --no-pager
sudo grep 'lg-thinq-proxy-test' /var/log/syslog
```

Syslog configuration and log retention are managed by the host operating system; no separate Python syslog handler or application log file is required. Review existing rsyslog routing rules before changing host-wide settings. Logs may contain private IP and MAC addresses; anonymize them before sharing.

## Tested compatibility

| Component | Tested configuration |
| --- | --- |
| Television | LG G6 webOS |
| Mobile app | LG ThinQ for iOS |
| Gateway | UniFi UXG-Lite |
| Network | Trusted and isolated TV VLANs |
| Validation | Discovery, online status, remote control, short and extended standby wake, service restart and automatic ARP restoration (deployed prototype) |

## Limitations

- The original deployed proxy and ARP monitor prototype were tested; other models and app versions may use different discovery or wake formats.
- Extended standby wake was verified with permanent ARP. Actual host/gateway reboot and firmware upgrade recovery remain untested.
- IPv4 only; this is not a general-purpose multicast relay or HTTP proxy.
- The television must remain reachable through the configured firewall rules.


## Security

Run only on a trusted LAN. SSDP and wake packets are not authenticated; subnet filtering is not authentication. Keep guest-to-trusted initiation blocked. See SECURITY.md.

## Contributing

Compatibility reports, bug reports and pull requests are welcome. Include the television model, app platform, gateway and relevant anonymized logs. Never publish private network identifiers, credentials or unredacted packet captures. Report security issues according to [SECURITY.md](SECURITY.md).

Run the tests before submitting changes:

```sh
python3 -m unittest discover -s tests
```

## Support this project

If this project helped you, consider starring the repository or [buying me a coffee](https://buymeacoffee.com/roels).

## License

MIT.
