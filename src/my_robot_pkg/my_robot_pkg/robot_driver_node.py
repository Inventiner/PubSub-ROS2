import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool  # Subscribes to the boolean danger signal
from geometry_msgs.msg import Twist # Publishes velocity commands

class RobotDriverNode(Node):
    def __init__(self):
        super().__init__('robot_driver_node')
        
        # SUBSCRIBER to the simplified collision warning topic
        self.subscription = self.create_subscription(
            Bool,
            '/collision_warning',
            self.collision_callback,
            10)
            
        # PUBLISHER for the robot's velocity commands
        self.publisher_ = self.create_publisher(Twist, '/model/tugbot/cmd_vel', 10)
        self.get_logger().info('Robot Driver Node started. Awaiting warnings.')

    def collision_callback(self, msg):
        # The message `msg` is now a simple Bool. Its `data` field is True or False.
        command = Twist()
        
        if msg.data == True:  # If danger is True
            self.get_logger().warn('Danger detected! Stopping and turning.')
            command.linear.x = 0.0
            command.angular.z = 0.5  # Turn left
        else: # If danger is False
            self.get_logger().info('Path is clear. Moving forward.')
            command.linear.x = 0.7  # Move forward
            command.angular.z = 0.0
            
        # Publish the command
        self.publisher_.publish(command)

def main(args=None):
    rclpy.init(args=args)
    robot_driver_node = RobotDriverNode()
    rclpy.spin(robot_driver_node)
    robot_driver_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()