# Security

Deploy only on trusted networks. SSDP and WoL are unauthenticated protocols. Source subnet checks and exact wake payload validation do not authenticate a sender. Do not expose UDP 1900 or 9 to the internet. Use the optional systemd network restrictions and narrowly scoped firewall rules. The service needs CAP_NET_BIND_SERVICE for UDP 9, not root or raw sockets.

Keep actual configuration and captures out of version control. Report vulnerabilities privately to the repository owner; avoid posting sensitive network details in public issues.
