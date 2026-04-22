#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool, String
import random
import time

class EnvironmentMonitor(Node):
    def __init__(self):
        super().__init__('environment_monitor')
        
        # Publishers for environmental data
        self.o2_pub = self.create_publisher(Float32, '/env/o2', 10)
        self.temp_pub = self.create_publisher(Float32, '/env/temperature', 10)
        self.pressure_pub = self.create_publisher(Float32, '/env/pressure', 10)
        self.alert_pub = self.create_publisher(String, '/env/alert', 10)
        self.emergency_pub = self.create_publisher(Bool, '/env/emergency', 10)
        
        # Timer for publishing sensor data
        self.timer = self.create_timer(1.0, self.publish_env_data)
        
        # Environmental parameters
        self.o2_level = 21.0  # Normal O2 percentage
        self.temperature = 22.0  # Normal temperature in Celsius
        self.pressure = 101.3  # Normal pressure in kPa
        
        self.get_logger().info('LunaBot Environment Monitor started')
    
    def publish_env_data(self):
        # Simulate environmental variations
        self.o2_level += random.uniform(-0.1, 0.1)
        self.temperature += random.uniform(-0.5, 0.5)
        self.pressure += random.uniform(-0.2, 0.2)
        
        # Keep values within reasonable bounds
        self.o2_level = max(18.0, min(23.0, self.o2_level))
        self.temperature = max(-173.0, min(127.0, self.temperature))
        self.pressure = max(95.0, min(105.0, self.pressure))
        
        # Publish sensor data
        o2_msg = Float32()
        o2_msg.data = self.o2_level
        self.o2_pub.publish(o2_msg)
        
        temp_msg = Float32()
        temp_msg.data = self.temperature
        self.temp_pub.publish(temp_msg)
        
        pressure_msg = Float32()
        pressure_msg.data = self.pressure
        self.pressure_pub.publish(pressure_msg)
        
        # Check for anomalies
        self.check_anomalies()
    
    def check_anomalies(self):
        alert_msg = String()
        emergency_msg = Bool()
        emergency_msg.data = False
        
        # Check O2 levels
        if self.o2_level < 19.0:
            alert_msg.data = f"LOW O2 ALERT: {self.o2_level:.1f}%"
            self.alert_pub.publish(alert_msg)
            if self.o2_level < 18.5:
                emergency_msg.data = True
                self.get_logger().error(f'EMERGENCY: Critical O2 level: {self.o2_level:.1f}%')
        
        # Check temperature extremes
        if self.temperature < -150.0 or self.temperature > 100.0:
            alert_msg.data = f"TEMPERATURE ALERT: {self.temperature:.1f}°C"
            self.alert_pub.publish(alert_msg)
            if self.temperature < -160.0 or self.temperature > 110.0:
                emergency_msg.data = True
                self.get_logger().error(f'EMERGENCY: Extreme temperature: {self.temperature:.1f}°C')
        
        # Check pressure
        if self.pressure < 98.0 or self.pressure > 103.0:
            alert_msg.data = f"PRESSURE ALERT: {self.pressure:.1f} kPa"
            self.alert_pub.publish(alert_msg)
            if self.pressure < 96.0 or self.pressure > 105.0:
                emergency_msg.data = True
                self.get_logger().error(f'EMERGENCY: Critical pressure: {self.pressure:.1f} kPa')
        
        self.emergency_pub.publish(emergency_msg)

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