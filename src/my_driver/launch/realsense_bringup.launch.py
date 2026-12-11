"""D435i using the image's RealSense ROS wrapper."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    share = get_package_share_directory('my_driver')
    realsense_share = get_package_share_directory('realsense2_camera')
    return LaunchDescription([
        DeclareLaunchArgument('log_level', default_value='info'),
        DeclareLaunchArgument('camera_namespace', default_value='/'),
        DeclareLaunchArgument(
            'config_file', default_value=os.path.join(share, 'config', 'realsense.yaml')),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(realsense_share, 'launch', 'rs_launch.py')),
            launch_arguments={
                'camera_namespace': LaunchConfiguration('camera_namespace'),
                'config_file': LaunchConfiguration('config_file'),
                'log_level': LaunchConfiguration('log_level'),
            }.items()),
    ])
