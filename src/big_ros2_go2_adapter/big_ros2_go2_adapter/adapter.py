from big_ros2_core.adapters import RobotAdapterSpec


def describe():
    return RobotAdapterSpec(
        id='go2_sim',
        mode='sim',
        launch_package='big_ros2_go2_adapter',
        launch_file='sim.launch.py',
        supports_world=True,
        supports_headless=True,
    )
