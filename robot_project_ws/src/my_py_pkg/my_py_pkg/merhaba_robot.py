
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node


class MerhabaRobot(Node):

    def __init__(self):
        super().__init__("merhaba_robot")
        self.sayac = 0
        self.get_logger().info("Merhaba dünya")
        self.create_timer(1.0, self.tik)

    def tik(self):
        self.get_logger().info("Merhaba " + str(self.sayac))
        self.sayac += 1


def main(args=None):
    rclpy.init(args=args)
    dugum = MerhabaRobot()
    rclpy.spin(dugum)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
