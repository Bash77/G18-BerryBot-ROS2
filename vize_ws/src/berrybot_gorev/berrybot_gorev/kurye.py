#!/usr/bin/env python3

import math
import statistics

import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from rclpy.qos import qos_profile_sensor_data

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Range
from rcl_interfaces.msg import SetParametersResult

from berrybot_gorev_interfaces.msg import KuryeDurumu
from berrybot_gorev_interfaces.srv import SeferPlanla


class Kurye(Node):

    def __init__(self):
        super().__init__("kurye")
        self.declare_parameter("denetim_etiketi", "")

        # Parametreler
        self.declare_parameter("istasyon_adlari", ["A", "B", "C"])
        self.declare_parameter("istasyon_x", [0.0, 0.0, 0.0])
        self.declare_parameter("istasyon_y", [0.0, 0.0, 0.0])
        self.declare_parameter("pano_yon_derece", [0.0, 0.0, 0.0])
        self.declare_parameter("istasyon_sirasi", ["A", "B", "C"])
        self.declare_parameter("v_max", 0.1)
        self.declare_parameter("v_ust_sinir", 0.2)
        self.declare_parameter("w_max", 1.0)
        self.declare_parameter("varis_toleransi", 0.05)
        self.declare_parameter("yon_toleransi_derece", 5.0)
        self.declare_parameter("bekleme_suresi", 3.0)
        self.declare_parameter("durma_mesafesi", 0.15)
        self.declare_parameter("yavaslama_mesafesi", 0.35)
        self.declare_parameter("durum_hz", 2)

        # Istasyon koordinatlari
        #Burada istasyonların isimlerini, X ve Y koordinatlarını 
        #ve panoların yön açılarını 
        #ROS 2 parametrelerinden okuyarak ilgili değişkenlere atıyoruz.
        adlar = self.param("istasyon_adlari")
        xs = self.param("istasyon_x")
        ys = self.param("istasyon_y")
        yonler = self.param("pano_yon_derece")

        self.istasyonlar = {}
