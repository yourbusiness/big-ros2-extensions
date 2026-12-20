import importlib.metadata

from big_ros2_core.adapters import RobotAdapterSpec, resolve_adapter
from big_ros2_go2_adapter.adapter import describe


def test_describe_returns_pure_simulation_adapter_contract():
    spec = describe()
    assert isinstance(spec, RobotAdapterSpec)
    assert spec.id == 'go2_sim'
    assert spec.mode == 'sim'
    assert spec.launch_package == 'big_ros2_go2_adapter'
    assert spec.launch_file == 'sim.launch.py'
    assert spec.supports_world is True and spec.supports_headless is True
    assert spec.standard_args == ('use_sim_time', 'x_pose', 'y_pose', 'z_pose', 'yaw')


def test_installed_entry_point_resolves_only_go2_adapter():
    points = importlib.metadata.entry_points()
    selected = points.select(group='big_ros2.robot_adapters', name='go2_sim')
    assert len(selected) == 1
    assert resolve_adapter('go2_sim') == describe()
