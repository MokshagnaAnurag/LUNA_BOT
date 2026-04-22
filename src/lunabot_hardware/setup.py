# Copyright (c) 2026, Moksh
# All rights reserved.

from setuptools import setup

package_name = 'lunabot_hardware'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Moksh',
    maintainer_email='moksh@example.com',
    description='Hardware interface for LunaBot',
    license='BSD',
    entry_points={
        'console_scripts': [
            'hardware_interface = lunabot_hardware.hardware_interface:main',
        ],
    },
)