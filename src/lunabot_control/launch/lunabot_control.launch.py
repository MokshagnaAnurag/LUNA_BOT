#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='lunabot_control',
            executable='lunabot_control',
            name='lunabot_controller',
            output='screen'
        )
    ])