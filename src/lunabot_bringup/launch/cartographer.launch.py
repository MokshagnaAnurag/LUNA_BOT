#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.
#
# Stand-alone cartographer launch (can also be called directly).
# The LiDAR Gazebo plugin publishes to /scan – no remapping needed.

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    bringup_dir = get_package_share_directory('lunabot_bringup')
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')

    cartographer_config_dir  = os.path.join(bringup_dir, 'config')
    cartographer_config_file = 'lunabot_cartographer.lua'

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation time'
        ),

        # ── Cartographer SLAM node ──────────────────────────────────────────
        # Reads /scan (LaserScan) – published by the LiDAR Gazebo plugin.
        # No remapping: libgazebo_ros_ray_sensor.so maps ~/out → scan → /scan
        Node(
            package='cartographer_ros',
            executable='cartographer_node',
            name='cartographer_node',
            output='screen',
            parameters=[{'use_sim_time': True}],
            arguments=[
                '-configuration_directory', cartographer_config_dir,
                '-configuration_basename',  cartographer_config_file,
            ],
            # No remappings – LiDAR publishes to /scan directly
        ),

        # ── Occupancy grid publisher → /map ─────────────────────────────────
        Node(
            package='cartographer_ros',
            executable='cartographer_occupancy_grid_node',
            name='cartographer_occupancy_grid_node',
            output='screen',
            parameters=[
                {'use_sim_time': True},
                {'resolution': 0.05},
            ]
        ),
    ])
