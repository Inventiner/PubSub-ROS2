import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import math

# A helper function to find the minimum distance in a list, ignoring invalid values
def get_min_distance(range_data):
    valid_ranges = [r for r in range_data if not (math.isinf(r) or math.isnan(r) or r == 0.0)]
    if not valid_ranges:
        return float('inf')
    return min(valid_ranges)

class LidarWarningNode(Node):
    def __init__(self):
        super().__init__('lidar_warning_node')
        
        lidar_topic = '/world/world_demo/model/tugbot/link/scan_front/sensor/scan_front/scan'
        
        self.subscription = self.create_subscription(
            LaserScan,
            lidar_topic,
            self.listener_callback,
            10)
        
        self.safety_threshold = 0.5

    def listener_callback(self, msg):
        num_points = len(msg.ranges)
        if num_points == 0:
            return

        # Divide the ranges array into three sections: Right, Front, Left
        # Note: This is a simple split. A more advanced method would use the angles.
        one_third = num_points // 3
        
        right_ranges = msg.ranges[0 : one_third]
        front_ranges = msg.ranges[one_third : 2 * one_third]
        left_ranges  = msg.ranges[2 * one_third : num_points]

        # Find the minimum distance in each section
        min_dist_right = get_min_distance(right_ranges)
        min_dist_front = get_min_distance(front_ranges)
        min_dist_left  = get_min_distance(left_ranges)
        
        # Determine the overall closest point for a general danger warning
        overall_min_dist = min(min_dist_right, min_dist_front, min_dist_left)

        # Log the status of each sector
        log_message = (f"Right: {min_dist_right:.2f}m | "
                       f"Front: {min_dist_front:.2f}m | "
                       f"Left: {min_dist_left:.2f}m")
        
        if overall_min_dist < self.safety_threshold:
            self.get_logger().warn(f"DANGER! --- {log_message}")
        else:
            self.get_logger().info(f"SAFE --- {log_message}")


def main(args=None):
    rclpy.init(args=args)
    lidar_warning_node = LidarWarningNode()
    rclpy.spin(lidar_warning_node)
    lidar_warning_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()