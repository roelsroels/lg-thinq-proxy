# UniFi firewall

Use a fixed television address on an isolated VLAN and a Linux proxy on the trusted VLAN. Keep guest-initiated access to trusted hosts blocked.

| Source | Destination | Protocol | Ports | Return traffic |
|---|---|---|---|---|
| Trusted clients | TV only | TCP | Observed description and control ports | Allow |
| Trusted clients | TV only | ICMP IPv4 echo | — | Allow |
| Proxy host (and optionally Home Assistant host) only | TV only | UDP | 9 | Not required |

Observed TCP ports on one tested model: 1524, 1864, 3000, 3001. Other existing TV integrations may require additional ports; do not open them without need. Direct UDP 1900 to the TV was allowed in the original setup but not proven necessary for basic control. No general cross-VLAN multicast forwarding is needed. Permit trusted clients to reach the proxy's local UDP listeners; restrict host firewall access to the trusted interface/subnet. Enable mobile power-on on the television.

The proxy advertises the TV's real IP and does not relay control connections. Configure optional systemd restrictions using your own addresses and interface.

For extended standby ARP recovery and independent Home Assistant wake, see [extended standby](extended-standby.md).
