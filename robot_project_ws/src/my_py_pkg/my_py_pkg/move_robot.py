import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class MoveRobot(Node):

    def __init__(self):
        super().__init__('move_robot')

        self.publisher_ = self.create_publisher(
            Twist, '/turtle1/cmd_vel', 10
        )

        self.timer = self.create_timer(
            0.5, self.move_turtle
        )

    def move_turtle(self):
        msg = Twist()
        msg.linear.x = 2.0
        msg.angular.z = 1.0

        self.publisher_.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = MoveRobot()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
