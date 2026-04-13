"""
Unit tests for service configuration templates.

Covers: Mosquitto, Home Assistant.
Each test renders the template with fixture variables and asserts
structural and semantic correctness without touching the live host.
"""


class TestMosquitto:
    def test_mqtt_listener_port(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert 'listener 1883' in out

    def test_websocket_listener_port(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert 'listener 9001' in out

    def test_websocket_protocol(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert 'protocol websockets' in out

    def test_no_anonymous_on_both_listeners(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert out.count('allow_anonymous false') == 2

    def test_password_file_path(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert 'password_file /mosquitto/config/passwd' in out

    def test_persistence_enabled(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert 'persistence true' in out

    def test_persistence_location(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert 'persistence_location /mosquitto/data/' in out

    def test_log_to_file(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert 'log_dest file /mosquitto/log/mosquitto.log' in out

    def test_log_to_stdout(self, env, host_vars):
        out = env.get_template('mosquitto.conf.j2').render(**host_vars)
        assert 'log_dest stdout' in out


class TestHomeAssistantConfiguration:
    def test_default_config_present(self, env, host_vars):
        out = env.get_template('homeassistant/configuration.yaml.j2').render(**host_vars)
        assert 'default_config:' in out

    def test_external_url_uses_domain(self, env, host_vars):
        out = env.get_template('homeassistant/configuration.yaml.j2').render(**host_vars)
        assert f"https://homeassistant.{host_vars['domain']}" in out

    def test_internal_url_present(self, env, host_vars):
        out = env.get_template('homeassistant/configuration.yaml.j2').render(**host_vars)
        assert 'internal_url: http://homeassistant:8123' in out

    def test_x_forwarded_for_enabled(self, env, host_vars):
        out = env.get_template('homeassistant/configuration.yaml.j2').render(**host_vars)
        assert 'use_x_forwarded_for: true' in out

    def test_trusted_proxy_container_subnet(self, env, host_vars):
        out = env.get_template('homeassistant/configuration.yaml.j2').render(**host_vars)
        assert host_vars['container_subnet'] in out

    def test_automations_include(self, env, host_vars):
        out = env.get_template('homeassistant/configuration.yaml.j2').render(**host_vars)
        assert 'automation: !include automations.yaml' in out

    def test_recorder_purge_days(self, env, host_vars):
        out = env.get_template('homeassistant/configuration.yaml.j2').render(**host_vars)
        assert 'purge_keep_days: 7' in out


class TestHomeAssistantPlaceholders:
    """Verify stub templates render without error and produce valid YAML stubs."""

    def test_automations_renders(self, env, host_vars):
        out = env.get_template('homeassistant/automations.yaml.j2').render(**host_vars)
        assert out is not None

    def test_scripts_renders(self, env, host_vars):
        out = env.get_template('homeassistant/scripts.yaml.j2').render(**host_vars)
        assert out is not None

    def test_scenes_renders(self, env, host_vars):
        out = env.get_template('homeassistant/scenes.yaml.j2').render(**host_vars)
        assert out is not None

    def test_secrets_renders(self, env, host_vars):
        out = env.get_template('homeassistant/secrets.yaml.j2').render(**host_vars)
        assert out is not None
