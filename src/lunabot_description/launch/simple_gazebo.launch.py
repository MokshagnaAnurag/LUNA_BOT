#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch.substitutions import Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    
    # Get the package directory
    pkg_dir = get_package_share_directory('lunabot_description')
    
    # Path to XACRO file
    xacro_file = os.path.join(pkg_dir, 'urdf', 'lunarbot.urdf.xacro')
    
    # Process XACRO to get robot description
    robot_description = Command(['xacro ', xacro_file])

    return LaunchDescription([
        # Start Gazebo
        ExecuteProcess(
            cmd=['gazebo', '--verbose'],
            output='screen'
        ),
        
        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description}]
        ),
        
        # Spawn robot
        ExecuteProcess(
            cmd=['gz', 'model', '--spawn-file', '/tmp/robot.urdf', '--model-name', 'lunabot'],
            output='screen'
        )
    ])