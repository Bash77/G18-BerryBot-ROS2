# BSM450 – Robotik Sistemlere Giriş
## Vize Projesi – Grup 18

- Grup: G18
- Robot: bb_karga
- Gazebo dünyası: asi_g2
- ROS 2 dağıtımı: Jazzy
- Görev rotası: S → C → A → B → S

## 1. Gazebo Dünyası

asi_g2.sdf dosyasında depo ortamı, duvarlar,
A, B ve C istasyonları, ölçüm panoları ve
K1, K2 engelleri oluşturulmuştur.

İstasyonlar görsel olarak tanımlanmış, duvarlar,
panolar ve engeller statik modeller olarak eklenmiştir.

## 2. Robot Modeli

Quiz çalışmasında hazırlanan berrybot_description
paketi kullanılmıştır.

Robotun tekerlek yarıçapı 0.025 m, iz genişliği
0.125 m ve ultrasonik sensörün x konumu 0.105 m'dir.

Gazebo köprü yapılandırması asi_g2 dünyasına
ve bb_karga robot modeline uygun hale getirilmiştir.

## 3. Özel Mesaj ve Servis

berrybot_gorev_interfaces paketinde KuryeDurumu.msg
ve SeferPlanla.srv arayüzleri oluşturulmuştur.

KuryeDurumu mesajı robotun hedefini, çalışma kipini,
teslim sayısını ve mesafe ölçümlerini yayınlamaktadır.

SeferPlanla servisi görev rotasının çalışma sırasında
değiştirilmesini sağlamaktadır.

## 4. Menzil Düğümü

menzil_dugumu, /ultrasonik/scan konusundan LaserScan
mesajlarını alarak /range konusunda Range mesajı
yayınlamaktadır.

Geçerli ışınlar arasındaki en küçük mesafe seçilir.
Minimum menzilin altındaki ölçümler -inf, geçerli
ölçüm bulunmaması durumunda +inf olarak yayınlanır.

## 5. Kurye Düğümü

kurye düğümü /odom ve /range verilerini kullanarak
robotun doğrusal ve açısal hızlarını hesaplamaktadır.

Robot C, A ve B istasyonlarına sırasıyla ulaşmış,
panolara yönelmiş, dört saniye boyunca ölçüm toplamış
ve medyan mesafe değerini hesaplamıştır.

Engel mesafesi 0.180 m'nin altına düştüğünde robot
ileri hareketini durdurmuştur. Engel kaldırıldığında
görev otomatik olarak devam etmiştir.

Geçerli rota istekleri kabul edilmiş, boş ve bilinmeyen
istasyon içeren rota istekleri reddedilmiştir.

v_max parametresinin izin verilen üst sınırın üzerinde
değiştirilmesi reddedilmiş ve mevcut değer korunmuştur.

## 6. Launch ve Parametreler

gorev.launch.xml dosyası Gazebo ortamını, robotu,
menzil_dugumu ve kurye düğümlerini başlatmaktadır.

Parametreler gorev.yaml dosyasından okunmaktadır.
Her iki görev düğümünde use_sim_time etkinleştirilmiştir.

## 7. Hesaplamalar ve Deney Sonuçları

### 7.1 Maksimum Tekerlek Açısal Hızı

v_max = 0.120 m/s
r = 0.025 m

omega = v_max / r
omega = 0.120 / 0.025 = 4.800 rad/s

### 7.2 Yerinde Dönüş

w_max = 1.000 rad/s
L = 0.125 m

Sağ tekerlek:
omega_sag = w_max * L / (2 * r)
omega_sag = 2.500 rad/s

Sol tekerlek:
omega_sol = -2.500 rad/s

### 7.3 Beklenen Pano Mesafeleri

Ultrasonik sensörün robot merkezine göre
ileri yöndeki konumu 0.105 m'dir.

A: 0.420 - 0.105 = 0.315 m
B: 0.500 - 0.105 = 0.395 m
C: 0.480 - 0.105 = 0.375 m

### 7.4 Ölçülen Pano Mesafeleri

| İstasyon | Beklenen (m) | Ölçülen (m) | Mutlak hata (m) |
|----------|--------------|-------------|----------------|
| A | 0.315 | 0.365910 | 0.050910 |
| B | 0.395 | 0.418073 | 0.023073 |
| C | 0.375 | 0.391592 | 0.016592 |

Beklenen ve ölçülen mesafeler arasındaki farkların
olası nedenleri varış toleransı, yön toleransı,
robotun son konumu ve sensör geometrisidir.

### 7.5 Engel ve Frenleme Testi

Robot, C istasyonuna ilerlerken önüne eklenen engeli
algılamış ve engel kipine geçmiştir.

Engel kipinde kaydedilen en küçük sonlu mesafe
0.178795 m'dir.

Engel kipiyle eşleştirilen 7879 hız mesajının
7878 tanesinde doğrusal ileri hız sıfırdır.
Bir mesajda 0.120 m/s hız görülmüştür. Bu değer,
kip geçişi ve farklı yayın frekanslarından kaynaklanmış
olabilir.

Engel kaldırıldıktan sonra robot otomatik olarak
yoluna devam etmiş ve üç teslimatı tamamlamıştır.

### 7.6 Rosbag Kaydı

Kayıt tarihi: 21.12.2026
Kayıt süresi: 1187.894 saniye
Dosya boyutu: 22.7 MiB
Toplam mesaj sayısı: 58741

Kaydedilen konular:

- /odom: 25764 mesaj
- /range: 10306 mesaj
- /ultrasonik/scan: 10306 mesaj
- /cmd_vel: 10304 mesaj
- /kurye_durumu: 2061 mesaj

Son görev kipi: bitti
Toplam teslim sayısı: 3

### 7.7 Simülasyon ve Gerçek Robot Güvenliği

Simülasyonda frenleme kararı kurye düğümü tarafından
verilmektedir. Gerçek robotta ise güvenlik amacıyla
engel algılama ve acil durdurma mekanizması robot
üzerinde çalışmalı, ağ bağlantısından bağımsız
olmalıdır.

## Sonuç

Robot belirlenen istasyonları sırasıyla ziyaret etmiş,
pano mesafelerini ölçmüş, engel karşısında durmuş,
engel kaldırıldığında görevine devam etmiş ve başlangıç
noktasına dönerek görevini tamamlamıştır.

teker_vmax: 4.800
teker_wmax_sag: 2.500
teker_wmax_sol: -2.500
pano_beklenen: A 0.315 B 0.395 C 0.375
pano_olculen: A 0.365910 B 0.418073 C 0.391592
durma_min: 0.178795
