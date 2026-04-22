#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node

def generate_launch_description():
    
    # Get the package directory
    pkg_dir = get_package_share_directory('lunabot_description')
    
    # Path to XACRO file
    xacro_file = os.path.join(pkg_dir, 'urdf', 'lunarbot.urdf.xacro')
    
    # Process XACRO to get robot description
    robot_description = Command(['xacro ', xacro_file])

    return LaunchDescription([
        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description}]
        ),
        
        # Joint State Publisher GUI
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            output='screen'
        ),
        
        # RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen'
        )
    ])