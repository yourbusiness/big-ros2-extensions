import importlib.util
import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchContext
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument
from launch.utilities import normalize_to_list_of_substitutions

PKG = Path(__file__).resolve().parents[1]
LAUNCH = PKG / 'launch' / 'sim.launch.py'


def load_launch():
    spec = importlib.util.spec_from_file_location('go2_sim_launch_contract', LAUNCH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def declared_defaults():
    description = load_launch().generate_launch_description()
    context = LaunchContext()
    return {
        action.name: ''.join(
            item.perform(context)
            for item in normalize_to_list_of_substitutions(action.default_value)
        )
        for action in description.entities
        if isinstance(action, DeclareLaunchArgument)
    }


def test_generic_launch_defaults_do_not_choose_a_site_or_spawn_pose():
    defaults = declared_defaults()
    assert defaults == {
        'world': '',
        'headless': 'true',
        'use_sim_time': 'true',
        'x_pose': '0.0',
        'y_pose': '0.0',
        'z_pose': '0.0',
        'yaw': '0.0',
    }


def test_gazebo_resource_path_is_the_adapter_share_parent(monkeypatch):
    description = load_launch().generate_launch_description()
    actions = [
        action for action in description.entities
        if isinstance(action, AppendEnvironmentVariable)
    ]
    assert len(actions) == 1
    monkeypatch.delenv('GZ_SIM_RESOURCE_PATH', raising=False)
    actions[0].execute(LaunchContext())
    expected = Path(get_package_share_directory('big_ros2_go2_adapter')).parent
    assert Path(os.environ['GZ_SIM_RESOURCE_PATH']) == expected


def test_adapter_launch_does_not_load_dock_or_a_concrete_site():
    source = LAUNCH.read_text(encoding='utf-8')
    assert 'load_dock_pose' not in source
    assert 'dock.yaml' not in source
    assert 'go2_factory_20x15' not in source
