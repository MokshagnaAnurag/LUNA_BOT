#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    
    # Package directories
    description_dir = get_package_share_directory('lunabot_description')
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    # Robot description
    xacro_file = os.path.join(description_dir, 'urdf', 'lunarbot.urdf.xacro')
    robot_description_content = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)
    
    return LaunchDescription([
        # Launch arguments
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation time'
        ),
        
        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description_content,
                'use_sim_time': use_sim_time
            }]
        ),
        
        # Joint State Publisher
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # Spawn Entity
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_lunabot',
            output='screen',
            arguments=[
                '-topic', 'robot_description', 
                '-entity', 'lunabot',
                '-z', '2.0',
                '-x', '0.0',
                '-y', '0.0'
            ]
        ),

        # RViz
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', os.path.join(description_dir, 'config', 'lunabot.rviz')],
            parameters=[{'use_sim_time': use_sim_time}]
        )
    ])
