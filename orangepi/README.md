# OrangePi Home Server

Ansible automation for deploying a secure, containerized home server on a Debian-based OrangePi. All services run as rootless Podman containers managed by systemd Quadlets.

## Services

| Service | Container IP | Published Port | Public URL |
|---------|-------------|----------------|------------|
| Pi-hole | 10.101.10.2 | 53/tcp+udp, 8080 | — |
| Nginx Proxy Manager | 10.101.2.2, 10.101.10.4 | 80, 443, 81 | — |
| Home Assistant | 10.101.10.6, 10.101.2.3 | 8123 | https://ha.example.com |
| WGDashboard | 10.101.10.3 | 10086, 51820/udp | https://wg.example.com |
| Baikal (CalDAV/CardDAV) | 10.101.2.8 | 8085 | https://baikal.example.com |
| CopyParty | 10.101.2.9 | — | https://files.example.com |
| Mosquitto (MQTT) | 10.101.10.5, 10.101.2.4 | 1883, 9001 | — |
| Zigbee2MQTT | 10.101.2.5 | 8080 | https://z2m.example.com |
| Stirling-PDF | 10.101.2.12 | 8082 | https://pdf.example.com |
| CouchDB | 10.101.2.14 | — | https://couchdb.example.com |
| Vaultwarden | 10.101.2.15 | — | https://vaultwarden.example.com |
| Homepage | 10.101.2.6 | — | https://home.example.com |
| IP Tracker | 10.101.2.11 | — | https://ping.example.com |
| Cloudflared | host network | — | — |

## Network Architecture

Two isolated Podman networks:

```text
infra.network (10.101.10.0/24)       proxy.network (10.101.2.0/24)
─────────────────────────────       ────────────────────────────
10.101.10.2  Pi-hole (DNS)           10.101.2.2   Nginx Proxy Manager
10.101.10.3  WGDashboard             10.101.2.3   Home Assistant
10.101.10.4  Nginx Proxy Manager     10.101.2.4   Mosquitto
10.101.10.5  Mosquitto               10.101.2.5   Zigbee2MQTT
10.101.10.6  Home Assistant          10.101.2.6   Homepage
                                    10.101.2.8   Baikal
                                    10.101.2.9   CopyParty
                                    10.101.2.11  IP Tracker
                                    10.101.2.12  Stirling-PDF
                                    10.101.2.14  CouchDB
                                    10.101.2.15  Vaultwarden
```

NPM, Home Assistant, and Mosquitto are attached to both networks. NPM bridges internet traffic into the proxy network; infra network is for internal service-to-service communication (DNS, MQTT, IoT).

WireGuard VPN (wg0) is a full-tunnel: connected clients use Pi-hole (10.101.10.2) as DNS.

## Prerequisites

- Debian 12 (Bookworm) on the OrangePi
- SSH key access (`~/.ssh/id_rsa`)
- Cloudflare account with DNS API token (for certificates)
- `ansible-vault` passphrase for `secrets.yml`

## Secrets Setup

```bash
cp secrets.yml.template secrets.yml
ansible-vault edit secrets.yml
```

Key fields: `domain`, `cloudflare_api_token`, `npm_mail`, `npm_pass`, `pihole_pass`, `wgdashboard_user`, `wgdashboard_pass`, `homeassistant_user`, `homeassistant_pass`, `couchdb_user`, `couchdb_pass`, `vaultwarden_admin_token`.

## Deployment

```bash
make setup
```

Runs in order: `firewall` → `podman-install` → `certbot` → `deploy` → `npm` → `pihole` → `homeassistant`

Individual targets:

```bash
make firewall          # Configure UFW
make podman-install    # Install rootless Podman
make certbot           # Obtain wildcard SSL cert via Cloudflare DNS
make certbot-setup     # Install certbot cronjob only (skip renewal)
make deploy            # Deploy all Quadlet containers
make npm               # Configure NPM (first run — sets up all proxy hosts)
make npm-hosts-update  # Update NPM proxy hosts only
make npm-update        # Renew certificates in NPM manually
make npm-update-setup  # Install weekly auto-renewal cronjob on server
make pihole            # Configure Pi-hole (blocklists, DNS upstream)
make homeassistant     # Onboard Home Assistant
```