#Burada zip() fonksiyonuyla istasyon isimlerini, X ve Y koordinatlarını ve 
#yön açılarını eşleştirerek bir sözlükte saklıyoruz. 
#math.radians() ile açıları dereceden radyana dönüştürüyoruz. 
#Son olarak S istasyonunu robotun başlangıç ve dönüş noktası olarak ekliyoruz.
        for ad, x, y, yon in zip(adlar, xs, ys, yonler):
            self.istasyonlar[ad] = (
                x, y, math.radians(yon)
            )

        self.istasyonlar["S"] = (0.0, 0.0, 0.0)

        # Robot durumu

    #Burada robotun başlangıç durumunu tanımlıyoruz. 
    #Robotun konumunu, yön açısını, sensörlerin hazır olup olmadığını, 
    #görev durumunu ve teslimat sayısını başlatıyoruz. 
    #Ayrıca parametrelerden görev sırasını okuyup sonuna S noktasını ekliyoruz ve 
    #ölçüm için gerekli değişkenleri hazırlıyoruz.
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.on_mesafe = math.inf

        self.odom_hazir = False
        self.menzil_hazir = False

        self.kip = "bekliyor"
        self.teslim_sayisi = 0
        self.istasyon_olcumu = math.nan

        self.rota = list(self.param("istasyon_sirasi")) + ["S"]
        self.rota_index = 0

        self.olcumler = []
        self.olcum_baslangic = None

        # Abonelikler

        #Burada iki abone oluşturuyoruz. 
        #/odom topic'inden robotun konum ve yön bilgilerini, 
        #/range topic'inden ise engel mesafesini alıyoruz. 
        #Her yeni mesaj geldiğinde ilgili callback 
        #fonksiyonu çalışarak robotun bilgilerini güncelliyor.
        self.odom_abone = self.create_subscription(
            Odometry,
            "/odom",
            self.odom_callback,
            qos_profile_sensor_data
        )

        self.range_abone = self.create_subscription(
            Range,
            "/range",
            self.range_callback,
            qos_profile_sensor_data
        )

        # Yayincilar
        #Burada iki yayıncı oluşturuyoruz. Birinci yayıncı, robotun doğrusal ve 
        #açısal hızlarını Twist mesajı ile /cmd_vel topic'ine yayınlıyor. 
        #İkinci yayıncı ise robotun görev durumunu KuryeDurumu adlı özel mesaj tipiyle 
        #/kurye_durumu topic'ine yayınlıyor.
        self.cmd_pub = self.create_publisher(
            Twist, "/cmd_vel", 10
        )

        self.durum_pub = self.create_publisher(
            KuryeDurumu, "/kurye_durumu", 10
        )

        # Rota servisi
        self.servis = self.create_service(
            SeferPlanla,
            "/sefer_planla",
            self.rota_callback
        )

        # Parametre kontrolu
        self.add_on_set_parameters_callback(
            self.parametre_callback
        )

        # Zamanlayicilar
        self.kontrol_timer = self.create_timer(
            1.0 / 20.0,
            self.kontrol
        )

        self.durum_timer = self.create_timer(
            1.0 / self.param("durum_hz"),
            self.durum_yayinla
        )

        self.get_logger().info(
            f"Kurye baslatildi. Rota: {self.rota}"
        )

    def param(self, ad):
        return self.get_parameter(ad).value

    @staticmethod
    def aci_normalize(aci):
        return math.atan2(
            math.sin(aci),
            math.cos(aci)
        )

    @staticmethod
    def sinirla(deger, alt, ust):
        return max(alt, min(ust, deger))

    def odom_callback(self, msg):
        poz = msg.pose.pose.position
        q = msg.pose.pose.orientation

        self.x = poz.x
        self.y = poz.y

        self.yaw = math.atan2(
            2.0 * (q.w * q.z + q.x * q.y),
            1.0 - 2.0 * (q.y ** 2 + q.z ** 2)
        )

        self.odom_hazir = True

    def range_callback(self, msg):
        self.on_mesafe = msg.range
        self.menzil_hazir = True

        if self.kip == "olcuyor":
            if not math.isnan(msg.range):
                self.olcumler.append(msg.range)

    def hareket(self, v=0.0, w=0.0):
        cmd = Twist()
        cmd.linear.x = float(v)
        cmd.angular.z = float(w)
        self.cmd_pub.publish(cmd)

    def kip_degistir(self, yeni_kip):
        if self.kip != yeni_kip:
            self.kip = yeni_kip
            self.get_logger().info(
                f"Kip: {yeni_kip}"
            )

    def kontrol(self):

        # Sensor verileri gelmeden hareket etme
        if not self.odom_hazir or not self.menzil_hazir:
            self.kip_degistir("bekliyor")
            self.hareket()
            return

        # Tur tamamlandi
        if self.rota_index >= len(self.rota):
            self.kip_degistir("bitti")
            self.hareket()
            return

        hedef = self.rota[self.rota_index]
        hx, hy, pano_yon = self.istasyonlar[hedef]

        v_max = self.param("v_max")
        w_max = self.param("w_max")
        varis_tol = self.param("varis_toleransi")
        yon_tol = math.radians(
            self.param("yon_toleransi_derece")
        )

        # Olcum asamasi
        if self.kip == "olcuyor":
            self.hareket()

            gecen = (
                self.get_clock().now()
                - self.olcum_baslangic
            ).nanoseconds / 1e9

            if gecen >= self.param("bekleme_suresi"):

                if self.olcumler:
                    self.istasyon_olcumu = float(
                        statistics.median(self.olcumler)
                    )
                else:
                    self.istasyon_olcumu = math.nan

                self.teslim_sayisi += 1

                self.get_logger().info(
                    f"Istasyon {hedef}: "
                    f"{self.istasyon_olcumu:.3f} m"
                )

                self.rota_index += 1
                self.olcumler = []
                self.kip_degistir("yolda")

            return

        # Hedefe uzaklik
        dx = hx - self.x
        dy = hy - self.y
        mesafe = math.hypot(dx, dy)

        # Istasyona varildi: panoya hizalan
        if mesafe < varis_tol or self.kip == "hizalaniyor":

            self.kip_degistir("hizalaniyor")

            hata = self.aci_normalize(
                pano_yon - self.yaw
            )

            if abs(hata) > yon_tol:
                w = self.sinirla(
                    2.0 * hata, -w_max, w_max
                )
                self.hareket(0.0, w)
                return

            self.hareket()

            if hedef == "S":
                self.rota_index = len(self.rota)
                self.kip_degistir("bitti")
                return

            self.olcumler = []
            self.istasyon_olcumu = math.nan
            self.olcum_baslangic = self.get_clock().now()
            self.kip_degistir("olcuyor")
            return

        # P kontrol: hedefe dogru ilerle
        hedef_aci = math.atan2(dy, dx)

        aci_hatasi = self.aci_normalize(
            hedef_aci - self.yaw
        )

        w = self.sinirla(
            2.0 * aci_hatasi,
            -w_max,
            w_max
        )

        v = min(v_max, 0.8 * mesafe)

        # 30 dereceden buyuk hata: yerinde don
        if abs(aci_hatasi) > math.radians(30.0):
            v = 0.0

        # Engel kontrolu
        dd = self.param("durma_mesafesi")
        dyavas = self.param("yavaslama_mesafesi")

        if math.isnan(self.on_mesafe) or self.on_mesafe < dd:
            v = 0.0+
            self.kip_degistir("engel")

        else:
            self.kip_degistir("yolda")

            if dd <= self.on_mesafe < dyavas and v > 0.0:
                oran = (
                    (self.on_mesafe - dd)
                    / (dyavas - dd)
                )

                v = min(
                    v_max,
                    max(0.02, v * oran)
                )

        self.hareket(v, w)

    def durum_yayinla(self):
        msg = KuryeDurumu()

        if self.rota_index < len(self.rota):
            msg.siradaki = self.rota[self.rota_index]
        else:
            msg.siradaki = ""

        msg.kip = self.kip
        msg.teslim_sayisi = self.teslim_sayisi
        msg.on_mesafe = float(self.on_mesafe)
        msg.istasyon_olcumu = float(
            self.istasyon_olcumu
        )

        self.durum_pub.publish(msg)

    def rota_callback(self, request, response):

        if not request.istasyonlar:
            response.kabul = False
            response.gerekce = "bos"
            return response

        for ad in request.istasyonlar:
            if ad not in self.istasyonlar or ad == "S":
                response.kabul = False
                response.gerekce = "bilinmeyen"
                return response

        self.hareket()

        self.rota = list(request.istasyonlar) + ["S"]
        self.rota_index = 0
        self.teslim_sayisi = 0
        self.istasyon_olcumu = math.nan
        self.olcumler = []
        self.olcum_baslangic = None

        self.kip_degistir("bekliyor")

        response.kabul = True
        response.gerekce = "tamam"

        self.get_logger().info(
            f"Yeni rota: {self.rota}"
        )

        return response

    def parametre_callback(self, parametreler):

        for p in parametreler:

            if p.name == "v_max":

                ust = self.param("v_ust_sinir")

                if not (0.0 < p.value <= ust):
                    return SetParametersResult(
                        successful=False,
                        reason="v_max izin verilen sinir disinda"
                    )

        return SetParametersResult(successful=True)


def main(args=None):
    rclpy.init(args=args)
    node = Kurye()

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
