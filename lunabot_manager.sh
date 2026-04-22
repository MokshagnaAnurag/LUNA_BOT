#!/bin/bash
# Copyright (c) 2026, Moksh
# All rights reserved.

# LunaBot Complete System Builder and Runner

echo "🚀 LunaBot - Autonomous Robot for Lunar Habitat Safety & Maintenance"
echo "Team: MechaTronix | Author: Moksh"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if ROS2 is sourced
check_ros2() {
    if [ -z "$ROS_DISTRO" ]; then
        print_error "ROS2 not sourced. Please run: source /opt/ros/humble/setup.bash"
        exit 1
    fi
    print_success "ROS2 $ROS_DISTRO detected"
}

# Build all packages
build_lunabot() {
    print_status "Building LunaBot packages..."
    
    cd ~/ros2_ws
    source /opt/ros/humble/setup.bash
    
    # Clean build
    rm -rf build install log
    
    # Build packages in order
    colcon build --packages-select lunabot_description
    if [ $? -ne 0 ]; then
        print_error "Failed to build lunabot_description"
        exit 1
    fi
    
    colcon build --packages-select lunabot_navigation
    colcon build --packages-select lunabot_environment  
    colcon build --packages-select lunabot_patrol
    colcon build --packages-select lunabot_hardware
    colcon build --packages-select lunabot_bringup
    
    source install/setup.bash
    print_success "All packages built successfully"
}

# Launch simulation
launch_simulation() {
    print_status "Launching LunaBot simulation..."
    
    cd ~/ros2_ws
    source /opt/ros/humble/setup.bash
    source install/setup.bash
    
    # Launch complete system
    ros2 launch lunabot_bringup lunabot_complete.launch.py use_sim_time:=true use_gazebo:=true
}

# Launch hardware
launch_hardware() {
    print_status "Launching LunaBot hardware interface..."
    
    cd ~/ros2_ws
    source /opt/ros/humble/setup.bash
    source install/setup.bash
    
    # Launch hardware system
    ros2 launch lunabot_bringup lunabot_complete.launch.py use_sim_time:=false use_gazebo:=false
}

# Test system
test_system() {
    print_status "Testing LunaBot system..."
    
    # Check topics
    echo "Available topics:"
    ros2 topic list
    
    echo ""
    echo "Testing robot movement..."
    ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.1}}" --times 3
    
    echo ""
    echo "Checking sensor data..."
    timeout 3s ros2 topic echo /scan --once
    timeout 3s ros2 topic echo /lunabot/environment/oxygen --once
}

# Main menu
show_menu() {
    echo ""
    echo "🤖 LunaBot Control Menu"
    echo "1. Build System"
    echo "2. Launch Simulation"
    echo "3. Launch Hardware"
    echo "4. Test System"
    echo "5. View Robot in RViz"
    echo "6. Exit"
    echo ""
}

# Main execution
main() {
    check_ros2
    
    while true; do
        show_menu
        read -p "Select option [1-6]: " choice
        
        case $choice in
            1)
                build_lunabot
                ;;
            2)
                launch_simulation
                ;;
            3)
                launch_hardware
                ;;
            4)
                test_system
                ;;
            5)
                print_status "Launching RViz..."
                ros2 launch lunabot_description display.launch.py
                ;;
            6)
                print_success "Goodbye!"
                exit 0
                ;;
            *)
                print_error "Invalid option. Please select 1-6."
                ;;
        esac
    done
}

# Run main function
main