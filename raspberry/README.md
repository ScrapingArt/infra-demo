# Raspberry Pi Remote Extension

Ansible automation to deploy a Raspberry Pi 3B+ (1GB RAM) as a remote satellite of the OrangePi infrastructure. The RPi connects back to OrangePi over a permanent WireGuard tunnel and exposes zero application ports on the host.

## Current Services

| Service | Status | Memory | Access |
|---------|--------|--------|--------|
| WireGuard Client (wg0) | Running | ~10 MB | VPN to OrangePi — 10.55.55.20 |
| WGDashboard (wg1) | Running | ~100 MB | SSH tunnel to port 10086 |
| IP Tracker cron | Running | ~5 MB | Logs public IP every 15 min |
| Home Assistant | Disabled | — | Too resource-intensive for 1GB RAM |

**Memory**: ~450 MB / 906 MB used (50% free).

## Network Architecture

```text
Internet
  │
  └── RPi (wg0: 10.55.55.20) ←──── WireGuard tunnel ────► OrangePi (10.55.55.1)
        │                                                        │
        │   Podman network (10.102.10.0/24)                      └── NPM: wg-rpi.example.com
        └── wgdashboard (10.102.10.3) ── wg1 ──► User devices (10.66.66.x)
                                                   └── Access: RPi local LAN (192.168.x.x)
```

**WireGuard dual role:**

- **wg0** (client, systemd-networkd): permanent split-tunnel to OrangePi. Routes `10.55.55.0/24` and `10.89.0.0/16` only. DNS: `10.101.10.2` (OrangePi Pi-hole).
- **wg1** (server, inside WGDashboard container): accepts connections from user devices. Provides VPN access to the RPi's local LAN.

**Rootless Podman isolation:** container IPs (`10.102.10.x`) are not reachable from the host. Only `51820/udp` (WireGuard) is published to the host. Management access requires SSH tunneling.

## Prerequisites

- Debian-based Raspberry Pi OS (Bookworm recommended)
- SSH access to the RPi on the local network
- `ansible-vault` passphrase for `secrets.yml`
- OrangePi WireGuard public key and endpoint

## Secrets Setup

```bash
cp secrets.yml.template secrets.yml
ansible-vault edit secrets.yml
```

Required keys: `orangepi_wg_pubkey`, `orangepi_wg_endpoint`, `wgdashboard_user_rpi`, `wgdashboard_pass_rpi`, `ip_tracker_user`, `ip_tracker_pass`, `domain`.

## Deployment

```bash
make setup          # Full deployment (all steps in order)
```

Individual targets:

```bash
make podman-install   # Install rootless Podman
make wireguard-client # Configure wg0 (systemd-networkd) to OrangePi
make deploy           # Deploy WGDashboard quadlet
make wireguard-server # Onboard WGDashboard, create wg1
make ip-tracker       # Deploy IP tracker cron script
```

After `make wireguard-client`, the playbook prints the RPi's WireGuard public key. Add it as a peer on OrangePi before continuing.

After full deployment, configure OrangePi NPM proxies:

```bash
# In the orangepi repo
make npm-rpi-proxies
```

## Access Methods

### SSH via WireGuard VPN (recommended)

```bash
ssh raspberry@10.55.55.20
```

Requires being connected to OrangePi's WireGuard network (wg0 peer).

### SSH via public IP (fallback)

```bash
# Get RPi's current public IP from OrangePi logs
ssh orangepi@ssh.example.com "tail -20 ~/ip-tracker/logs/ip-tracker.log | grep RPi-IP-Tracker"
ssh raspberry@<public-ip>
```

### WGDashboard UI

Not accessible via public URL. Use SSH port forwarding:

```bash
ssh -L 10086:localhost:10086 raspberry@10.55.55.20
# Open: http://localhost:10086
```

## Verification

```bash
# WireGuard client (wg0)
sudo wg show wg0
ping 10.55.55.1       # OrangePi
ping 10.101.10.2       # OrangePi Pi-hole (DNS)

# WireGuard server (wg1, inside container)
podman exec wgdashboard wg show wg1

# Services
systemctl --user status wgdashboard

# IP tracker
tail /home/raspberry/ip-tracker-ping.log

# Memory
free -h
podman stats --no-stream
```

## Troubleshooting

**wg0 not connecting:**

```bash
sudo systemctl restart systemd-networkd
journalctl -u systemd-networkd -n 50
```

**WGDashboard not starting:**

```bash
systemctl --user status wgdashboard
podman logs wgdashboard
systemctl --user restart wgdashboard
```

**IP tracker not logging:**

```bash
/home/raspberry/scripts/ip-tracker-ping.sh   # run manually
cat /home/raspberry/ip-tracker-ping.log       # check output
crontab -l                                    # verify cron entry
```

**High memory:**

```bash
free -h
podman stats --no-stream
sudo swapoff -a && sudo swapon -a   # clear swap if needed
```

## Project Structure

```
raspberry/
├── Makefile
├── ansible.cfg
├── inventory.ini
├── secrets.yml               # Encrypted with ansible-vault
├── secrets.yml.template
├── playbooks/
│   ├── container-runtime/podman/
│   │   ├── podman_install.yml
│   │   └── podman_deploy.yml
│   └── services/
│       ├── wireguard_client.yml
│       ├── wireguard_server.yml
│       ├── homeassistant_minimal.yml
│       └── ip_tracker_cron.yml
└── templates/
    ├── quadlets/
    │   ├── rpi.network.j2
    │   ├── homeassistant-rpi.container.j2
    │   └── wgdashboard-rpi.container.j2
    ├── wireguard/
    │   ├── 99-wg0.netdev.j2
    │   └── 99-wg0.network.j2
    ├── homeassistant/
    │   └── configuration.yaml.j2
    └── scripts/
        └── ip-tracker-ping.sh.j2
```

## Related

- [OrangePi infrastructure](../orangepi/README.md)
- [Technical reference](docs/OPERATIONS.md)
