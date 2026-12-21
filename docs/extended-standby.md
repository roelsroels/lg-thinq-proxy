# Extended standby and optional ARP monitor

On a tested LG G6 and UXG-Lite, the TV stopped answering ARP in standby. The gateway neighbour state progressed from REACHABLE to DELAY, INCOMPLETE and FAILED. The proxy logged successful UDP submission but the TV did not wake. A static neighbour entry restored ThinQ wake, including after more than 20 minutes of standby.

## Diagnose and test

On the gateway, inspect the TV neighbour entry while awake and after standby:

```sh
ip -4 neigh show 192.168.20.50 dev br20
```

All addresses, MACs, interface names and accounts here are examples. Confirm the actual active network MAC while the TV is awake. If resolution fails, test as an authorized gateway administrator:

```sh
ip neigh replace 192.168.20.50 lladdr 02:00:00:00:00:02 nud permanent dev br20
```

Test ThinQ while the TV is still asleep. Roll back with `ip neigh del 192.168.20.50 dev br20`. A DHCP reservation is not a permanent neighbour entry. Do not pin an address that can be reassigned to another device.

## Optional external monitor

Use only if the static entry resolves your problem and a native persistent gateway setting is unavailable. The monitor runs on a trusted Linux host, not on the gateway. It requires Bash, OpenSSH, systemd and an authorized gateway account able to modify neighbours. Prefer a dedicated restricted credential where supported; a root-capable SSH key grants broad gateway access and must be protected. Verify the gateway host key independently and establish noninteractive SSH as the local service user before enabling the timer. Do not disable host key verification.

```sh
sudo install -m 755 optional/arp-monitor.sh /usr/local/sbin/lg-thinq-arp-monitor
sudo install -m 644 optional/lg-thinq-arp-monitor.service.example /etc/systemd/system/lg-thinq-arp-monitor.service
sudo install -m 644 optional/lg-thinq-arp-monitor.timer /etc/systemd/system/
sudo vim /etc/systemd/system/lg-thinq-arp-monitor.service
```

Set User and all five ExecStart arguments to your actual local account, gateway SSH account, gateway address, TV address, active MAC and TV VLAN interface. The local account needs readable SSH credentials and known_hosts. Then:

```sh
sudo systemctl daemon-reload
sudo systemctl start lg-thinq-arp-monitor.service
sudo systemctl enable --now lg-thinq-arp-monitor.timer
systemctl list-timers lg-thinq-arp-monitor.timer
sudo journalctl -t lg-thinq-arp-monitor
```

The monitor checks approximately every minute, restores missing or incorrect entries, and logs changes or failures. A correct entry normally produces no script output. Systemd lifecycle messages may still be logged. The deployed prototype restored a deliberately deleted entry automatically; actual gateway reboot, reprovisioning and firmware upgrade recovery have not been tested. Recovery depends on SSH access and the interface and addresses remaining valid. The public parameterized example is adapted from that prototype.

To uninstall, disable the timer, stop the service, remove the two installed units and script, reload systemd, then remove the permanent neighbour entry on the gateway if no longer needed. The main proxy installer does not install this optional component.

## Home Assistant

The webOS entity can become unavailable during standby even with permanent ARP. Enable the Wake on LAN integration and test the independent action:

```yaml
action: wake_on_lan.send_magic_packet
data:
  mac: "02:00:00:00:00:02"
  broadcast_address: "192.168.20.50"
  broadcast_port: 9
```

The destination is deliberately unicast. Allow UDP 9 only from the Home Assistant host and proxy to the TV. No return rule is needed for wake. This independent action was tested successfully with the static neighbour entry and scoped firewall rule. It does not keep the webOS entity available in standby.
