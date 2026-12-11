"""MID360S: publish directly with the official Livox driver."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory('my_driver')
    return LaunchDescription([
        DeclareLaunchArgument('use_rviz', default_value='false'),
        DeclareLaunchArgument(
            'config_file',
            default_value=os.path.join(share, 'config', 'MID360S_config_148.json')),
        DeclareLaunchArgument(
            'xfer_format', default_value='0', choices=['0', '1'],
            description='0: PointCloud2; 1: Livox CustomMsg (for compatible SLAM)'),
        Node(
            package='livox_ros_driver2',
            executable='livox_ros_driver2_node',
            name='livox_lidar_publisher',
            output='screen',
            parameters=[{
                'xfer_format': ParameterValue(LaunchConfiguration('xfer_format'), value_type=int),
                'multi_topic': 0,
                'data_src': 0,
                'publish_freq': 10.0,
                'output_data_type': 0,
                'frame_id': 'livox_frame',
                'lvx_file_path': '/tmp/livox_test.lvx',
                'user_config_path': LaunchConfiguration('config_file'),
                'cmdline_input_bd_code': 'livox0000000001',
            }]),
        Node(
            package='rviz2', executable='rviz2', output='screen',
            arguments=['-d', os.path.join(share, 'config', 'display_point_cloud_ROS2.rviz')],
            condition=IfCondition(LaunchConfiguration('use_rviz'))),
    ])
