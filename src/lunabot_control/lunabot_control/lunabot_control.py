#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import tty
import termios

class LunaBotController(Node):
    def __init__(self):
        super().__init__('lunabot_controller')
        
        # Publisher for Twist messages
        self.twist_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Setup keyboard input
        self.settings = termios.tcgetattr(sys.stdin)
        
        self.get_logger().info('LunaBot Controller initialized')
        self.get_logger().info('Use WASD keys to control the robot, ESC to exit')

    def get_key(self):
        """
        Function to get a single key press from the keyboard.
        """
        tty.setraw(sys.stdin.fileno())
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

    def publish_twist_message(self, linear_x, angular_z):
        """
        Function to publish Twist messages for controlling the robot.
        """
        twist_msg = Twist()
        twist_msg.linear.x = linear_x
        twist_msg.angular.z = angular_z
        self.twist_pub.publish(twist_msg)

    def run(self):
        """
        Function to continuously read keyboard input and publish Twist messages.
        """
        while rclpy.ok():
            key = self.get_key()

            # Control robot movement based on key press
            if key == 'w':
                self.publish_twist_message(0.5, 0.0)
                self.get_logger().info('Moving forward')
            elif key == 's':
                self.publish_twist_message(-0.5, 0.0)
                self.get_logger().info('Moving backward')
            elif key == 'a':
                self.publish_twist_message(0.0, 0.5)
                self.get_logger().info('Turning left')
            elif key == 'd':
                self.publish_twist_message(0.0, -0.5)
                self.get_logger().info('Turning right')
            elif key == ' ':
                self.publish_twist_message(0.0, 0.0)
                self.get_logger().info('Stopping')
            elif key == '\x1b':  # ESC key
                self.get_logger().info('Exiting LunaBot Controller')
                break

def main(args=None):
    rclpy.init(args=args)
    
    controller = LunaBotController()
    
    try:
        controller.run()
    except KeyboardInterrupt:
        pass
    finally:
        controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
