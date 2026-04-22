#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool
from sensor_msgs.msg import Temperature
import random
import math

class EnvironmentMonitor(Node):
    def __init__(self):
        super().__init__('environment_monitor')
        
        # Publishers for environmental data
        self.oxygen_pub = self.create_publisher(Float32, '/lunabot/environment/oxygen', 10)
        self.pressure_pub = self.create_publisher(Float32, '/lunabot/environment/pressure', 10)
        self.temp_pub = self.create_publisher(Temperature, '/lunabot/environment/temperature', 10)
        self.anomaly_pub = self.create_publisher(Bool, '/lunabot/environment/anomaly', 10)
        
        # Timer for publishing sensor data
        self.timer = self.create_timer(1.0, self.publish_environment_data)
        
        # Simulation parameters
        self.time_counter = 0
        self.anomaly_detected = False
        
        self.get_logger().info('Environment Monitor started')
    
    def publish_environment_data(self):
        self.time_counter += 1
        
        # Simulate oxygen levels (19-21% normal, <19% critical)
        base_oxygen = 20.5
        oxygen_noise = random.uniform(-0.5, 0.5)
        
        # Simulate anomaly every 60 seconds
        if self.time_counter % 60 == 0:
            oxygen_level = 18.5 + random.uniform(-1.0, 0.5)  # Critical level
            self.anomaly_detected = True
        else:
            oxygen_level = base_oxygen + oxygen_noise
            self.anomaly_detected = False
        
        # Simulate pressure (101.3 kPa normal)
        pressure = 101.3 + random.uniform(-2.0, 2.0)
        
        # Simulate temperature (-173°C to +127°C lunar range)
        # Indoor habitat: 18-24°C
        temp_celsius = 21.0 + random.uniform(-3.0, 3.0)
        
        # Publish data
        oxygen_msg = Float32()
        oxygen_msg.data = oxygen_level
        self.oxygen_pub.publish(oxygen_msg)
        
        pressure_msg = Float32()
        pressure_msg.data = pressure
        self.pressure_pub.publish(pressure_msg)
        
        temp_msg = Temperature()
        temp_msg.header.stamp = self.get_clock().now().to_msg()
        temp_msg.header.frame_id = 'base_link'
        temp_msg.temperature = temp_celsius
        temp_msg.variance = 0.1
        self.temp_pub.publish(temp_msg)
        
        anomaly_msg = Bool()
        anomaly_msg.data = self.anomaly_detected
        self.anomaly_pub.publish(anomaly_msg)
        
        if self.anomaly_detected:
            self.get_logger().warn(f'ANOMALY DETECTED: Oxygen level critical: {oxygen_level:.2f}%')
        
        self.get_logger().info(f'Environment: O2={oxygen_level:.1f}%, P={pressure:.1f}kPa, T={temp_celsius:.1f}°C')

def main(args=None):
    rclpy.init(args=args)
    node = EnvironmentMonitor()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()