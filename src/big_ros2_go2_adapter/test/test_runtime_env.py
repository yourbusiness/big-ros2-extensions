import os
import shutil
import subprocess
from pathlib import Path

import pytest

RUNTIME_SOURCE = Path(__file__).resolve().parents[1] / 'config' / 'runtime.env'
SHELLS = [
    ('bash', shutil.which('bash')),
    ('zsh', shutil.which('zsh')),
]


def make_workspace(tmp_path, layout, shell):
    framework = tmp_path / 'framework'
    extension = tmp_path / 'extension'
    for root, name in ((framework, 'framework'), (extension, 'extension')):
        install = root / 'install'
        install.mkdir(parents=True)
        script = f"printf '%s\\n' {name} >> \"$RUNTIME_TEST_LOG\"\n"
        (install / f'setup.{shell}').write_text(script, encoding='utf-8')
    if layout == 'source':
        config = extension / 'src' / 'big_ros2_go2_adapter' / 'config'
    else:
        config = (extension / 'install' / 'big_ros2_go2_adapter' / 'share'
                  / 'big_ros2_go2_adapter' / 'config')
    config.mkdir(parents=True)
    runtime = config / 'runtime.env'
    shutil.copy2(RUNTIME_SOURCE, runtime)
    ros_setup = tmp_path / f'ros-setup.{shell}'
    ros_setup.write_text(
        "printf '%s\\n' ros >> \"$RUNTIME_TEST_LOG\"\n", encoding='utf-8')
    return framework, extension, runtime, ros_setup


def run_runtime(tmp_path, layout, shell_name, shell_path, extra='', initial=''):
    framework, extension, runtime, ros_setup = make_workspace(
        tmp_path, layout, shell_name)
    log = tmp_path / 'source-order.log'
    command = (
        initial
        + f'source "$RUNTIME_FILE"\n'
        'printf "domain=%s rmw=%s partition=%s ext=%s\\n" '
        '"$ROS_DOMAIN_ID" "$RMW_IMPLEMENTATION" "$GZ_PARTITION" "$BIG_ROS2_EXT_WS"\n'
        + extra
    )
    if shell_name == 'bash':
        argv = [shell_path, '--noprofile', '--norc', '-c', command]
    else:
        argv = [shell_path, '-f', '-c', command]
    env = {
        'PATH': os.environ['PATH'],
        'RUNTIME_FILE': str(runtime),
        'RUNTIME_TEST_LOG': str(log),
        'BIG_ROS2_WS_ROOT': str(framework),
        f'ROS_SETUP_{shell_name.upper()}': str(ros_setup),
        'ROS_DOMAIN_ID_OVERRIDE': '91',
        'RMW_IMPLEMENTATION': 'rmw_fastrtps_cpp',
        'GZ_PARTITION_OVERRIDE': 'go2_test_partition',
    }
    result = subprocess.run(argv, env=env, capture_output=True, text=True)
    return result, log, framework, extension


@pytest.mark.parametrize(('shell_name', 'shell_path'), SHELLS)
@pytest.mark.parametrize('layout', ['source', 'install'])
def test_runtime_sources_ros_framework_then_extension_in_both_layouts_and_shells(
        tmp_path, shell_name, shell_path, layout):
    result, log, _, extension = run_runtime(tmp_path, layout, shell_name, shell_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert log.read_text(encoding='utf-8').splitlines() == [
        'ros', 'framework', 'extension']
    assert 'domain=91 rmw=rmw_fastrtps_cpp partition=go2_test_partition' in result.stdout
    assert f'ext={extension}' in result.stdout


@pytest.mark.parametrize(('shell_name', 'shell_path'), SHELLS)
def test_runtime_preserves_enabled_nounset(tmp_path, shell_name, shell_path):
    check_nounset = "case $- in *u*) ;; *) exit 91 ;; esac\n"
    result, _, _, _ = run_runtime(
        tmp_path, 'source', shell_name, shell_path,
        extra=check_nounset, initial='set -u\n')
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(('shell_name', 'shell_path'), SHELLS)
def test_runtime_preserves_disabled_nounset(tmp_path, shell_name, shell_path):
    check_nounset = "case $- in *u*) exit 92 ;; *) ;; esac\n"
    result, _, _, _ = run_runtime(
        tmp_path, 'install', shell_name, shell_path,
        extra=check_nounset)
    assert result.returncode == 0, result.stdout + result.stderr


def test_runtime_reports_missing_framework_install(tmp_path):
    framework, extension, runtime, ros_setup = make_workspace(
        tmp_path, 'source', 'bash')
    (framework / 'install/setup.bash').unlink()
    env = {
        'PATH': os.environ['PATH'],
        'BIG_ROS2_WS_ROOT': str(framework),
        'ROS_SETUP_BASH': str(ros_setup),
        'RUNTIME_TEST_LOG': str(tmp_path / 'source-order.log'),
    }
    result = subprocess.run(
        [shutil.which('bash'), '--noprofile', '--norc', '-c',
         'source "$1"', 'runtime-test', str(runtime)],
        env=env, capture_output=True, text=True)
    assert result.returncode != 0
    assert str(framework / 'install') in result.stderr


def test_runtime_reports_missing_extension_install(tmp_path):
    framework, extension, runtime, ros_setup = make_workspace(
        tmp_path, 'install', 'bash')
    (extension / 'install/setup.bash').unlink()
    env = {
        'PATH': os.environ['PATH'],
        'BIG_ROS2_WS_ROOT': str(framework),
        'ROS_SETUP_BASH': str(ros_setup),
        'RUNTIME_TEST_LOG': str(tmp_path / 'source-order.log'),
    }
    result = subprocess.run(
        [shutil.which('bash'), '--noprofile', '--norc', '-c',
         'source "$1"', 'runtime-test', str(runtime)],
        env=env, capture_output=True, text=True)
    assert result.returncode != 0
    assert str(extension / 'install') in result.stderr
