# LG ThinQ app VLAN proxy

Lightweight Linux SSDP and Wake-on-LAN proxy for controlling an LG webOS television from a trusted network while keeping the TV on an isolated VLAN.

![CI](https://github.com/roelsroels/lg-thinq-proxy/actions/workflows/ci.yml/badge.svg)

## How it works

The proxy answers two LG/UPnP SSDP searches with the television's real description URLs. The app connects directly to the television through narrowly scoped firewall rules. ThinQ broadcast wake packets are validated against configured MAC addresses and forwarded as unicast UDP. No general multicast relay, HTTP proxy or external Python dependencies are required.

## Network topology

```mermaid
flowchart LR
    subgraph TRUST["Trusted VLAN · 192.168.10.0/24"]
        APP["iPhone / LG ThinQ"]
        PROXY["Linux proxy<br/>192.168.10.2<br/>Python + systemd"]
        APP -->|"SSDP multicast · UDP 1900"| PROXY
        PROXY -->|"Unicast SSDP response<br/>TV description URL"| APP
        APP -->|"ThinQ broadcast · UDP 9"| PROXY
    end
    FW["UniFi gateway / firewall<br/>Inter-VLAN routing"]
    subgraph GUEST["Isolated TV VLAN · 192.168.20.0/24"]
        TV["LG webOS TV<br/>192.168.20.50"]
    end
    APP <-->|"TCP control + descriptions<br/>ICMP echo / replies"| FW
    PROXY -->|"Validated unicast wake · UDP 9"| FW
    FW <-->|"Permitted control traffic<br/>and return traffic"| TV
    FW -->|"Unicast wake · UDP 9"| TV
    TV -.->|"New guest-to-trusted connections blocked"| FW
```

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
