#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    
    # Get package directories
    description_dir = get_package_share_directory('lunabot_description')
    navigation_dir = get_package_share_directory('lunabot_navigation')
    environment_dir = get_package_share_directory('lunabot_environment')
    patrol_dir = get_package_share_directory('lunabot_patrol')
    
    return LaunchDescription([
        # Launch Gazebo simulation first
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(description_dir, 'launch', 'gazebo.launch.py')
            )
        ),
        
        # Launch SLAM after 5 seconds
        TimerAction(
            period=5.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(navigation_dir, 'launch', 'slam.launch.py')
                    )
                )
            ]
        ),
        
        # Launch Navigation after 10 seconds
        TimerAction(
            period=10.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(navigation_dir, 'launch', 'nav2_bringup.launch.py')
                    )
                )
            ]
        ),
        
        # Launch Environment monitoring after 15 seconds
        TimerAction(
            period=15.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(environment_dir, 'launch', 'environment.launch.py')
                    )
                )
            ]
        ),
        
        # Launch Patrol system after 20 seconds
        TimerAction(
            period=20.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(patrol_dir, 'launch', 'patrol.launch.py')
                    )
                )
            ]
        )
    ])