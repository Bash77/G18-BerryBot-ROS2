import rclpy
from rclpy.node import Node


class HelloRobot(Node):

    def __init__(self):
        super().__init__('hello_robot')

        self.get_logger().info('Hello! My first ROS 2 node is running.')


def main(args=None):
    rclpy.init(args=args)

    node = HelloRobot()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

