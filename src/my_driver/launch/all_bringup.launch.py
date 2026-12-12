"""Start the MID-360S, D435i and Foxglove Bridge together on the Jetson."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import (
    FrontendLaunchDescriptionSource,
    PythonLaunchDescriptionSource,
)
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def _include(switch, source, **arguments):
    # Both sensor launches declare config_file. Keep each include's settings local.
    return GroupAction(
        scoped=True,
        condition=IfCondition(LaunchConfiguration(switch)),
        actions=[IncludeLaunchDescription(source, launch_arguments=arguments.items())],
    )


def generate_launch_description():
    share = get_package_share_directory('my_driver')
    lidar = PythonLaunchDescriptionSource(
        os.path.join(share, 'launch', 'mid360S_bringup.launch.py'))
    camera = PythonLaunchDescriptionSource(
        os.path.join(share, 'launch', 'realsense_bringup.launch.py'))
    bridge = FrontendLaunchDescriptionSource(PathJoinSubstitution([
        FindPackageShare('foxglove_bridge'), 'launch', 'foxglove_bridge_launch.xml']))

    return LaunchDescription([
        DeclareLaunchArgument('use_lidar', default_value='true'),
        DeclareLaunchArgument('use_camera', default_value='true'),
        DeclareLaunchArgument('use_foxglove', default_value='true'),
        DeclareLaunchArgument('use_rviz', default_value='false'),
        DeclareLaunchArgument('xfer_format', default_value='0', choices=['0', '1']),
        DeclareLaunchArgument(
            'lidar_config_file',
            default_value=os.path.join(share, 'config', 'MID360S_config_148.json')),
        DeclareLaunchArgument(
            'camera_config_file',
            default_value=os.path.join(share, 'config', 'realsense.yaml')),
        DeclareLaunchArgument('foxglove_address', default_value='0.0.0.0'),
        DeclareLaunchArgument('foxglove_port', default_value='8765'),
        DeclareLaunchArgument(
            'foxglove_backlog', default_value='8',
            description='Maximum queued messages per client for live viewing.'),
        _include(
            'use_lidar', lidar,
            config_file=LaunchConfiguration('lidar_config_file'),
            xfer_format=LaunchConfiguration('xfer_format'),
            use_rviz=LaunchConfiguration('use_rviz')),
        _include(
            'use_camera', camera,
            config_file=LaunchConfiguration('camera_config_file')),
        _include(
            'use_foxglove', bridge,
            address=LaunchConfiguration('foxglove_address'),
            port=LaunchConfiguration('foxglove_port'),
            message_backlog_size=LaunchConfiguration('foxglove_backlog'),
            capabilities='[connectionGraph,assets]'),
    ])
