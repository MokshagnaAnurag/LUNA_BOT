import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    pkg_lunabot_bringup = get_package_share_directory('lunabot_bringup')
    pkg_lunabot_description = get_package_share_directory('lunabot_description')

    world_path = os.path.join(pkg_lunabot_bringup, '..', '..', '..', 'src', 'worlds', 'moon_classic.world')
    models_path = os.path.join(pkg_lunabot_bringup, '..', '..', '..', 'src', 'models')
    urdf_file = os.path.join(pkg_lunabot_description, '..', '..', '..', 'src', 'lunabot_description', 'urdf', 'lunarbot.urdf.xacro')
    rviz_file = os.path.join(pkg_lunabot_description, '..', '..', '..', 'src', 'lunabot_description', 'config', 'lunabot.rviz')
    
    # Force CycloneDDS for perfect TF syncing
    set_cyclone = SetEnvironmentVariable('RMW_IMPLEMENTATION', 'rmw_cyclonedds_cpp')
    
    # Inject Gazebo Model Path dynamically
    set_model_path = SetEnvironmentVariable('GAZEBO_MODEL_PATH', models_path)

    # 1. Gazebo Headless
    gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')),
        launch_arguments={'world': world_path}.items()
    )

    # 2. Extract URDF explicitly via xacro command to a temporary file
    build_urdf = ExecuteProcess(
        cmd=['xacro', urdf_file, '>', '/tmp/lunabot.urdf'],
        shell=True,
        output='screen'
    )

    # 3. Spawn
    spawn_cmd = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'lunabot', '-file', '/tmp/lunabot.urdf', '-x', '0', '-y', '0', '-z', '2'],
        output='screen'
    )

    # 4. Robot State Publisher
    # We use command substitution carefully
    rsp_cmd = ExecuteProcess(
        cmd=['ros2', 'run', 'robot_state_publisher', 'robot_state_publisher', 
             '--ros-args', '-p', f'robot_description:=$(xacro {urdf_file})', 
             '-p', 'use_sim_time:=true'],
        shell=True,
        output='screen'
    )

    # 5. Cartographer Mapping (Using the proven cartographer_slam package)
    pkg_cartographer_slam = get_package_share_directory('cartographer_slam')
    carto_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(pkg_cartographer_slam, 'launch', 'cartographer.launch.py'))
    )

    # 6. RViz
    rviz_cmd = ExecuteProcess(
        cmd=['ros2', 'run', 'rviz2', 'rviz2', '-d', rviz_file, '--ros-args', '-p', 'use_sim_time:=true'],
        shell=True,
        output='screen'
    )

    return LaunchDescription([
        set_cyclone,
        set_model_path,
        build_urdf,
        gazebo_cmd,
        rsp_cmd,
        spawn_cmd,
        carto_cmd,
        rviz_cmd
    ])
