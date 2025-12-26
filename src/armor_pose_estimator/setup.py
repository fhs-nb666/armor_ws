from setuptools import find_packages, setup

package_name = 'armor_pose_estimator'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    include_package_data=True,
    package_data={
        'armor_pose_estimator': ['data/data.csv'],
    },
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/armor.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='fhs',
    maintainer_email='2316287884@qq.com',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'publisher = armor_pose_estimator.publisher:main',
            'subscriber = armor_pose_estimator.subscriber:main',
            'pose_solver = armor_pose_estimator.pose_solver:main',
            'filter = armor_pose_estimator.filter:main',
        ],
    },
)
