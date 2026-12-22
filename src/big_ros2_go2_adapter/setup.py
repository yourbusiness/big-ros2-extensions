from pathlib import Path

from setuptools import find_packages, setup

package_name = 'big_ros2_go2_adapter'

data_files = [
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
]
for directory in ('config', 'launch', 'description'):
    for path in Path(directory).rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
            data_files.append((str(Path('share') / package_name / path.parent), [str(path)]))

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=data_files,
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='marcuswang',
    maintainer_email='976587939@qq.com',
    description='Go2 Gazebo simulation adapter, robot model, and robot profile.',
    license='Apache-2.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'big_ros2.robot_adapters': [
            'go2_sim = big_ros2_go2_adapter.adapter:describe',
        ],
    },
)
