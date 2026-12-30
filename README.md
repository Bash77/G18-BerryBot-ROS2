# G18 - BerryBot ROS 2 Projesi

Bartın Üniversitesi
BSM450 - Robotik Sistemlere Giriş

## Proje İçeriği

- robot_project_ws: ROS 2 uygulamaları ve BerryBot kontrolü.
- vize_ws: Otonom depo robotu ve Gazebo simülasyonu.

## Gereksinimler

- Ubuntu 24.04
- ROS 2 Jazzy
- Gazebo Harmonic
- RViz2
- Python 3
- Colcon

## Vize Projesinin Derlenmesi

    cd vize_ws
    source /opt/ros/jazzy/setup.bash
    colcon build --cmake-args -DPython3_EXECUTABLE=/usr/bin/python3
    source install/setup.bash

## Simülasyonun Başlatılması

    export ROS_DOMAIN_ID=18
    export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
    ros2 launch berrybot_gorev gorev.launch.xml

## ROS 2 Komutları

    ros2 node list
    ros2 topic list
    ros2 service list
    ros2 topic echo /kurye_durumu
    rqt_graph

## Proje Özellikleri

- Otonom istasyon navigasyonu
- Ultrasonik mesafe ölçümü
- Engel algılama ve otomatik frenleme
- ROS 2 servisleri ve parametreleri
- Özel mesaj ve servis tipleri
- URDF, Xacro, XML ve YAML
- Gazebo ve RViz simülasyonu

## Grup

G18
