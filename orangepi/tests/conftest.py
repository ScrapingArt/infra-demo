import os
import pytest
from jinja2 import Environment, FileSystemLoader

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), '..', 'templates')


@pytest.fixture
def env():
    return Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        keep_trailing_newline=True,
    )


@pytest.fixture
def host_vars():
    """Minimal variable set mirroring production defaults.

    Keep in sync with orangepi/secrets.yml.template and group_vars.
    These are safe dummy values — no real credentials.
    """
    return {
        # Host identity
        'ansible_user': 'orangepi',
        'user_uid': '1000',
        'domain': 'example.com',
        # Networks
        'container_subnet': '10.89.10',
        # WireGuard
        'wg_public_ip': '1.2.3.4',
        # Cloudflare
        'cloudflared_token': 'test-token-dummy',
        # MQTT
        'mqtt_user': 'test_user',
        'mqtt_pass': 'test_pass',
        # CopyParty
        'copyparty_pass': 'test_copyparty_pass',
        'user_pass': 'test_user_pass',
        # Vaultwarden
        'vaultwarden_admin_token': 'test-admin-token-dummy',
        # workout-cool
        'workout_cool_db_user': 'workout_cool',
        'workout_cool_db_password': 'test-db-pass',
        'workout_cool_db_name': 'workout_cool',
        'workout_cool_better_auth_secret': 'test-auth-secret-32chars-minimum',
        'workout_cool_next_public_app_url': 'https://workout.example.com',
        'workout_cool_google_client_id': '',
        'workout_cool_google_client_secret': '',
    }
