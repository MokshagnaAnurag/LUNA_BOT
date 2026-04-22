#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan, Imu, Temperature
from std_msgs.msg import Float32
import serial
import json
import threading

class LunaBotHardwareInterface(Node):
    def __init__(self):
        super().__init__('lunabot_hardware_interface')
        
        # Serial connection to microcontroller
        try:
            self.serial_port = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
            self.get_logger().info('Connected to hardware via /dev/ttyUSB0')
        except:
            self.get_logger().error('Failed to connect to hardware')
            self.serial_port = None
        
        # Subscribers
        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10
        )
        
        # Publishers
        self.scan_pub = self.create_publisher(LaserScan, '/scan', 10)
        self.imu_pub = self.create_publisher(Imu, '/imu', 10)
        
        self.get_logger().info('Hardware interface initialized')
    
    def cmd_vel_callback(self, msg):
        if not self.serial_port:
            return
        
        cmd = {
            'type': 'cmd_vel',
            'linear_x': msg.linear.x,
            'angular_z': msg.angular.z
        }
        
        try:
            self.serial_port.write((json.dumps(cmd) + '\n').encode())
        except Exception as e:
            self.get_logger().error(f'Failed to send command: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = LunaBotHardwareInterface()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node.serial_port:
            node.serial_port.close()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()