# Copyright (c) 2026, Moksh
# All rights reserved.

from setuptools import setup

package_name = 'lunabot_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/lunabot_control.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Moksh',
    maintainer_email='moksh@example.com',
    description='Control package for LunaBot - Autonomous Robot for Lunar Habitat Safety & Maintenance',
    license='BSD',
    entry_points={
        'console_scripts': [
            'lunabot_control = lunabot_control.lunabot_control:main',
        ],
    },
)