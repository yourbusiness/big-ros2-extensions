from pathlib import Path

from big_ros2_core.robot_profile import load_robot_profile

PROFILE = Path(__file__).resolve().parents[1] / 'config' / 'go2_sim.yaml'


def test_go2_sim_profile_loads_through_the_framework_schema():
    profile = load_robot_profile(PROFILE)
    assert profile.name == 'go2_sim'
    assert profile.mode == 'sim'
    assert profile.use_sim_time is True
    assert profile.runtime.adapter == 'go2_sim'
    assert profile.runtime.providers.capture == 'camera_topic'
    assert profile.runtime.providers.measurements == 'synthetic'
    assert profile.runtime.providers.battery == 'scripted'
    assert profile.runtime.providers.charging == 'timed'


def test_go2_sim_topics_match_the_migrated_gazebo_bridge():
    profile = load_robot_profile(PROFILE)
    assert profile.frames.map == 'map'
    assert profile.frames.odom == 'odom'
    assert profile.frames.base == 'base_footprint'
    assert profile.frames.scan == 'base_scan'
    assert profile.frames.camera == 'front_camera'
    assert profile.topics.scan == '/scan'
    assert profile.topics.odom == '/odom'
    assert profile.topics.joints == '/joint_states'
    assert profile.topics.camera == '/front_camera/image_raw'
    assert profile.topics.clock == '/clock'
    assert profile.topics.cmd_vel == '/cmd_vel'
    assert profile.topics.cmd_vel_type == 'Twist'
    assert profile.topics.battery == ''


def test_go2_sim_declares_preflight_and_navigation_contract():
    profile = load_robot_profile(PROFILE)
    assert profile.sensors.require_clock is True
    assert profile.sensors.scan_expected_points == 360
    assert profile.sensors.joints_expected_count == 12
    assert profile.sensors.camera_encoding == 'rgb8'
    assert profile.lidar.range_min == 0.15
    assert profile.lidar.range_max == 25.0
    assert profile.nav2.distro == 'jazzy'
    assert profile.nav2.lifecycle_nodes == (
        'map_server', 'amcl', 'controller_server', 'smoother_server',
        'planner_server', 'route_server', 'behavior_server',
        'velocity_smoother', 'collision_monitor', 'bt_navigator',
        'waypoint_follower', 'docking_server',
    )
    assert profile.capabilities.mapping is True
    assert profile.capabilities.navigation is True
    assert profile.capabilities.patrol is True
    assert profile.capabilities.safety is False
