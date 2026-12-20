"""Go2 Gazebo simulation layer: world, model, bridge, and gait animation.

The framework bringup supplies the site-specific world and spawn pose. This
adapter owns only robot-specific simulation behavior.
"""
import os
import sys
import tempfile

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    ExecuteProcess,
    OpaqueFunction,
    RegisterEventHandler,
    SetLaunchConfiguration,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit, OnShutdown
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node

# go2_bridge.yaml and the Gazebo topic names depend on this model name.
MODEL_NAME = 'go2'


def generate_launch_description():
    pkg_dir = get_package_share_directory('big_ros2_go2_adapter')
    resource_path = os.path.dirname(pkg_dir)

    world = LaunchConfiguration('world')
    headless = LaunchConfiguration('headless')
    use_sim_time = LaunchConfiguration('use_sim_time')

    # Both robot_state_publisher and ros_gz_sim use this identical description.
    robot_description = Command(
        [sys.executable, ' -m big_ros2_go2_adapter.stand_pose --xacro ',
         os.path.join(pkg_dir, 'description', 'go2_mapping.urdf.xacro')])

    # Gazebo consumes expanded SDF, while sites may provide an xacro world.
    world_sdf = LaunchConfiguration('world_sdf')
    expand_world = ExecuteProcess(
        cmd=['xacro', '-o', world_sdf, ['headless:=', headless], world])

    gz_server = ExecuteProcess(
        cmd=['gz', 'sim', '-r', '-s', '-v', '3', world_sdf],
        name='gz_server',
        output='screen',
    )
    gz_gui = ExecuteProcess(
        cmd=['gz', 'sim', '-g', '-v', '3'],
        name='gz_gui',
        output='screen',
        condition=IfCondition(
            PythonExpression(["'", headless, "'.lower() != 'true'"])),
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_description': robot_description,
        }],
    )
    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=[
            '-topic', 'robot_description',
            '-name', MODEL_NAME,
            '-allow_renaming', 'false',
            '-x', LaunchConfiguration('x_pose'),
            '-y', LaunchConfiguration('y_pose'),
            '-z', LaunchConfiguration('z_pose'),
            '-Y', LaunchConfiguration('yaw'),
        ],
    )
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='go2_bridge',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'config_file': os.path.join(pkg_dir, 'config', 'go2_bridge.yaml'),
        }],
    )
    gait_anim = ExecuteProcess(
        cmd=[sys.executable, '-m', 'big_ros2_go2_adapter.gait_anim'],
        name='go2_gait_anim',
        output='screen',
    )
    set_resource_path = AppendEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH', resource_path)

    start_after_world = RegisterEventHandler(OnProcessExit(
        target_action=expand_world,
        on_exit=[
            robot_state_publisher,
            bridge,
            gait_anim,
            spawn,
            gz_server,
            gz_gui,
        ],
    ))

    def make_temp_sdf(context):
        fd, path = tempfile.mkstemp(prefix='big_ros2_go2_', suffix='.sdf')
        os.close(fd)
        return [SetLaunchConfiguration('world_sdf', path)]

    def remove_temp_sdf(context):
        path = world_sdf.perform(context)
        if path and os.path.exists(path):
            os.remove(path)
        return []

    return LaunchDescription([
        DeclareLaunchArgument(
            'world', default_value='',
            description='Site world xacro path; framework bringup must supply it'),
        DeclareLaunchArgument(
            'headless', default_value='true',
            description='Disable the Gazebo GUI and site SceneBroadcaster'),
        DeclareLaunchArgument(
            'use_sim_time', default_value='true',
            description='Use the bridged Gazebo /clock'),
        DeclareLaunchArgument(
            'x_pose', default_value='0.0', description='Spawn x in world coordinates'),
        DeclareLaunchArgument(
            'y_pose', default_value='0.0', description='Spawn y in world coordinates'),
        DeclareLaunchArgument(
            'z_pose', default_value='0.0', description='Spawn base_footprint height'),
        DeclareLaunchArgument(
            'yaw', default_value='0.0', description='Spawn yaw in radians'),
        set_resource_path,
        OpaqueFunction(function=make_temp_sdf),
        expand_world,
        RegisterEventHandler(OnShutdown(
            on_shutdown=[OpaqueFunction(function=remove_temp_sdf)])),
        start_after_world,
    ])