Optional/additional services:

```bash
make baikal            # Deploy Baikal CalDAV/CardDAV
make couchdb           # Deploy CouchDB (Obsidian LiveSync backend)
make vaultwarden       # Deploy Vaultwarden password manager
make stirling-pdf      # Deploy Stirling-PDF
make mosquitto         # Configure Mosquitto MQTT broker
make zigbee2mqtt       # Configure Zigbee2MQTT
make wgdashboard       # Configure WireGuard VPN
make copyparty-update  # Update CopyParty config and users
make npm-rpi-proxies   # Add NPM proxy entries for Raspberry Pi services
```

### Running on a different host

```bash
make HOST=scrap setup
```

## Service Management

```bash
# Restart a service
make restart-<service-name>
# e.g.:
make restart-homeassistant
make restart-pihole
make restart-nginx-proxy-manager

# Stirling-PDF (separate Quadlet, not in podman-deploy)
ssh orangepi@192.168.72.10 "systemctl --user restart stirling-pdf.service"

# View IP tracker logs
make ip-logs

# WireGuard status
make wgdashboard-status
make wgdashboard-logs
```

## Verification

```bash
# All running containers
ssh orangepi@192.168.72.10 "podman ps -a"

# Specific container logs
ssh orangepi@192.168.72.10 "podman logs <container-name>"

# WireGuard VPN
ssh orangepi@192.168.72.10 "sudo podman exec wgdashboard wg show wg0"

# DNS (Pi-hole)
ssh orangepi@192.168.72.10 "dig @10.101.10.2 google.com"
```

## Troubleshooting

**Container not starting:**

```bash
ssh orangepi@192.168.72.10 "systemctl --user status <container>.service"
ssh orangepi@192.168.72.10 "podman logs <container>"
```

**NPM not proxying correctly:**

```bash
# Check NPM is running on both networks
ssh orangepi@192.168.72.10 "podman inspect nginx-proxy-manager | grep -A5 Networks"
# NPM must have IPs on both proxy.network and infra.network
```

**Pi-hole DNS not resolving:**

```bash
ssh orangepi@192.168.72.10 "podman logs pihole | tail -20"
dig @192.168.72.10 google.com   # test from local machine
```

**WireGuard peer not connecting:**

```bash
ssh orangepi@192.168.72.10 "sudo podman exec wgdashboard wg show wg0"
# Check latest handshake timestamp
```

**Certificate expired:**

```bash
make certbot          # re-run certbot container to renew
make npm-update       # push renewed cert to NPM
```

## Project Structure

```text
orangepi/
├── Makefile
├── ansible.cfg
├── inventory.ini
├── secrets.yml               # Encrypted with ansible-vault
├── secrets.yml.template
├── Vagrantfile               # Local Debian VM for testing
├── playbooks/
│   ├── cloudflare/
│   │   ├── certbot.yml           # Obtain/renew SSL certificates
│   │   ├── npm.yml               # Configure all NPM proxy hosts
│   │   ├── npm_rpi_proxies.yml   # Add RPi proxy entries to NPM
│   │   ├── npm_update.yml        # Push renewed certs to NPM
│   │   └── npm_update_cronjob.yml
│   ├── container-runtime/podman/
│   │   ├── podman_install.yml
│   │   └── podman_deploy.yml
│   ├── infrastructure/
│   │   └── firewall.yml
│   └── services/
│       ├── baikal.yml
│       ├── copyparty_update.yml
│       ├── couchdb.yml
│       ├── homeassistant.yml
│       ├── mosquitto.yml
│       ├── pihole.yml
│       ├── stirling-pdf.yml
│       ├── vaultwarden.yml
│       ├── wireguard.yml
│       └── zigbee2mqtt.yml
└── templates/
    ├── quadlets/             # Systemd Quadlet container definitions
    └── ...                   # Jinja2 templates for configs
```

## Related

- [Raspberry Pi satellite](../raspberry/README.md)
- [Technical reference](docs/OPERATIONS.md)
