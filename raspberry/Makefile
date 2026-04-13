HOST ?= wireguard
INVENTORY = inventory.ini
LIMIT = --limit $(HOST)
VAULT = --ask-vault-pass
BECOME = --ask-become-pass
CHECK = --check --diff

.PHONY: help setup podman-install deploy wireguard-client wireguard-server homeassistant ip-tracker init ping check check-podman-install check-deploy lint

help:
	@echo "Raspberry Pi deployment targets:"
	@echo "  setup            - Complete setup (all steps)"
	@echo "  podman-install   - Install Podman rootless"
	@echo "  wireguard-client - Configure WireGuard client (to OrangePi)"
	@echo "  deploy           - Deploy services (HA + WGDashboard)"
	@echo "  wireguard-server - Configure WGDashboard server"
	@echo "  homeassistant    - Configure Home Assistant (minimal)"
	@echo "  ip-tracker       - Setup IP tracker phone home cron"
	@echo ""
	@echo "Check targets:"
	@echo "  check            - Dry-run all template playbooks (--check --diff)"
	@echo "  check-podman-install - Dry-run podman_install templates"
	@echo "  check-deploy     - Dry-run podman_deploy templates"
	@echo "  lint             - Run ansible-lint on all playbooks"

setup: podman-install wireguard-client deploy wireguard-server homeassistant ip-tracker

podman-install:
	ansible-playbook -i $(INVENTORY) playbooks/podman/podman_install.yml $(VAULT) $(BECOME) $(LIMIT)

wireguard-client:
	ansible-playbook -i $(INVENTORY) playbooks/services/wireguard_client.yml $(VAULT) $(BECOME) $(LIMIT)

deploy:
	ansible-playbook -i $(INVENTORY) playbooks/podman/podman_deploy.yml $(VAULT) $(BECOME) $(LIMIT)

wireguard-server:
	ansible-playbook -i $(INVENTORY) playbooks/services/wireguard_server.yml $(VAULT) $(LIMIT)

homeassistant:
	ansible-playbook -i $(INVENTORY) playbooks/services/homeassistant_minimal.yml $(VAULT) $(LIMIT)

ip-tracker:
	ansible-playbook -i $(INVENTORY) playbooks/services/ip_tracker_cron.yml $(VAULT) $(BECOME) $(LIMIT)

# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------

init:
	@if [ ! -f inventory.ini ]; then \
		cp inventory.ini.template inventory.ini; \
		echo "inventory.ini created — replace <RASPBERRY_IP> with the actual IP"; \
	else \
		echo "inventory.ini already exists, skipping"; \
	fi

ping:
	ansible all -i $(INVENTORY) -m ping

# ---------------------------------------------------------------------------
# Check / Test targets
# ---------------------------------------------------------------------------

check: check-podman-install check-deploy
	@echo "All checks passed"

check-podman-install:
	ansible-playbook -i $(INVENTORY) playbooks/podman/podman_install.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)

check-deploy:
	ansible-playbook -i $(INVENTORY) playbooks/podman/podman_deploy.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)

lint:
	ansible-lint playbooks/
