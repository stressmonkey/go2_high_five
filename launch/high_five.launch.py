"""Launch file for the GO2 high five action server."""

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration

from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    """Generate the launch description for the simulation or real robot use."""
    config = os.path.join(
        get_package_share_directory('go2_high_five'),
        'config',
        'go2_params.yaml'
    )

    use_sim = LaunchConfiguration('use_sim')

    sim_node = Node(
        package='go2_high_five',
        executable='high_five_server.py',
        name='high_five_server',
        parameters=[config],
        output='screen',
        condition=IfCondition(use_sim),
    )

    real_node = Node(
        package='go2_high_five',
        executable='high_five_server.py',
        name='high_five_server',
        parameters=[config],
        output='screen',
        remappings=[
            ('/robot1/joint_states', '/joint_states'),
            # Not applicable, the SDK does not expose
            # any topics for joint commands
            # ('/robot1/joint_group_controller/commands',
            # '/go2/joint_command'),
        ],
        condition=UnlessCondition(use_sim),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim',
            default_value='true',
            description='Use simulator topics when true; '
            'remap real robot topics when false'
        ),
        sim_node,
        real_node,
    ])
