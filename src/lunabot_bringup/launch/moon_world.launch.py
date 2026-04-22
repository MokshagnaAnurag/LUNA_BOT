#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction, SetEnvironmentVariable


def generate_launch_description():

    # Workspace src path
    ws_src = os.path.expanduser('~/Downloads/ros2_ws/src')

    # Path to the lunar_surface model SDF
    lunar_surface_sdf = os.path.join(ws_src, 'models', 'lunar_surface', 'model.sdf')

    # Set GAZEBO_MODEL_PATH so Gazebo can find local models
    models_path = os.path.join(ws_src, 'models')

    return LaunchDescription([

        # Ensure X11 rendering
        SetEnvironmentVariable(
            name='QT_QPA_PLATFORM',
            value='xcb'
        ),

        # Extend GAZEBO_MODEL_PATH to include local models
        SetEnvironmentVariable(
            name='GAZEBO_MODEL_PATH',
            value=[models_path, ':', '/usr/share/gazebo-11/models']
        ),

        # ── STEP 1: Launch Gazebo Server (empty, moon gravity) ──────────────
        ExecuteProcess(
            cmd=[
                'gzserver',
                '--verbose',
                '-s', 'libgazebo_ros_init.so',
                '-s', 'libgazebo_ros_factory.so',
                '--physics', 'ode',
            ],
            output='screen'
        ),

        # ── STEP 2: Launch Gazebo Client (GUI) ──────────────────────────────
        ExecuteProcess(
            cmd=['gzclient'],
            output='screen'
        ),

        # ── STEP 3: After 5 seconds, spawn the Lunar Surface model ──────────
        TimerAction(
            period=5.0,
            actions=[
                ExecuteProcess(
                    cmd=[
                        'ros2', 'run', 'gazebo_ros', 'spawn_entity.py',
                        '-file', lunar_surface_sdf,
                        '-entity', 'lunar_surface',
                        '-x', '0', '-y', '0', '-z', '0'
                    ],
                    output='screen'
                )
            ]
        ),

    ])
