#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from geometry_msgs.msg import PoseStamped
import time

class PatrolController(Node):
    def __init__(self):
        super().__init__('patrol_controller')
        
        # Publishers
        self.status_pub = self.create_publisher(String, '/patrol/status', 10)
        self.waypoint_pub = self.create_publisher(String, '/patrol/current_waypoint', 10)
        self.task_pub = self.create_publisher(String, '/patrol/task_status', 10)
        
        # Subscribers
        self.emergency_sub = self.create_subscription(
            Bool, '/env/emergency', self.emergency_callback, 10)
        
        # Timer for patrol operations
        self.timer = self.create_timer(5.0, self.patrol_cycle)
        
        # Patrol state
        self.patrol_active = True
        self.current_waypoint = 0
        self.emergency_stop = False
        
        # Predefined waypoints for habitat patrol
        self.waypoints = [
            "Habitat Entrance",
            "Life Support Bay",
            "Equipment Storage",
            "Communication Center",
            "Emergency Systems",
            "Crew Quarters"
        ]
        
        self.get_logger().info('LunaBot Patrol Controller started')
    
    def emergency_callback(self, msg):
        if msg.data and not self.emergency_stop:
            self.emergency_stop = True
            self.patrol_active = False
            self.get_logger().error('EMERGENCY STOP: Patrol halted due to environmental alert')
            
            status_msg = String()
            status_msg.data = "EMERGENCY_STOP"
            self.status_pub.publish(status_msg)
        elif not msg.data and self.emergency_stop:
            self.emergency_stop = False
            self.patrol_active = True
            self.get_logger().info('Emergency cleared - Resuming patrol operations')
    
    def patrol_cycle(self):
        if not self.patrol_active:
            return
        
        # Publish current status
        status_msg = String()
        status_msg.data = "ACTIVE_PATROL"
        self.status_pub.publish(status_msg)
        
        # Publish current waypoint
        waypoint_msg = String()
        waypoint_msg.data = f"Patrolling: {self.waypoints[self.current_waypoint]}"
        self.waypoint_pub.publish(waypoint_msg)
        
        # Simulate maintenance task
        task_msg = String()
        task_msg.data = f"Inspecting {self.waypoints[self.current_waypoint]} - Systems Normal"
        self.task_pub.publish(task_msg)
        
        self.get_logger().info(f'Patrol checkpoint: {self.waypoints[self.current_waypoint]}')
        
        # Move to next waypoint
        self.current_waypoint = (self.current_waypoint + 1) % len(self.waypoints)
        
        if self.current_waypoint == 0:
            self.get_logger().info('Patrol cycle completed - Starting new cycle')

def main(args=None):
    rclpy.init(args=args)
    node = PatrolController()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()