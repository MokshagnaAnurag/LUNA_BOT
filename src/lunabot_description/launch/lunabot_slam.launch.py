#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node

def generate_launch_description():
    
    # Get the package directory
    pkg_dir = get_package_share_directory('lunabot_description')
    
    # Path to XACRO file
    xacro_file = os.path.join(pkg_dir, 'urdf', 'lunarbot.urdf.xacro')
    
    # Process XACRO to get robot description
    robot_description = Command(['xacro ', xacro_file])
    
    # Path to SLAM config
    slam_config_file = os.path.join(pkg_dir, 'config', 'slam_config.yaml')

    # Gazebo launch
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')
        ])
    )

    return LaunchDescription([
        # Launch Gazebo
        gazebo,
        
        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[
                {'robot_description': robot_description},
                {'use_sim_time': True}
            ]
        ),
        
        # Spawn robot in Gazebo
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_lunabot',
            output='screen',
            arguments=['-topic', 'robot_description', '-entity', 'lunabot']
        ),
        
        # SLAM Toolbox
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[
                slam_config_file,
                {'use_sim_time': True}
            ]
        ),
        
        # RViz2 for visualization
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            parameters=[{'use_sim_time': True}]
        )
    ])