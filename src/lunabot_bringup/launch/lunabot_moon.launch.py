#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.
#
# lunabot_moon.launch.py  –  FIXED
#
# Launch order:
#   t=0s   Gazebo server + client (with moon_classic.world)
#   t=5s   Spawn lunar surface model
#   t=8s   Spawn lunabot robot
#   t=12s  Start Cartographer SLAM (scan must be flowing before it starts)
#   t=14s  Start RViz2 (after everything is up)

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    GroupAction,
    SetEnvironmentVariable,
    TimerAction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command, EnvironmentVariable
from launch.conditions import IfCondition
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    # ── Package directories ─────────────────────────────────────────────────
    bringup_dir     = get_package_share_directory('lunabot_bringup')
    description_dir = get_package_share_directory('lunabot_description')

    # ── Launch arguments ────────────────────────────────────────────────────
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_gazebo   = LaunchConfiguration('use_gazebo')
    world_file   = LaunchConfiguration('world_file')

    # ── Robot description ────────────────────────────────────────────────────
    xacro_file = os.path.join(description_dir, 'urdf', 'lunarbot.urdf.xacro')
    robot_description_content = ParameterValue(
        Command(['xacro ', xacro_file]), value_type=str
    )

    # ── Model paths ──────────────────────────────────────────────────────────
    ws_src       = os.path.expanduser('~/ros2_ws/src')
    models_path  = ws_src + '/models'
    lunar_surface_sdf = os.path.join(models_path, 'lunar_surface', 'model.sdf')

    # ── Cartographer config ──────────────────────────────────────────────────
    cartographer_config_dir  = os.path.join(bringup_dir, 'config')
    cartographer_config_file = 'lunabot_cartographer.lua'

    return LaunchDescription([

        # ── Environment ────────────────────────────────────────────────────
        SetEnvironmentVariable(name='QT_QPA_PLATFORM', value='xcb'),
        SetEnvironmentVariable(
            name='GAZEBO_MODEL_PATH',
            value=[
                EnvironmentVariable('GAZEBO_MODEL_PATH', default_value=''),
                ':',
                models_path,
            ]
        ),

        # ── Declare arguments ───────────────────────────────────────────────
        DeclareLaunchArgument(
            'use_sim_time', default_value='true',
            description='Use simulation time'
        ),
        DeclareLaunchArgument(
            'use_gazebo', default_value='true',
            description='Launch Gazebo simulation'
        ),
        DeclareLaunchArgument(
            'world_file',
            default_value=os.path.join(ws_src, 'worlds', 'moon_classic.world'),
            description='Path to the Gazebo world file'
        ),

        # ── Robot state publisher (always first) ────────────────────────────
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description_content,
                'use_sim_time': use_sim_time,
            }]
        ),

        # ── STEP 1 (t=0): Gazebo with the moon world ────────────────────────
        GroupAction(
            condition=IfCondition(use_gazebo),
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource([
                        os.path.join(
                            get_package_share_directory('gazebo_ros'),
                            'launch', 'gazebo.launch.py'
                        )
                    ]),
                    launch_arguments={'world': world_file}.items()
                ),
            ]
        ),

        # ── STEP 2 (t=5s): Spawn lunar surface ─────────────────────────────
        TimerAction(
            period=5.0,
            actions=[
                Node(
                    package='gazebo_ros',
                    executable='spawn_entity.py',
                    name='spawn_lunar_surface',
                    output='screen',
                    arguments=[
                        '-file',   lunar_surface_sdf,
                        '-entity', 'lunar_surface',
                        '-x', '0', '-y', '0', '-z', '0',
                    ]
                ),
            ]
        ),

        # ── STEP 3 (t=8s): Spawn lunabot robot ─────────────────────────────
        TimerAction(
            period=8.0,
            actions=[
                Node(
                    package='gazebo_ros',
                    executable='spawn_entity.py',
                    name='spawn_lunabot',
                    output='screen',
                    arguments=[
                        '-topic',  'robot_description',
                        '-entity', 'lunabot',
                        '-x', '0.0', '-y', '0.0', '-z', '2.0',
                    ]
                ),
            ]
        ),

        # ── STEP 4 (t=12s): Cartographer SLAM ──────────────────────────────
        # Started after robot is spawned and LiDAR /scan is flowing.
        # scan topic is NOT remapped – it reads from /scan directly.
        TimerAction(
            period=12.0,
            actions=[
                Node(
                    package='cartographer_ros',
                    executable='cartographer_node',
                    name='cartographer_node',
                    output='screen',
                    parameters=[{'use_sim_time': use_sim_time}],
                    arguments=[
                        '-configuration_directory', cartographer_config_dir,
                        '-configuration_basename',  cartographer_config_file,
                    ],
                    # No scan remapping — LiDAR plugin publishes to /scan directly
                ),
                Node(
                    package='cartographer_ros',
                    executable='cartographer_occupancy_grid_node',
                    name='cartographer_occupancy_grid_node',
                    output='screen',
                    parameters=[
                        {'use_sim_time': use_sim_time},
                        {'resolution': 0.05},
                    ]
                ),
            ]
        ),

        # ── STEP 5 (t=14s): RViz2 ──────────────────────────────────────────
        # Last to launch – all topics should be active by now.
        TimerAction(
            period=14.0,
            actions=[
                Node(
                    package='rviz2',
                    executable='rviz2',
                    name='rviz2',
                    output='screen',
                    arguments=[
                        '-d',
                        os.path.join(description_dir, 'config', 'lunabot.rviz'),
                    ],
                    parameters=[{'use_sim_time': use_sim_time}]
                ),
            ]
        ),

    ])
