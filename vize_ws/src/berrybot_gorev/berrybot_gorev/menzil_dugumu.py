#!/usr/bin/env python3

import math

import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan, Range


class MenzilDugumu(Node):

    def __init__(self):
        super().__init__("menzil_dugumu")

        self.declare_parameter("min_menzil", 0.02)
        self.declare_parameter("max_menzil", 2.0)
        self.declare_parameter("gorus_acisi", 0.2618)

        self.yayinci = self.create_publisher(
            Range,
            "/range",
            qos_profile_sensor_data
        )

        self.abone = self.create_subscription(
            LaserScan,
            "/ultrasonik/scan",
            self.scan_callback,
            qos_profile_sensor_data
        )

        self.get_logger().info("Menzil dugumu baslatildi.")

    def scan_callback(self, msg):

        min_menzil = self.get_parameter("min_menzil").value
        max_menzil = self.get_parameter("max_menzil").value
        gorus_acisi = self.get_parameter("gorus_acisi").value

        # REP 117: Menzilden daha yakin engel
        if any(r < min_menzil for r in msg.ranges):
            mesafe = -math.inf

        else:
            gecerli = [
                r for r in msg.ranges
                if min_menzil <= r <= max_menzil
            ]

            if gecerli:
                mesafe = min(gecerli)
            else:
                mesafe = math.inf

        sonuc = Range()

        sonuc.header = msg.header
        sonuc.radiation_type = Range.ULTRASOUND
        sonuc.field_of_view = gorus_acisi
        sonuc.min_range = min_menzil
        sonuc.max_range = max_menzil
        sonuc.range = mesafe

        self.yayinci.publish(sonuc)


def main(args=None):
    rclpy.init(args=args)
    node = MenzilDugumu()

    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        try:
            node.destroy_node()
            rclpy.try_shutdown()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
