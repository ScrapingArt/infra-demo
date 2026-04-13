"""
Unit tests for Podman-related templates.

Tests render each .j2 file with representative variables and assert
structural correctness. No host connection required.
"""


class TestRootlessStorage:
    def test_driver_overlay(self, env, host_vars):
        out = env.get_template('podman/storage.conf.j2').render(**host_vars)
        assert 'driver = "overlay"' in out

    def test_runroot_uses_uid(self, env, host_vars):
        out = env.get_template('podman/storage.conf.j2').render(**host_vars)
        assert host_vars['user_uid'] in out
        assert out.count(host_vars['user_uid']) >= 1

    def test_graphroot_uses_ansible_user(self, env, host_vars):
        out = env.get_template('podman/storage.conf.j2').render(**host_vars)
        assert f"/home/{host_vars['ansible_user']}/" in out

    def test_mount_program_fuse(self, env, host_vars):
        out = env.get_template('podman/storage.conf.j2').render(**host_vars)
        assert 'fuse-overlayfs' in out

    def test_runroot_not_graphroot(self, env, host_vars):
        out = env.get_template('podman/storage.conf.j2').render(**host_vars)
        lines = {l.split('=')[0].strip(): l.split('=', 1)[1].strip()
                 for l in out.splitlines() if '=' in l and not l.startswith('[') and not l.startswith('#')}
        assert lines.get('runroot') != lines.get('graphroot')


class TestRootfulStorage:
    def test_driver_overlay(self, env, host_vars):
        out = env.get_template('podman/rootful-storage.conf.j2').render(**host_vars)
        assert 'driver = "overlay"' in out

    def test_system_paths(self, env, host_vars):
        out = env.get_template('podman/rootful-storage.conf.j2').render(**host_vars)
        assert '/var/lib/containers/storage' in out
        assert '/run/containers/storage' in out

    def test_no_user_paths(self, env, host_vars):
        out = env.get_template('podman/rootful-storage.conf.j2').render(**host_vars)
        assert '/home/' not in out
        assert '/run/user/' not in out

    def test_fuse_overlayfs(self, env, host_vars):
        out = env.get_template('podman/rootful-storage.conf.j2').render(**host_vars)
        assert 'fuse-overlayfs' in out


class TestContainersConf:
    def test_cgroup_manager_systemd(self, env, host_vars):
        out = env.get_template('podman/containers.conf.j2').render(**host_vars)
        assert 'cgroup_manager = "systemd"' in out

    def test_runtime_default_crun(self, env, host_vars):
        out = env.get_template('podman/containers.conf.j2').render(**host_vars)
        assert 'runtime = "crun"' in out

    def test_runtime_override(self, env, host_vars):
        out = env.get_template('podman/containers.conf.j2').render(**{**host_vars, 'podman_container_runtime': 'runc'})
        assert 'runtime = "runc"' in out

    def test_events_logger_file(self, env, host_vars):
        out = env.get_template('podman/containers.conf.j2').render(**host_vars)
        assert 'events_logger = "file"' in out

    def test_cgroups_enabled(self, env, host_vars):
        out = env.get_template('podman/containers.conf.j2').render(**host_vars)
        assert 'cgroups = "enabled"' in out


class TestSocketOverride:
    def test_socket_section(self, env, host_vars):
        out = env.get_template('podman/podman-socket-override.conf.j2').render(**host_vars)
        assert '[Socket]' in out

    def test_socket_mode_0666(self, env, host_vars):
        out = env.get_template('podman/podman-socket-override.conf.j2').render(**host_vars)
        assert 'SocketMode=0666' in out


class TestSysctlService:
    def test_unit_section(self, env, host_vars):
        out = env.get_template('sysctl-apply.service.j2').render(**host_vars)
        assert '[Unit]' in out

    def test_type_oneshot(self, env, host_vars):
        out = env.get_template('sysctl-apply.service.j2').render(**host_vars)
        assert 'Type=oneshot' in out

    def test_exec_sysctl(self, env, host_vars):
        out = env.get_template('sysctl-apply.service.j2').render(**host_vars)
        assert 'sysctl -p /etc/sysctl.conf' in out

    def test_before_network(self, env, host_vars):
        out = env.get_template('sysctl-apply.service.j2').render(**host_vars)
        assert 'Before=network-pre.target' in out

    def test_remain_after_exit(self, env, host_vars):
        out = env.get_template('sysctl-apply.service.j2').render(**host_vars)
        assert 'RemainAfterExit=yes' in out
