#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, GroupAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.conditions import IfCondition
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch.substitutions import Command

def generate_launch_description():
    
    # Package directories
    bringup_dir = get_package_share_directory('lunabot_bringup')
    description_dir = get_package_share_directory('lunabot_description')
    nav_dir = get_package_share_directory('lunabot_navigation')
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_gazebo = LaunchConfiguration('use_gazebo')
    world_file = LaunchConfiguration('world_file')
    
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
        
        DeclareLaunchArgument(
            'use_gazebo',
            default_value='true',
            description='Launch Gazebo simulation'
        ),
        
        DeclareLaunchArgument(
            'world_file',
            default_value='lunar_habitat.world',
            description='Gazebo world file'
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
        
        # Gazebo (conditional)
        GroupAction(
            condition=IfCondition(use_gazebo),
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource([
                        PathJoinSubstitution([
                            description_dir, 'launch', 'gazebo.launch.py'
                        ])
                    ])
                )
            ]
        ),
        
        # Navigation Stack
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                PathJoinSubstitution([
                    nav_dir, 'launch', 'navigation.launch.py'
                ])
            ]),
            launch_arguments={
                'use_sim_time': use_sim_time
            }.items()
        ),
        
        # Environment Monitoring
        Node(
            package='lunabot_environment',
            executable='environment_monitor',
            name='environment_monitor',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # Patrol System
        Node(
            package='lunabot_patrol',
            executable='patrol_manager',
            name='patrol_manager',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # Dashboard
        Node(
            package='rqt_gui',
            executable='rqt_gui',
            name='lunabot_dashboard',
            output='screen',
            arguments=['--perspective-file', os.path.join(bringup_dir, 'config', 'dashboard.perspective')]
        )
    ])