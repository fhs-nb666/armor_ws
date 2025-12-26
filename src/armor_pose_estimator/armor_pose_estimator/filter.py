import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Pose
from std_msgs.msg import Float32MultiArray
from filterpy.kalman import ExtendedKalmanFilter
import numpy as np

class ArmorEKF(Node):
    def __init__(self):
        super().__init__('armor_ekf')
        self.subscription = self.create_subscription(
            Pose,
            'armor_pose_pnp',  # 与pose_solver发布的topic保持一致
            self.pose_callback,
            10
        )
        self.publisher = self.create_publisher(Float32MultiArray, 'armor_pose_ekf', 10)
        # 状态向量 [x, y, z, yaw]
        self.ekf = ExtendedKalmanFilter(dim_x=4, dim_z=4)
        self.ekf.x = np.zeros(4)
        self.ekf.P = np.eye(4)
        self.ekf.R = np.eye(4)
        self.ekf.Q = np.eye(4) * 0.01
        self.ekf.hx = self.hx

    def hx(self, x):
        # 观测函数，直接输出状态
        return x

    def HJacobian_at(self, x):
        # 观测矩阵Jacobian
        return np.eye(4)

    def pose_callback(self, msg):
        # 从Pose消息中提取x, y, z, yaw
        x = msg.position.x
        y = msg.position.y
        z = msg.position.z
        # 四元数转yaw
        q = msg.orientation
        yaw = np.arctan2(2.0*(q.w*q.z + q.x*q.y), 1.0-2.0*(q.y*q.y + q.z*q.z))
        z_meas = np.array([x, y, z, yaw])
        # 数据范围检查与日志
        self.get_logger().info(f'Input: x={x}, y={y}, z={z}, yaw={yaw}')
        if abs(x) > 10000 or abs(y) > 10000 or abs(z) > 10000:
            self.get_logger().warn(f'Input position out of range: x={x}, y={y}, z={z}')
        # EKF预测与更新
        self.ekf.predict()
        self.ekf.update(z_meas, self.HJacobian_at, self.HJacobian_at)
        # 发布滤波结果
        out = Float32MultiArray()
        out.data = [float(v) for v in np.array(self.ekf.x).flatten()[:4]]
        self.publisher.publish(out)
        self.get_logger().info(f'Filtered: {out.data}')

def main():
    rclpy.init()
    node = ArmorEKF()
    rclpy.spin(node)
    rclpy.shutdown()