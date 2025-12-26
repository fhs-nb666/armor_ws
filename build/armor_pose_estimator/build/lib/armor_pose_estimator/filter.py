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
        # 状态向量 [x, y, z, yaw, vx, vy, vz, vyaw]
        self.ekf = ExtendedKalmanFilter(dim_x=8, dim_z=4)
        self.ekf.x = np.zeros(8)
        self.ekf.P = np.eye(8)
        self.ekf.R = np.eye(4)
        self.ekf.Q = np.eye(8) * 0.001
        self.ekf.R = np.eye(4) * 0.1
        self.ekf.hx = self.hx
        self.predict_pub = self.create_publisher(Float32MultiArray, 'armor_pose_predict', 10)
        self.last_obs = np.zeros(4)

    def hx(self, x):
        # 观测函数，只观测位置和yaw
        return x[:4]

    def HJacobian_at(self, x):
        # 观测矩阵Jacobian，前4行是单位阵，后面全0
        H = np.zeros((4, 8))
        H[0, 0] = 1
        H[1, 1] = 1
        H[2, 2] = 1
        H[3, 3] = 1
        return H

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
        dt = 0.05  # 假设20Hz
        self.ekf.F = np.eye(8)
        self.ekf.F[0, 4] = dt
        self.ekf.F[1, 5] = dt
        self.ekf.F[2, 6] = dt
        self.ekf.F[3, 7] = dt
        # 自动初始化速度状态为观测差分
        if hasattr(self, 'last_obs'):
            self.ekf.x[4] = (z_meas[0] - self.last_obs[0]) / dt
            self.ekf.x[5] = (z_meas[1] - self.last_obs[1]) / dt
            self.ekf.x[6] = (z_meas[2] - self.last_obs[2]) / dt
            self.ekf.x[7] = (z_meas[3] - self.last_obs[3]) / dt
        self.last_obs = z_meas.copy()
        self.ekf.predict()
        self.ekf.update(z_meas, self.HJacobian_at, self.hx)
        # 发布滤波结果（位置和yaw）
        out = Float32MultiArray()
        out.data = [float(v) for v in np.array(self.ekf.x).flatten()[:4]]
        self.publisher.publish(out)
        self.get_logger().info(f'Filtered: {out.data}')
        # 预测未来10步
        pred = self.ekf.x.copy()
        for _ in range(10):
            pred[0] += pred[4] * dt
            pred[1] += pred[5] * dt
            pred[2] += pred[6] * dt
            pred[3] += pred[7] * dt
        pred_out = Float32MultiArray()
        pred_out.data = [float(v) for v in pred[:4]]
        self.predict_pub.publish(pred_out)
        self.get_logger().info(f'Predicted: {pred_out.data}')

def main():
    rclpy.init()
    node = ArmorEKF()
    rclpy.spin(node)
    rclpy.shutdown()