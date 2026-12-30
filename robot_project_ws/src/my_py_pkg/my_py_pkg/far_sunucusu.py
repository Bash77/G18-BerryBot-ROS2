
#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from example_interfaces.srv import SetBool
from rclpy.executors import ExternalShutdownException


class FarSunucusuNode(Node):

    def __init__(self):
        super().__init__("far_sunucusu")

        self.farlar_acik_ = False

        self.server_ = self.create_service(
            SetBool,
            "farlari_ayarla",
            self.callback_farlari_ayarla
        )

        self.get_logger().info("Far sunucusu başlatıldı.")

    def callback_farlari_ayarla(
        self,
        request: SetBool.Request,
        response: SetBool.Response
    ):
        if request.data == self.farlar_acik_:
            response.success = False
            response.message = "Farlar zaten bu durumda."
        else:
            self.farlar_acik_ = request.data
            response.success = True

            if request.data:
                response.message = "Farlar açıldı."
            else:
                response.message = "Farlar kapatıldı."

        self.get_logger().info(
            "İstek: " + str(request.data) + " -> " + response.message
        )

        return response


def main(args=None):
    rclpy.init(args=args)
    node = FarSunucusuNode()

    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
