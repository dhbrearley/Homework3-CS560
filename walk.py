import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
import random
import time


class StartNode(Node):
    def __init__(self):
        super().__init__('start_node')

        self.laser_sub = self.create_subscription(
            LaserScan, '/base_scan', self.sensor_callback, 10)

        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.last_forward_time = time.time()

    def sensor_callback(self, msg):
        twist = Twist()

        # Only consider the front 180 degrees of the robot
        ranges = msg.ranges[45:225]

        # Find distance to closest wall
        min_dist = min(ranges)

        # If the right wall is closer, turn left
        if ranges.index(min_dist) < len(ranges) // 2:
            twist.linear.x = 0.0
            twist.angular.z = 1.0
        # Otherwise turn right
        else:
            twist.linear.x = 0.0
            twist.angular.z = -1.0

        # Escape if it has not moved forward in 5 seconds
        if time.time() - self.last_forward_time > 5.0:
            start_escape = time.time()
            while time.time() - start_escape < 2:
                self.cmd_pub.publish(twist)
            self.last_forward_time = time.time()
            return

        # If there are no walls close by, move forward
        if min_dist >= 0.3:
            twist.linear.x = 1.0
            twist.angular.z = 0.0
            self.last_forward_time = time.time()

        # Publish the command
        self.cmd_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = StartNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
