import rclpy
from rclpy.node import Node
from example_interfaces.msg import Int64
from example_interfaces.srv import SetBool


class SayiSayaci(Node):

    def __init__(self):
        super().__init__("sayi_sayaci")

        self.sayac = 0

        self.abone = self.create_subscription(
            Int64, "/sayi", self.sayi_geldi, 10
        )

        self.yayinci = self.create_publisher(
            Int64, "/sayi_toplami", 10
        )

        self.servis = self.create_service(
            SetBool,
            "/sayaci_sifirla",
            self.sayaci_sifirla
        )

    def sayi_geldi(self, msg):
        self.sayac += msg.data

        yeni_msg = Int64()
        yeni_msg.data = self.sayac

        self.yayinci.publish(yeni_msg)

    def sayaci_sifirla(self, request, response):

        if request.data:
            self.sayac = 0
            response.success = True
            response.message = "Sayaç sıfırlandı"

        else:
            response.success = False
            response.message = "Sayaç sıfırlanmadı"

        return response


def main(args=None):
    rclpy.init(args=args)
    dugum = SayiSayaci()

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
