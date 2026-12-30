import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class MotorController(Node):

    def __init__(self):
        super().__init__('motor_controller')

        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.move_robot,
            10
        )

        self.get_logger().info('BerryBot motor controller started')

    def move_robot(self, msg):
        linear = msg.linear.x
        angular = msg.angular.z

        if linear > 0:
            direction = 'FORWARD'
        elif linear < 0:
            direction = 'BACKWARD'
        elif angular > 0:
            direction = 'LEFT'
        elif angular < 0:
            direction = 'RIGHT'
        else:
            direction = 'STOP'

        self.get_logger().info(
            f'{direction} | Linear: {linear} | Angular: {angular}'
        )


def main(args=None):
    rclpy.init(args=args)
    node = MotorController()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
