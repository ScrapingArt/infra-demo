.PHONY: all setup firewall podman-install certbot deploy npm npm-hosts-update pihole homeassistant homeassistant-rebuild copyparty-update npm-update-setup help init ping check check-podman-install check-deploy check-homeassistant check-mosquitto check-wgdashboard check-vaultwarden lint test vaultwarden homepage

# Default host for all operations
HOST ?= local
ORANGEPI_IP ?= 192.168.72.10
INVENTORY = inventory.ini
LIMIT = --limit $(HOST)
VAULT = --ask-vault-pass
BECOME = --ask-become-pass
CHECK = --check --diff

# Colors for output
GREEN = \033[0;32m
YELLOW = \033[1;33m
NC = \033[0m # No Color

help:
	@echo "$(GREEN)Available targets:$(NC)"
	@echo "  $(YELLOW)init$(NC)             - Create inventory.ini from template (first run)"
	@echo "  $(YELLOW)setup$(NC)            - Complete setup (firewall -> npm)"
	@echo "  $(YELLOW)firewall$(NC)         - Configure UFW firewall"
	@echo "  $(YELLOW)podman-install$(NC)   - Install Podman rootless"
	@echo "  $(YELLOW)certbot$(NC)          - Get SSL certificates via Cloudflare"
	@echo "  $(YELLOW)certbot-setup$(NC)    - Setup certbot cronjobs (skip renewal)"
	@echo "  $(YELLOW)deploy$(NC)           - Deploy all services with Podman Quadlets"
	@echo "  $(YELLOW)npm$(NC)              - Configure Nginx Proxy Manager (first run)"
	@echo "  $(YELLOW)npm-hosts-update$(NC) - Update NPM proxy hosts only"
	@echo "  $(YELLOW)npm-update$(NC)       - Update NPM certificates"
	@echo "  $(YELLOW)npm-update-setup$(NC) - Install npm_update.yml cronjob on server"
	@echo "  $(YELLOW)npm-rpi-proxies$(NC)  - Add NPM proxy hosts for Raspberry Pi services"
	@echo "  $(YELLOW)pihole$(NC)           - Configure Pi-hole"
	@echo "  $(YELLOW)homeassistant$(NC)    - Configure Home Assistant"
	@echo "  $(YELLOW)copyparty-update$(NC) - Update CopyParty configuration"
	@echo "  $(YELLOW)baikal$(NC)          - Deploy Baikal CalDAV/CardDAV server"
	@echo "  $(YELLOW)couchdb$(NC)         - Deploy CouchDB for Obsidian LiveSync"
	@echo "  $(YELLOW)vaultwarden$(NC)     - Deploy Vaultwarden password manager"
	@echo "  $(YELLOW)homepage$(NC)        - Deploy Homepage dashboard"
	@echo "  $(YELLOW)mosquitto$(NC)       - Configure Mosquitto MQTT Broker"

	@echo "  $(YELLOW)zigbee2mqtt$(NC)     - Configure Zigbee2MQTT"
	@echo "  $(YELLOW)wgdashboard$(NC)     - Configure WireGuard Dashboard"
	@echo "  $(YELLOW)wgdashboard-test$(NC) - Test WGDashboard deployment"
	@echo "  $(YELLOW)wgdashboard-logs$(NC) - View WGDashboard service logs"
	@echo "  $(YELLOW)wgdashboard-status$(NC) - Check WGDashboard service status"
	@echo "  $(YELLOW)ip-logs$(NC)          - View last 10 IP tracker log entries"
	@echo ""
	@echo "$(GREEN)Check / Test targets:$(NC)"
	@echo "  $(YELLOW)check$(NC)            - Dry-run all template playbooks against live host (--check --diff)"
	@echo "  $(YELLOW)check-podman-install$(NC) - Dry-run podman_install templates"
	@echo "  $(YELLOW)check-deploy$(NC)     - Dry-run podman_deploy templates"
	@echo "  $(YELLOW)check-homeassistant$(NC) - Dry-run homeassistant templates"
	@echo "  $(YELLOW)check-couchdb$(NC)       - Dry-run couchdb templates"
	@echo "  $(YELLOW)check-vaultwarden$(NC)   - Dry-run vaultwarden templates"
	@echo "  $(YELLOW)check-mosquitto$(NC)  - Dry-run mosquitto template"

	@echo "  $(YELLOW)check-wgdashboard$(NC) - Dry-run wireguard templates"
	@echo "  $(YELLOW)lint$(NC)             - Run ansible-lint on all playbooks"
	@echo "  $(YELLOW)test$(NC)             - Run pytest template unit tests (no host required)"
	@echo ""
	@echo "$(GREEN)Usage:$(NC)"
	@echo "  make setup          # Run complete setup"
	@echo "  make HOST=scrap setup  # Run on different host"
	@echo "  make check          # Validate templates against live host"
	@echo "  make test           # Run local unit tests"

all: setup

setup: firewall podman-install certbot deploy npm pihole homeassistant
	@echo "$(GREEN)✓ Complete setup finished!$(NC)"

firewall:
	@echo "$(YELLOW)→ Configuring firewall...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/infrastructure/firewall.yml $(VAULT) $(BECOME) $(LIMIT)

podman-install:
	@echo "$(YELLOW)→ Installing Podman...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/podman/podman_install.yml $(VAULT) $(BECOME) $(LIMIT)

certbot:
	@echo "$(YELLOW)→ Getting SSL certificates...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/cloudflare/certbot.yml $(VAULT) $(BECOME) $(LIMIT)

certbot-setup:
	@echo "$(YELLOW)→ Setting up certbot cronjob (skip renewal)...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/cloudflare/certbot.yml $(VAULT) $(BECOME) $(LIMIT) -e skip_renewal=true

deploy:
	@echo "$(YELLOW)→ Deploying services with Podman Quadlets...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/podman/podman_deploy.yml $(VAULT) $(BECOME) $(LIMIT)

npm:
	@echo "$(YELLOW)→ Configuring Nginx Proxy Manager...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/cloudflare/npm.yml $(VAULT) $(BECOME) $(LIMIT) -e first_run=true

npm-hosts-update:
	@echo "$(YELLOW)→ Updating NPM proxy hosts...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/cloudflare/npm.yml $(VAULT) $(BECOME) $(LIMIT)

npm-update:
	@echo "$(YELLOW)→ Updating NPM certificates...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/cloudflare/npm_update.yml $(VAULT) $(BECOME) $(LIMIT)

npm-update-setup:
	@echo "$(YELLOW)→ Setting up npm_update cronjob on server...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/cloudflare/npm_update_cronjob.yml $(VAULT) $(BECOME) $(LIMIT)

pihole:
	@echo "$(YELLOW)→ Configuring Pi-hole...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/pihole.yml $(VAULT) $(BECOME) $(LIMIT)

homeassistant:
	@echo "$(YELLOW)→ Configuring Home Assistant...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/homeassistant.yml $(VAULT) $(BECOME) $(LIMIT)

copyparty-update:
	@echo "$(YELLOW)→ Updating CopyParty configuration...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/copyparty_update.yml $(VAULT) $(BECOME) $(LIMIT)

baikal:
	@echo "$(YELLOW)→ Deploying Baikal...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/baikal.yml $(VAULT) $(BECOME) $(LIMIT)

couchdb:
	@echo "$(YELLOW)→ Deploying CouchDB...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/couchdb.yml $(VAULT) $(BECOME) $(LIMIT)

vaultwarden:
	@echo "$(YELLOW)→ Deploying Vaultwarden...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/vaultwarden.yml $(VAULT) $(BECOME) $(LIMIT)

homepage:
	@echo "$(YELLOW)→ Deploying Homepage dashboard...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/homepage.yml $(VAULT) $(BECOME) $(LIMIT)

mosquitto:
	@echo "$(YELLOW)→ Configuring Mosquitto MQTT Broker...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/mosquitto.yml $(VAULT) $(BECOME) $(LIMIT)

zigbee2mqtt:
	@echo "$(YELLOW)→ Configuring Zigbee2MQTT...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/zigbee2mqtt.yml $(VAULT) $(BECOME) $(LIMIT)

wgdashboard:
	@echo "$(YELLOW)→ Configuring WireGuard Dashboard...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/wireguard.yml $(VAULT) $(BECOME) $(LIMIT)

wgdashboard-test:
	@echo "$(YELLOW)→ Testing WGDashboard deployment...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/wgdashboard_test.yml $(VAULT) $(BECOME) $(LIMIT)

wgdashboard-logs:
	@echo "$(YELLOW)→ WGDashboard service logs...$(NC)"
	@ssh -i ~/.ssh/id_rsa orangepi@$(ORANGEPI_IP) "journalctl --user -u wgdashboard.service -n 50 --no-pager"

wgdashboard-status:
	@echo "$(YELLOW)→ WGDashboard service status...$(NC)"
	@ssh -i ~/.ssh/id_rsa orangepi@$(ORANGEPI_IP) "systemctl --user status wgdashboard.service --no-pager"

ip-logs:
	@echo "$(YELLOW)→ Last 10 IP tracker log entries...$(NC)"
	@ssh -i ~/.ssh/id_rsa orangepi@$(ORANGEPI_IP) "tail -n 10 ~/ip-tracker/logs/ip-tracker.log"

# Quick command to restart a specific service
restart-%:
	@echo "$(YELLOW)→ Restarting $* service...$(NC)"
	ssh -i ~/.ssh/id_rsa orangepi@$(ORANGEPI_IP) "systemctl --user restart $*.service"


npm-rpi-proxies:
	ansible-playbook -i $(INVENTORY) playbooks/cloudflare/npm_rpi_proxies.yml $(VAULT) $(LIMIT)

# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------

init:
	@if [ ! -f inventory.ini ]; then \
	        cp inventory.ini.template inventory.ini; \
	        echo "$(GREEN)✓ inventory.ini created from template — edit ansible_host if needed$(NC)"; \
	else \
	        echo "$(YELLOW)inventory.ini already exists, skipping$(NC)"; \
	fi

ping:
	@echo "$(YELLOW)→ Pinging hosts...$(NC)"
	ansible all -i $(INVENTORY) -m ping

# ---------------------------------------------------------------------------
# Check / Test targets
# ---------------------------------------------------------------------------

check: check-podman-install check-deploy check-homeassistant check-couchdb check-vaultwarden check-mosquitto check-wgdashboard
	@echo "$(GREEN)✓ All checks passed$(NC)"

check-podman-install:
	@echo "$(YELLOW)→ Checking podman-install templates...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/podman/podman_install.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)

check-deploy:
	@echo "$(YELLOW)→ Checking deploy templates...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/podman/podman_deploy.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)

check-homeassistant:
	@echo "$(YELLOW)→ Checking homeassistant templates...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/homeassistant.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)

check-couchdb:
	@echo "$(YELLOW)→ Checking couchdb templates...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/couchdb.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)

check-vaultwarden:
	@echo "$(YELLOW)→ Checking vaultwarden templates...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/vaultwarden.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)

check-mosquitto:
	@echo "$(YELLOW)→ Checking mosquitto template...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/mosquitto.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)

check-wgdashboard:
	@echo "$(YELLOW)→ Checking wireguard templates...$(NC)"
	ansible-playbook -i $(INVENTORY) playbooks/services/wireguard.yml $(VAULT) $(BECOME) $(LIMIT) $(CHECK)
lint:
	@echo "$(YELLOW)→ Running ansible-lint...$(NC)"
	ansible-lint playbooks/

test:
	@echo "$(YELLOW)→ Running template unit tests...$(NC)"
	pip install -q -r tests/requirements.txt
	python -m pytest tests/ -v
