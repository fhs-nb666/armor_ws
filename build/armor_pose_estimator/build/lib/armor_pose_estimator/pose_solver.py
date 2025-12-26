import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import numpy as np
import cv2 


ARMOR_WIDTH = 0.135 
LIGHTBAR_LENGTH = 0.055

object_points = np.array([
    [-ARMOR_WIDTH / 2, -LIGHTBAR_LENGTH / 2, 0],
    [-ARMOR_WIDTH / 2,  LIGHTBAR_LENGTH / 2, 0], 
    [ ARMOR_WIDTH / 2,  LIGHTBAR_LENGTH / 2, 0],  
    [ ARMOR_WIDTH / 2, -LIGHTBAR_LENGTH / 2, 0],  
], dtype=np.float32)    


class PoseSoler(Node):
    # 进行装甲板解算
    def __init__(self):
        super().__init__('pose_solver')
        self.subscription = self.create_subscription(
            String,
            'armor_pose',
            self.armor_callback,
            10
        )
        from geometry_msgs.msg import Pose
        from std_msgs.msg import Float32MultiArray
        self.pose_pub = self.create_publisher(Pose, 'armor_pose_pnp', 10)
        self.pose_true_pub = self.create_publisher(Float32MultiArray, 'armor_pose_true', 10)
        self.camera_matrix = np.array([
            [1286.307063384126, 0, 645.34450819155256],
            [0, 1288.1400736562441, 483.6163720308021],
            [0, 0, 1]
        ], dtype=np.float32)
        self.dist_coeffs = np.array([
            -0.47562935060124745, 0.21831745829617311, 0.0004957613589406044, -0.00034617769548693592, 0
        ], dtype=np.float32)

    def armor_callback(self, msg):
        self.get_logger().info(f'Received armor pose: {msg.data}')
        coords = eval(msg.data)
        img_points = np.array(coords, dtype=np.float32)
        success, rvec, tvec = self.solve_pnp(img_points)
        if success:
            self.get_logger().info(f'PnP解算成功: tvec={tvec.ravel()}, rvec={rvec.ravel()}')
            from geometry_msgs.msg import Pose
            from std_msgs.msg import Float32MultiArray
            pose_msg = Pose()
            pose_msg.position.x = float(tvec[0])
            pose_msg.position.y = float(tvec[1])
            pose_msg.position.z = float(tvec[2])
            # rvec转四元数
            import tf_transformations
            rmat, _ = cv2.Rodrigues(rvec)
            quat = tf_transformations.quaternion_from_matrix(np.vstack((np.hstack((rmat, np.array([[0],[0],[0]]))), [0,0,0,1])))
            pose_msg.orientation.x = float(quat[0])
            pose_msg.orientation.y = float(quat[1])
            pose_msg.orientation.z = float(quat[2])
            pose_msg.orientation.w = float(quat[3])
            self.pose_pub.publish(pose_msg)
            # 计算yaw
            yaw = np.arctan2(2.0*(quat[3]*quat[2] + quat[0]*quat[1]), 1.0-2.0*(quat[1]**2 + quat[2]**2))
            pose_true = Float32MultiArray()
            pose_true.data = [float(tvec[0]), float(tvec[1]), float(tvec[2]), float(yaw)]
            self.pose_true_pub.publish(pose_true)
        else:
            self.get_logger().warn('PnP解算失败')

    def solve_pnp(self, img_points):
        try:
            retval, rvec, tvec = cv2.solvePnP(object_points, img_points, self.camera_matrix, self.dist_coeffs)
            return True, rvec, tvec
        except Exception as e:
            self.get_logger().error(f'PnP解算异常: {e}')
            return False, None, None

def main():
    rclpy.init()
    node = PoseSoler()
    rclpy.spin(node)
    rclpy.shutdown()
