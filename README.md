# Home Infrastructure

Ansible automation for a two-node home server setup designed for ultra-low power consumption and minimal environmental impact. This repository contains the configuration for:

- **Primary Node:** OrangePi Zero 3 (4 GB RAM)
- **Satellite Node:** Raspberry Pi 3B+ (1 GB RAM)

Both are managed via `make` + Ansible playbooks with `ansible-vault`-encrypted secrets. All services run in rootless Podman containers.

> [!IMPORTANT]
> **Demonstration Only:** This repository is a public demonstration of what we have achieved on our local infrastructure. It is **not production-ready** as-is. All IP addresses, hostnames, and credentials have been randomized or replaced with placeholders to ensure privacy and security.

## The Hardware

We intentionally chose limited hardware environments (1 GB and 4 GB RAM) to force us to find high-efficiency solutions with the minimal possible system impact. These ARM-based boards are ideal for home server use as they draw close to no power while remaining remarkably capable when properly optimized.

## Repository Structure

```text
.
├── orangepi/   — OrangePi home server (primary node)
└── raspberry/  — Raspberry Pi remote satellite
```

Each subdirectory is a self-contained Ansible project with its own `Makefile`, `inventory.ini`, and `secrets.yml`.

## OrangePi (4 GB)

Runs 13+ rootless Podman containers managed by systemd Quadlets:

| Category | Services |
|----------|----------|
| Networking | Pi-hole (DNS + ad blocking), Nginx Proxy Manager, WGDashboard (WireGuard VPN), Cloudflared |
| Home automation | Home Assistant, Mosquitto (MQTT broker), Zigbee2MQTT |
| Storage / sync | CopyParty, Baikal (CalDAV/CardDAV), CouchDB (Obsidian LiveSync) |
| Security | Vaultwarden (Bitwarden-compatible password manager) |
| Utilities | Stirling-PDF, Homepage dashboard, IP Tracker |

Two isolated Podman networks (`infra`, `proxy`) keep management traffic (DNS, MQTT) separate from HTTP/proxy traffic. Nginx Proxy Manager bridges both networks and terminates TLS using Cloudflare-issued wildcard certificates.

→ See [orangepi/README.md](orangepi/README.md) for full service table, network diagram, and deployment instructions.

## Raspberry Pi (1 GB)

A remote satellite node based on a Raspberry Pi 3B+:

- Maintains a permanent WireGuard tunnel back to the OrangePi (wg0 client).
- Runs its own WGDashboard instance (wg1 server) for remote user device access.
- Runs an IP tracker cron job that reports its public IP to the OrangePi.

→ See [raspberry/README.md](raspberry/README.md) for deployment instructions.

## Prerequisites

- Ansible ≥ 2.14 (`pip install ansible`)
- `ansible-vault` passphrase for `secrets.yml`
- SSH key access to each host
- Cloudflare account with DNS API token (OrangePi only, for TLS certificates)

## Quick Start

```bash
# OrangePi
cd orangepi
cp secrets.yml.template secrets.yml
ansible-vault edit secrets.yml   # fill in your values
make setup

# Raspberry Pi
cd raspberry
cp secrets.yml.template secrets.yml
ansible-vault edit secrets.yml
make setup
```

## Secrets

Neither `secrets.yml` nor `inventory.ini` are committed. Copy from the `.template` files and populate with your own values before running any playbook.

## License

MIT
