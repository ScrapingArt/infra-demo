"""
Unit tests for miscellaneous service and script templates.

Covers: Zigbee2MQTT config, CopyParty config, IP-tracker nginx,
WireGuard endpoint-update script, Homepage services/settings.
"""


# ---------------------------------------------------------------------------
# Zigbee2MQTT
# ---------------------------------------------------------------------------

class TestZigbee2mqttConfig:
    def test_homeassistant_integration(self, env, host_vars):
        out = env.get_template('zigbee2mqtt_config.yaml.j2').render(**host_vars)
        assert 'homeassistant: true' in out

    def test_mqtt_server_points_to_mosquitto(self, env, host_vars):
        out = env.get_template('zigbee2mqtt_config.yaml.j2').render(**host_vars)
        # Must target Mosquitto's static IP on the proxy network
        assert 'mqtt://10.101.2.4:1883' in out

    def test_mqtt_credentials_interpolated(self, env, host_vars):
        out = env.get_template('zigbee2mqtt_config.yaml.j2').render(**host_vars)
        assert host_vars['mqtt_user'] in out
        assert host_vars['mqtt_pass'] in out
        assert '{{' not in out

    def test_serial_port(self, env, host_vars):
        out = env.get_template('zigbee2mqtt_config.yaml.j2').render(**host_vars)
        # Direct USB connection — ZBDongle-E flashed with Zigbee NCP firmware
        assert 'port: /dev/ttyUSB0' in out
        assert 'adapter: ember' in out

    def test_frontend_port(self, env, host_vars):
        out = env.get_template('zigbee2mqtt_config.yaml.j2').render(**host_vars)
        assert 'port: 8080' in out

    def test_permit_join_enabled(self, env, host_vars):
        out = env.get_template('zigbee2mqtt_config.yaml.j2').render(**host_vars)
        assert 'permit_join: true' in out


# ---------------------------------------------------------------------------
# CopyParty
# ---------------------------------------------------------------------------

class TestCopypartyConfig:
    def test_ports(self, env, host_vars):
        out = env.get_template('copyparty.conf.j2').render(**host_vars)
        assert '8086' in out
        assert '3923' in out

    def test_reverse_proxy_enabled(self, env, host_vars):
        out = env.get_template('copyparty.conf.j2').render(**host_vars)
        assert 'rproxy: 1' in out

    def test_xff_header(self, env, host_vars):
        out = env.get_template('copyparty.conf.j2').render(**host_vars)
        assert 'xff-hdr: cf-connecting-ip' in out

    def test_account_password_interpolated(self, env, host_vars):
        out = env.get_template('copyparty.conf.j2').render(**host_vars)
        assert host_vars['copyparty_pass'] in out
        assert '{{' not in out

    def test_root_readable_by_all(self, env, host_vars):
        out = env.get_template('copyparty.conf.j2').render(**host_vars)
        assert 'r: *' in out

    def test_priv_section_restricted(self, env, host_vars):
        out = env.get_template('copyparty.conf.j2').render(**host_vars)
        assert '[/priv]' in out
        assert 'rwd: orangepi' in out


# ---------------------------------------------------------------------------
# IP Tracker nginx
# ---------------------------------------------------------------------------

class TestIpTrackerNginx:
    def test_listens_on_80(self, env, host_vars):
        out = env.get_template('ip-tracker-nginx.conf.j2').render(**host_vars)
        assert 'listen 80;' in out

    def test_ip_log_format(self, env, host_vars):
        out = env.get_template('ip-tracker-nginx.conf.j2').render(**host_vars)
        assert 'ip_tracking' in out
        assert '$remote_addr' in out

    def test_forwarded_header_logged(self, env, host_vars):
        out = env.get_template('ip-tracker-nginx.conf.j2').render(**host_vars)
        assert '$http_x_forwarded_for' in out

    def test_health_endpoint_no_auth(self, env, host_vars):
        out = env.get_template('ip-tracker-nginx.conf.j2').render(**host_vars)
        assert 'location /health' in out
        assert 'auth_basic off' in out

    def test_root_returns_200(self, env, host_vars):
        out = env.get_template('ip-tracker-nginx.conf.j2').render(**host_vars)
        assert 'return 200' in out


# ---------------------------------------------------------------------------
# WireGuard endpoint-update script
# ---------------------------------------------------------------------------

class TestWgEndpointUpdateScript:
    def test_shebang(self, env, host_vars):
        out = env.get_template('wg-endpoint-update.sh.j2').render(**host_vars)
        assert out.startswith('#!/bin/bash')

    def test_uses_ansible_user_paths(self, env, host_vars):
        out = env.get_template('wg-endpoint-update.sh.j2').render(**host_vars)
        assert f"/home/{host_vars['ansible_user']}/" in out
        assert '{{' not in out

    def test_multiple_ip_fallback_sources(self, env, host_vars):
        out = env.get_template('wg-endpoint-update.sh.j2').render(**host_vars)
        assert 'api.ipify.org' in out
        assert 'ifconfig.me' in out
        assert 'icanhazip.com' in out

    def test_wgdashboard_restart(self, env, host_vars):
        out = env.get_template('wg-endpoint-update.sh.j2').render(**host_vars)
        assert 'systemctl --user restart wgdashboard.service' in out

    def test_set_pipefail(self, env, host_vars):
        out = env.get_template('wg-endpoint-update.sh.j2').render(**host_vars)
        assert 'set -euo pipefail' in out

    def test_endpoint_sed_update(self, env, host_vars):
        out = env.get_template('wg-endpoint-update.sh.j2').render(**host_vars)
        assert 'Endpoint' in out
        assert 'sed' in out


# ---------------------------------------------------------------------------
# Homepage
# ---------------------------------------------------------------------------

class TestHomepageServices:
    def test_all_urls_use_domain(self, env, host_vars):
        out = env.get_template('homepage/services.yaml.j2').render(**host_vars)
        assert '{{' not in out
        # Every href should contain the domain
        hrefs = [l.strip() for l in out.splitlines() if 'href:' in l]
        assert len(hrefs) > 0
        for href in hrefs:
            assert host_vars['domain'] in href, f"Missing domain in: {href}"

    def test_pihole_entry(self, env, host_vars):
        out = env.get_template('homepage/services.yaml.j2').render(**host_vars)
        assert f"https://pihole.{host_vars['domain']}" in out

    def test_homeassistant_entry(self, env, host_vars):
        out = env.get_template('homepage/services.yaml.j2').render(**host_vars)
        assert f"https://homeassistant.{host_vars['domain']}" in out

    def test_container_names_match_quadlets(self, env, host_vars):
        out = env.get_template('homepage/services.yaml.j2').render(**host_vars)
        for name in ('pihole', 'nginx-proxy-manager', 'homeassistant', 'copyparty'):
            assert f'container: {name}' in out


class TestHomepageSettings:
    def test_renders_without_error(self, env, host_vars):
        out = env.get_template('homepage/settings.yaml.j2').render(**host_vars)
        assert out is not None

    def test_dark_theme(self, env, host_vars):
        out = env.get_template('homepage/settings.yaml.j2').render(**host_vars)
        assert 'theme: dark' in out
