"""
Unit tests for Podman Quadlet container and network templates.

Each container test validates:
  - Correct image reference
  - Required port bindings
  - Volume mounts use the right paths/flags
  - Network assignment
  - Critical environment variables and capabilities

Network tests validate subnet/gateway correctness.
"""


# ---------------------------------------------------------------------------
# Networks
# ---------------------------------------------------------------------------

class TestInfraNetwork:
    def test_subnet(self, env, host_vars):
        out = env.get_template('quadlets/infra.network.j2').render(**host_vars)
        assert 'Subnet=10.101.10.0/24' in out

    def test_gateway(self, env, host_vars):
        out = env.get_template('quadlets/infra.network.j2').render(**host_vars)
        assert 'Gateway=10.101.10.1' in out

    def test_ipv6_enabled(self, env, host_vars):
        out = env.get_template('quadlets/infra.network.j2').render(**host_vars)
        assert 'IPv6=true' in out


class TestProxyNetwork:
    def test_subnet(self, env, host_vars):
        out = env.get_template('quadlets/proxy.network.j2').render(**host_vars)
        assert 'Subnet=10.101.2.0/24' in out

    def test_gateway(self, env, host_vars):
        out = env.get_template('quadlets/proxy.network.j2').render(**host_vars)
        assert 'Gateway=10.101.2.1' in out

    def test_ipv6_enabled(self, env, host_vars):
        out = env.get_template('quadlets/proxy.network.j2').render(**host_vars)
        assert 'IPv6=true' in out

    def test_subnets_differ(self, env, host_vars):
        infra = env.get_template('quadlets/infra.network.j2').render(**host_vars)
        proxy = env.get_template('quadlets/proxy.network.j2').render(**host_vars)
        assert '10.101.10.0/24' not in proxy
        assert '10.101.2.0/24' not in infra


# ---------------------------------------------------------------------------
# Containers
# ---------------------------------------------------------------------------

class TestPiholeContainer:
    def test_image(self, env, host_vars):
        out = env.get_template('quadlets/pihole.container.j2').render(**host_vars)
        assert 'pihole/pihole' in out

    def test_dns_ports(self, env, host_vars):
        out = env.get_template('quadlets/pihole.container.j2').render(**host_vars)
        assert 'PublishPort=53:53/tcp' in out
        assert 'PublishPort=53:53/udp' in out

    def test_web_port_remapped(self, env, host_vars):
        out = env.get_template('quadlets/pihole.container.j2').render(**host_vars)
        # Web UI must not bind on 80 (conflicts with NPM)
        assert 'PublishPort=8080:80' in out
        assert 'PublishPort=80:80' not in out

    def test_static_ip_on_infra_network(self, env, host_vars):
        out = env.get_template('quadlets/pihole.container.j2').render(**host_vars)
        assert 'Network=infra.network' in out
        assert 'IP=10.101.10.2' in out

    def test_net_admin_capability(self, env, host_vars):
        out = env.get_template('quadlets/pihole.container.j2').render(**host_vars)
        assert 'AddCapability=NET_ADMIN' in out

    def test_volume_mounts(self, env, host_vars):
        out = env.get_template('quadlets/pihole.container.j2').render(**host_vars)
        assert '/etc/pihole' in out
        assert '/etc/dnsmasq.d' in out


class TestNginxProxyManagerContainer:
    def test_image(self, env, host_vars):
        out = env.get_template('quadlets/nginx-proxy-manager.container.j2').render(**host_vars)
        assert 'jc21/nginx-proxy-manager' in out

    def test_http_https_ports(self, env, host_vars):
        out = env.get_template('quadlets/nginx-proxy-manager.container.j2').render(**host_vars)
        assert 'PublishPort=80:80' in out
        assert 'PublishPort=443:443' in out

    def test_admin_port(self, env, host_vars):
        out = env.get_template('quadlets/nginx-proxy-manager.container.j2').render(**host_vars)
        assert 'PublishPort=81:81' in out

    def test_dual_network(self, env, host_vars):
        out = env.get_template('quadlets/nginx-proxy-manager.container.j2').render(**host_vars)
        assert 'systemd-proxy:ip=10.101.2.2' in out
        assert 'systemd-infra:ip=10.101.10.4' in out

    def test_certbot_volume_readonly(self, env, host_vars):
        out = env.get_template('quadlets/nginx-proxy-manager.container.j2').render(**host_vars)
        assert ':ro' in out
        assert 'certbot' in out


class TestHomeAssistantContainer:
    def test_image(self, env, host_vars):
        out = env.get_template('quadlets/homeassistant.container.j2').render(**host_vars)
        assert 'home-assistant/home-assistant' in out

    def test_web_port(self, env, host_vars):
        out = env.get_template('quadlets/homeassistant.container.j2').render(**host_vars)
        assert 'PublishPort=8123' in out

    def test_dual_network(self, env, host_vars):
        out = env.get_template('quadlets/homeassistant.container.j2').render(**host_vars)
        assert 'systemd-infra:ip=10.101.10.6' in out
        assert 'systemd-proxy:ip=10.101.2.3' in out

    def test_uid_env_var(self, env, host_vars):
        out = env.get_template('quadlets/homeassistant.container.j2').render(**host_vars)
        assert f"PUID={host_vars['user_uid']}" in out

    def test_config_volume(self, env, host_vars):
        out = env.get_template('quadlets/homeassistant.container.j2').render(**host_vars)
        assert '/config:Z' in out


