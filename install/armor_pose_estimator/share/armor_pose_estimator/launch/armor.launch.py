from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='armor_pose_estimator',
            executable='publisher',
            name='armor_publisher',
            output='screen'
        ),
        Node(
            package='armor_pose_estimator',
            executable='pose_solver',
            name='armor_pose_solver',
            output='screen'
        ),
        Node(
            package='armor_pose_estimator',
            executable='filter',
            name='armor_ekf',
            output='screen'
        ),
    ])
