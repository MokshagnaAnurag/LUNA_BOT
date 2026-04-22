#!/usr/bin/env python3

from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='lunabot_patrol',
            executable='patrol_controller',
            name='patrol_controller',
            output='screen',
            parameters=[{
                'use_sim_time': True
            }]
        )
    ])