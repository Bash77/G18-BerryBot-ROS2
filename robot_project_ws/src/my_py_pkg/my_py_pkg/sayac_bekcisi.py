import rclpy
from rclpy.node import Node
from example_interfaces.msg import Int64
from example_interfaces.srv import SetBool


class SayacBekcisi(Node):

    def __init__(self):
        super().__init__("sayac_bekcisi")

        self.bekliyor = False

        self.abone = self.create_subscription(
            Int64,
            "/sayi_toplami",
            self.toplam_geldi,
            10
        )

        self.istemci = self.create_client(
            SetBool,
            "/sayaci_sifirla"
        )

    def toplam_geldi(self, msg):

        if msg.data < 10 or self.bekliyor:
            return

        if not self.istemci.service_is_ready():
            self.get_logger().warning(
                "Servis henüz hazır değil."
            )
            return

        self.get_logger().info(
            f"Toplam {msg.data} oldu, sayaç sıfırlanıyor."
        )

        request = SetBool.Request()
        request.data = True

        self.bekliyor = True

        future = self.istemci.call_async(request)
        future.add_done_callback(self.yanit_geldi)

    def yanit_geldi(self, future):

        try:
            response = future.result()
            self.get_logger().info(response.message)

        except Exception as e:
            self.get_logger().error(str(e))

        finally:
            self.bekliyor = False


def main(args=None):
    rclpy.init(args=args)
    dugum = SayacBekcisi()

    try:
        rclpy.spin(dugum)
    except KeyboardInterrupt:
        pass
    finally:
        dugum.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
