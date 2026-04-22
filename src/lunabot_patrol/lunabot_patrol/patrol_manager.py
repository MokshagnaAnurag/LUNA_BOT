#!/usr/bin/env python3
# Copyright (c) 2026, Moksh
# All rights reserved.

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from std_msgs.msg import String, Bool
import time

class PatrolManager(Node):
    def __init__(self):
        super().__init__('patrol_manager')
        
        # Action client for navigation
        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        
        # Publishers
        self.status_pub = self.create_publisher(String, '/lunabot/patrol/status', 10)
        self.mission_pub = self.create_publisher(String, '/lunabot/patrol/mission', 10)
        
        # Subscribers
        self.anomaly_sub = self.create_subscription(
            Bool, '/lunabot/environment/anomaly', self.anomaly_callback, 10
        )
        
        # Patrol waypoints (lunar habitat corridors)
        self.patrol_points = [
            {'x': 2.0, 'y': 0.0, 'name': 'Corridor A'},
            {'x': 2.0, 'y': 2.0, 'name': 'Life Support Bay'},
            {'x': 0.0, 'y': 2.0, 'name': 'Equipment Room'},
            {'x': -2.0, 'y': 0.0, 'name': 'Corridor B'},
            {'x': 0.0, 'y': 0.0, 'name': 'Central Hub'}
        ]
        
        self.current_point = 0
        self.patrol_active = False
        self.anomaly_response = False
        
        # Timer for patrol cycle
        self.patrol_timer = self.create_timer(30.0, self.patrol_cycle)
        
        self.get_logger().info('Patrol Manager initialized')
        self.publish_status('READY')
    
    def anomaly_callback(self, msg):
        if msg.data and not self.anomaly_response:
            self.get_logger().warn('ANOMALY DETECTED - Initiating emergency response')
            self.anomaly_response = True
            self.navigate_to_emergency_point()
    
    def navigate_to_emergency_point(self):
        # Navigate to Life Support Bay for emergency response
        emergency_point = {'x': 2.0, 'y': 2.0, 'name': 'EMERGENCY - Life Support Bay'}
        self.navigate_to_point(emergency_point)
        self.publish_mission(f"EMERGENCY RESPONSE: {emergency_point['name']}")
    
    def patrol_cycle(self):
        if not self.anomaly_response:
            current_waypoint = self.patrol_points[self.current_point]
            self.navigate_to_point(current_waypoint)
            self.publish_mission(f"PATROL: {current_waypoint['name']}")
            
            self.current_point = (self.current_point + 1) % len(self.patrol_points)
    
    def navigate_to_point(self, point):
        if not self.nav_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Navigation server not available')
            return
        
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        goal_msg.pose.pose.position.x = point['x']
        goal_msg.pose.pose.position.y = point['y']
        goal_msg.pose.pose.position.z = 0.0
        goal_msg.pose.pose.orientation.w = 1.0
        
        self.get_logger().info(f'Navigating to: {point["name"]} ({point["x"]}, {point["y"]})')
        self.publish_status(f'NAVIGATING TO {point["name"]}')
        
        future = self.nav_client.send_goal_async(goal_msg)
        future.add_done_callback(self.goal_response_callback)
    
    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected')
            self.publish_status('GOAL REJECTED')
            return
        
        self.get_logger().info('Goal accepted')
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.get_result_callback)
    
    def get_result_callback(self, future):
        result = future.result().result
        self.get_logger().info('Navigation completed')
        self.publish_status('WAYPOINT REACHED')
        
        # Reset anomaly response after reaching emergency point
        if self.anomaly_response:
            time.sleep(5)  # Simulate inspection time
            self.anomaly_response = False
            self.publish_status('EMERGENCY RESPONSE COMPLETE')
    
    def publish_status(self, status):
        msg = String()
        msg.data = status
        self.status_pub.publish(msg)
    
    def publish_mission(self, mission):
        msg = String()
        msg.data = mission
        self.mission_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = PatrolManager()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()