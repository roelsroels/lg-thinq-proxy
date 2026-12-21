# Troubleshooting

- Check service status: `systemctl status lg-thinq-proxy`.
- Check logs: `journalctl -u lg-thinq-proxy -f`.
- Check UDP listeners: `sudo ss -lunp`.
- Obtain actual SSDP description URLs, UUIDs and server headers by capturing discovery on the TV's own VLAN. The example values are placeholders.
- If discovery works but status is offline, check direct TCP and ICMP reachability.
- If wake fails, enable mobile power-on, verify the TV MAC addresses and inspect the broadcast packet format. This implementation accepts only the observed ThinQ 113-byte format.
- Unicast wake can fail when the sleeping TV stops answering ARP. Inspect the gateway neighbour state and follow [extended standby recovery](extended-standby.md). Successful proxy logging alone does not establish delivery.
- If optional hardening breaks traffic, remove only the installed hardening drop-in, reload systemd and restart.
