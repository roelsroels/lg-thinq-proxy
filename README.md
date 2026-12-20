# LG ThinQ app VLAN proxy

Lightweight Linux SSDP and Wake-on-LAN proxy for controlling an LG webOS television from a trusted network while keeping the TV on an isolated VLAN.

![CI](https://github.com/roelsroels/lg-thinq-proxy/actions/workflows/ci.yml/badge.svg)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Linux](https://img.shields.io/badge/Platform-Linux-FCC624?logo=linux&logoColor=black)
![systemd](https://img.shields.io/badge/Service-systemd-555555)
[![Version](https://img.shields.io/badge/Version-0.1.0-blue)](CHANGELOG.md)
![Dependencies](https://img.shields.io/badge/Dependencies-standard%20library-brightgreen)
[![Security policy](https://img.shields.io/badge/Security-policy-blue)](SECURITY.md)

![UniFi](https://img.shields.io/badge/Network-UniFi-0559C9?logo=ubiquiti&logoColor=white)
![LG webOS](https://img.shields.io/badge/TV-LG%20webOS-A50034?logo=lg&logoColor=white)
![SSDP](https://img.shields.io/badge/Discovery-SSDP-2563EB)
![Wake-on-LAN](https://img.shields.io/badge/Wake--on--LAN-UDP%209-7C3AED)
![VLAN](https://img.shields.io/badge/Network-VLAN%20isolation-047857)

## How it works

The proxy answers two LG/UPnP SSDP searches with the television's real description URLs. The app connects directly to the television through narrowly scoped firewall rules. ThinQ broadcast wake packets are validated against configured MAC addresses and forwarded as unicast UDP. No general multicast relay, HTTP proxy or external Python dependencies are required.

## Network topology

![Network topology showing trusted VLAN, Linux proxy, UniFi gateway and isolated LG television](docs/images/network-topology.svg)

All addresses are illustrative. The proxy handles discovery and wake only; television control traffic is routed directly through the gateway. No general cross-VLAN multicast forwarding is required.

## Installation

Requires Linux, Python 3.10+ and systemd. Clone this repository, then:

```sh
sudo sh install.sh
sudo vim /etc/lg-thinq-proxy.conf
sudo systemctl enable --now lg-thinq-proxy
```

Replace all example addresses, UUIDs, description ports and MAC addresses with values observed on your own network. See [firewall setup](docs/unifi-firewall.md) and [troubleshooting](docs/troubleshooting.md).

Optional additional systemd restrictions are in systemd/hardening.conf.example. Adapt the addresses and interface before installing as a drop-in.

## Status

Initial development version 0.1.0. The original implementation was tested with an LG G6 and iOS ThinQ across UniFi VLANs, including short standby wake and service restart. Extended standby and actual host reboot remain unverified. Other models may use different discovery or wake formats.

## Security

Run only on a trusted LAN. SSDP and wake packets are not authenticated; subnet filtering is not authentication. Keep guest-to-trusted initiation blocked. See SECURITY.md.

## License

MIT.