class TestMosquittoContainer:
    def test_image(self, env, host_vars):
        out = env.get_template('quadlets/mosquitto.container.j2').render(**host_vars)
        assert 'eclipse-mosquitto' in out

    def test_mqtt_port(self, env, host_vars):
        out = env.get_template('quadlets/mosquitto.container.j2').render(**host_vars)
        assert 'PublishPort=1883:1883' in out

    def test_websocket_port(self, env, host_vars):
        out = env.get_template('quadlets/mosquitto.container.j2').render(**host_vars)
        assert 'PublishPort=9001:9001' in out

    def test_dual_network(self, env, host_vars):
        out = env.get_template('quadlets/mosquitto.container.j2').render(**host_vars)
        assert 'systemd-infra:ip=10.101.10.5' in out
        assert 'systemd-proxy:ip=10.101.2.4' in out

    def test_volumes_use_ansible_user(self, env, host_vars):
        out = env.get_template('quadlets/mosquitto.container.j2').render(**host_vars)
        assert f"/home/{host_vars['ansible_user']}/mosquitto/" in out

    def test_three_volume_mounts(self, env, host_vars):
        out = env.get_template('quadlets/mosquitto.container.j2').render(**host_vars)
        assert out.count('Volume=') == 3  # config, data, log


class TestWgdashboardContainer:
    def test_image(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert 'donaldzou/wgdashboard' in out

    def test_dashboard_port(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert 'PublishPort=10086:10086' in out

    def test_wireguard_port(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert 'PublishPort=51820:51820/udp' in out

    def test_rpi_forwarding_ports(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert 'PublishPort=8123:8123' in out
        assert 'PublishPort=10087:10087' in out

    def test_static_ip_and_dns(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert 'IP=10.101.10.3' in out
        assert 'DNS=10.101.10.2' in out

    def test_net_admin_capability(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert 'AddCapability=NET_ADMIN' in out

    def test_tun_device(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert 'AddDevice=/dev/net/tun' in out

    def test_public_ip_in_env(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert host_vars['wg_public_ip'] in out

    def test_volumes_use_ansible_user(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert f"/home/{host_vars['ansible_user']}/wireguard/" in out

    def test_socat_forwarding_to_rpi(self, env, host_vars):
        out = env.get_template('quadlets/wgdashboard.container.j2').render(**host_vars)
        assert 'socat' in out
        assert '10.55.55.20' in out


class TestCloudflaredContainer:
    def test_image(self, env, host_vars):
        out = env.get_template('quadlets/cloudflared.container.j2').render(**host_vars)
        assert 'cloudflare/cloudflared' in out

    def test_host_network(self, env, host_vars):
        out = env.get_template('quadlets/cloudflared.container.j2').render(**host_vars)
        assert '--network=host' in out

    def test_token_interpolated(self, env, host_vars):
        out = env.get_template('quadlets/cloudflared.container.j2').render(**host_vars)
        assert host_vars['cloudflared_token'] in out
        assert '{{' not in out  # no unrendered variables

    def test_no_autoupdate_flag(self, env, host_vars):
        out = env.get_template('quadlets/cloudflared.container.j2').render(**host_vars)
        assert '--no-autoupdate' in out


class TestZigbee2mqttContainer:
    def test_image(self, env, host_vars):
        out = env.get_template('quadlets/zigbee2mqtt.container.j2').render(**host_vars)
        assert 'koenkk/zigbee2mqtt' in out

    def test_usb_device(self, env, host_vars):
        # Z2M uses the Sonoff Zigbee USB Dongle Plus V2 directly.
        # Serial access via multiprotocol/zigbeed was decommissioned.
        out = env.get_template('quadlets/zigbee2mqtt.container.j2').render(**host_vars)
        assert 'AddDevice=/dev/serial/by-id/' in out
        assert '/dev/ttyUSB0' in out

    def test_proxy_network(self, env, host_vars):
        out = env.get_template('quadlets/zigbee2mqtt.container.j2').render(**host_vars)
        assert 'Network=proxy.network' in out
        assert 'IP=10.101.2.5' in out

    def test_web_port(self, env, host_vars):
        out = env.get_template('quadlets/zigbee2mqtt.container.j2').render(**host_vars)
        assert 'PublishPort=8080' in out


class TestVaultwardenContainer:
    def test_image(self, env, host_vars):
        out = env.get_template('quadlets/vaultwarden.container.j2').render(**host_vars)
        assert 'vaultwarden/server' in out

    def test_proxy_network_and_ip(self, env, host_vars):
        out = env.get_template('quadlets/vaultwarden.container.j2').render(**host_vars)
        assert 'Network=proxy.network' in out
        assert 'IP=10.101.2.15' in out

    def test_data_volume(self, env, host_vars):
        out = env.get_template('quadlets/vaultwarden.container.j2').render(**host_vars)
        assert '/data:Z' in out

    def test_admin_token_interpolated(self, env, host_vars):
        out = env.get_template('quadlets/vaultwarden.container.j2').render(**host_vars)
        assert host_vars['vaultwarden_admin_token'] in out
        assert '{{' not in out

    def test_websocket_enabled(self, env, host_vars):
        out = env.get_template('quadlets/vaultwarden.container.j2').render(**host_vars)
        assert 'WEBSOCKET_ENABLED=true' in out

    def test_signups_disabled(self, env, host_vars):
        out = env.get_template('quadlets/vaultwarden.container.j2').render(**host_vars)
        assert 'SIGNUPS_ALLOWED=false' in out

    def test_autoupdate(self, env, host_vars):
        out = env.get_template('quadlets/vaultwarden.container.j2').render(**host_vars)
        assert 'AutoUpdate=registry' in out

    def test_restart_policy(self, env, host_vars):
        out = env.get_template('quadlets/vaultwarden.container.j2').render(**host_vars)
        assert 'Restart=on-failure' in out
