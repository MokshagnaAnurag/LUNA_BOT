#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    
    # Package directories
    description_dir = get_package_share_directory('lunabot_description')
    nav_dir = get_package_share_directory('lunabot_navigation')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    
    # Robot description
    xacro_file = os.path.join(description_dir, 'urdf', 'lunarbot.urdf.xacro')
    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)
    
    # Config files
    nav2_params = os.path.join(nav_dir, 'config', 'nav2_params.yaml')
    ekf_config = os.path.join(nav_dir, 'config', 'ekf.yaml')

    return LaunchDescription([
        # Start Gazebo
        ExecuteProcess(
            cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_factory.so'],
            output='screen'
        ),
        
        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description,
                'use_sim_time': True
            }]
        ),
        
        # Joint State Publisher
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            output='screen',
            parameters=[{'use_sim_time': True}]
        ),
        
        # Spawn robot after delay
        TimerAction(
            period=3.0,
            actions=[
                Node(
                    package='gazebo_ros',
                    executable='spawn_entity.py',
                    name='spawn_lunabot',
                    output='screen',
                    arguments=['-topic', 'robot_description', '-entity', 'lunabot', '-z', '0.5']
                )
            ]
        ),
        
        # EKF Localization
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            output='screen',
            parameters=[ekf_config, {'use_sim_time': True}]
        ),
        
        # SLAM Toolbox
        TimerAction(
            period=5.0,
            actions=[
                Node(
                    package='slam_toolbox',
                    executable='async_slam_toolbox_node',
                    name='slam_toolbox',
                    output='screen',
                    parameters=[{
                        'use_sim_time': True,
                        'base_frame': 'base_footprint',
                        'odom_frame': 'odom',
                        'map_frame': 'map',
                        'scan_topic': '/scan',
                        'mode': 'mapping'
                    }]
                )
            ]
        ),
        
        # Nav2 Stack
        TimerAction(
            period=8.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource([
                        os.path.join(nav2_bringup_dir, 'launch', 'navigation_launch.py')
                    ]),
                    launch_arguments={
                        'use_sim_time': 'True',
                        'params_file': nav2_params
                    }.items()
                )
            ]
        ),
        
        # Environment Monitor
        Node(
            package='lunabot_environment',
            executable='environment_monitor',
            name='environment_monitor',
            output='screen',
            parameters=[{'use_sim_time': True}]
        ),
        
        # RViz
        TimerAction(
            period=10.0,
            actions=[
                Node(
                    package='rviz2',
                    executable='rviz2',
                    name='rviz2',
                    output='screen',
                    arguments=['-d', os.path.join(description_dir, 'config', 'lunabot.rviz')],
                    parameters=[{'use_sim_time': True}]
                )
            ]
        )
    ])