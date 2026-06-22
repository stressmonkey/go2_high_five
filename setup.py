"""Setup file for the go2_high_five package."""

import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'go2_high_five'

setup(
    name='go2_high_five',
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name],
        ),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/action', ['action/HighFive.action']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Jamie',
    maintainer_email='20085563@tafe.wa.edu.au',
    description='ROS2 high five action package for the Unitree GO2 robot',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'high_five_demo = scripts.high_five_demo:main',
            'high_five_server = go2_high_five.high_five_server:main',
            'high_five_client = scripts.high_five_client:main',
            'integration_test = scripts.integration_test:main',
        ],
    },
)
