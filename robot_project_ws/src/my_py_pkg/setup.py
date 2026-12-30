
from setuptools import find_packages, setup

package_name = 'my_py_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='bashka',
    maintainer_email='bashka@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'hello_robot = my_py_pkg.hello_robot:main',
            'move_robot = my_py_pkg.move_robot:main',
            'merhaba = my_py_pkg.merhaba_robot:main',
            'sayi_yayinci = my_py_pkg.sayi_yayinci:main',
            'sayi_sayaci = my_py_pkg.sayi_sayaci:main',
            'sayac_bekcisi = my_py_pkg.sayac_bekcisi:main',
        ],
    },
)

