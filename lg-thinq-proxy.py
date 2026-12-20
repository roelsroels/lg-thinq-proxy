#!/usr/bin/env python3
"""Selective LG ThinQ SSDP and wake proxy."""
import configparser
import email.utils
import ipaddress
import logging
import selectors
import signal
import socket
import time
from collections import defaultdict, deque
from urllib.parse import quote

VERSION = "0.1.0"
log = logging.getLogger("lg-thinq-proxy")
CONFIG_FILE = "/etc/lg-thinq-proxy.conf"


class RateLimiter:
    def __init__(self, limit):
        if limit < 1:
            raise ValueError("Rate limit must be positive")
        self.limit = limit
        self.clients = defaultdict(deque)

    def allow(self, address):
        now = time.monotonic()
        timestamps = self.clients[address]
        while timestamps and timestamps[0] <= now - 1:
            timestamps.popleft()
        if len(timestamps) >= self.limit:
            return False
        timestamps.append(now)
        return True

    def cleanup(self):
        now = time.monotonic()
        for address, timestamps in list(self.clients.items()):
            if not timestamps or timestamps[-1] <= now - 1:
                del self.clients[address]


def wake_packet(mac):
    raw = bytes.fromhex(mac.replace(":", ""))
    if len(raw) != 6:
        raise ValueError("Invalid MAC address")
    return b"\xff" * 6 + raw * 16 + b"\x00" * 6 + b"THINQ"


def search_target(data):
    lines = data.decode(errors="replace").splitlines()
    if not lines or not lines[0].upper().startswith("M-SEARCH "):
        return None
    headers = {}
    for line in lines[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    if headers.get("man", "").lower() != '"ssdp:discover"':
        return None
    return headers.get("st")


def response(tv, target, info, age):
    lines = [
        "HTTP/1.1 200 OK",
        f"Location: http://{tv}:{info['port']}/",
        f"Cache-Control: max-age={age}",
        f"Server: {info['server']}",
        "EXT:",
        f"USN: uuid:{info['uuid']}::{target}",
        f"ST: {target}",
        f"Date: {email.utils.formatdate(usegmt=True)}",
    ]
    if "extra" in info:
        lines.append(info["extra"])
    return ("\r\n".join(lines) + "\r\n\r\n").encode()


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    cfg = configparser.ConfigParser(interpolation=None)
    if not cfg.read(CONFIG_FILE):
        raise RuntimeError(f"Cannot read {CONFIG_FILE}")
    net = cfg["network"]
    local = str(ipaddress.IPv4Address(net["local_ip"]))
    trusted = ipaddress.IPv4Network(net["local_network"])
    broadcast = str(ipaddress.IPv4Address(net["broadcast_ip"]))
    tv = str(ipaddress.IPv4Address(net["tv_ip"]))
    if ipaddress.IPv4Address(local) not in trusted or broadcast != str(trusted.broadcast_address):
        raise ValueError("Local network or broadcast mismatch")
    socket.if_nametoindex(net["interface"])
    multicast = cfg["ssdp"]["multicast_ip"]
    ssdp_port = cfg["ssdp"].getint("port")
    age = cfg["ssdp"].getint("cache_max_age")
    wol_port = cfg["wol"].getint("port")
    services = {}
    for target, section in [
        ("urn:lge-com:service:webos-second-screen:1", "webos"),
        ("urn:schemas-upnp-org:device:MediaRenderer:1", "dlna"),
    ]:
        info = dict(cfg[section])
        info["port"] = cfg[section].getint("port")
        if section == "dlna":
            info["extra"] = "DLNADeviceName.lge.com: " + quote(info["device_name"], safe="")
        services[target] = info
    packets = {wake_packet(mac.strip()): mac.strip() for mac in cfg["wol"]["mac_addresses"].split(",")}
    limits = {name: RateLimiter(cfg["security"].getint(name + "_requests_per_second")) for name in ("ssdp", "wol")}
    running = True

    def shutdown(signum, frame):
        nonlocal running
        running = False

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    with selectors.DefaultSelector() as selector, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as ssdp, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as wol, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        ssdp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        ssdp.bind(("", ssdp_port))
        ssdp.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, socket.inet_aton(multicast) + socket.inet_aton(local))
        wol.bind((broadcast, wol_port))
        sender.bind((local, 0))
        selector.register(ssdp, selectors.EVENT_READ, "ssdp")
        selector.register(wol, selectors.EVENT_READ, "wol")
        log.info("LG ThinQ proxy started; target %s", tv)
        while running:
            for key, _ in selector.select(timeout=1):
                try:
                    data, client = key.fileobj.recvfrom(65535)
                    if ipaddress.IPv4Address(client[0]) not in trusted:
                        continue
                    if not limits[key.data].allow(client[0]):
                        continue
                    if key.data == "ssdp":
                        target = search_target(data)
                        if target in services:
                            sender.sendto(response(tv, target, services[target], age), client)
                    elif data in packets:
                        sender.sendto(data, (tv, wol_port))
                        log.info("WoL forwarded: %s -> %s:%d (MAC %s)", client[0], tv, wol_port, packets[data])
                except OSError as exc:
                    log.warning("Packet processing failed: %s", exc)
            for limiter in limits.values():
                limiter.cleanup()
    log.info("LG ThinQ proxy stopped")


if __name__ == "__main__":
    main()
