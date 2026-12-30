import rclpy
from rclpy.node import Node
from example_interfaces.msg import Int64
from rclpy.executors import ExternalShutdownException


class SayiYayinci(Node):

    def __init__(self):
        super().__init__("sayi_yayinci")

        self.yayinci = self.create_publisher(
            Int64, "/sayi", 10
        )

        self.zamanlayici = self.create_timer(
            1.0, self.yayinla
        )

        self.get_logger().info(
            "Sayı yayıncısı başlatıldı."
        )

    def yayinla(self):
        msg = Int64()
        msg.data = 2
        self.yayinci.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    dugum = SayiYayinci()

    try:
        rclpy.spin(dugum)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        dugum.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
