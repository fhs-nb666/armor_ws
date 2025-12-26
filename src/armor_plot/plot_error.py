import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, String
import matplotlib.pyplot as plt
import numpy as np
import matplotlib
matplotlib.use('TkAgg')

# 你需要保证pose_solver节点发布了原始PnP解算结果到armor_pose_true（Float32MultiArray），否则请在pose_solver里加一行发布代码。
# 这里假设 armor_pose_true 是 [x, y, z, yaw]，armor_pose_ekf 是滤波后 [x, y, z, yaw]

class ErrorPlot(Node):
    def __init__(self, node_name):
        super().__init__(node_name)
        self.sub_true = self.create_subscription(
            Float32MultiArray, 'armor_pose_true', self.true_callback, 10)
        self.sub_ekf = self.create_subscription(
            Float32MultiArray, 'armor_pose_ekf', self.ekf_callback, 10)
        self.x_true, self.y_true, self.z_true, self.yaw_true = [], [], [], []
        self.x_ekf, self.y_ekf, self.z_ekf, self.yaw_ekf = [], [], [], []
        plt.ion()
        self.fig, self.axs = plt.subplots(2,2,figsize=(12,8))

    def true_callback(self, msg):
        data = msg.data
        self.x_true.append(data[0])
        self.y_true.append(data[1])
        self.z_true.append(data[2])
        self.yaw_true.append(data[3])
        self.update_plot()

    def ekf_callback(self, msg):
        data = msg.data
        self.x_ekf.append(data[0])
        self.y_ekf.append(data[1])
        self.z_ekf.append(data[2])
        self.yaw_ekf.append(data[3])
        self.update_plot()

    def update_plot(self):
        t = np.arange(len(self.x_true))
        # 只在数据长度一致时画误差
        if len(self.x_true) == len(self.x_ekf):
            error_x = np.array(self.x_ekf) - np.array(self.x_true)
            error_y = np.array(self.y_ekf) - np.array(self.y_true)
            error_z = np.array(self.z_ekf) - np.array(self.z_true)
            error_yaw = np.array(self.yaw_ekf) - np.array(self.yaw_true)
            self.axs[0,0].cla()
            self.axs[0,0].plot(t, error_x, label='x error')
            self.axs[0,0].legend()
            self.axs[0,0].set_xlabel('Frame')
            self.axs[0,0].set_ylabel('x error')

            self.axs[0,1].cla()
            self.axs[0,1].plot(t, error_y, label='y error')
            self.axs[0,1].legend()
            self.axs[0,1].set_xlabel('Frame')
            self.axs[0,1].set_ylabel('y error')

            self.axs[1,0].cla()
            self.axs[1,0].plot(t, error_z, label='z error')
            self.axs[1,0].legend()
            self.axs[1,0].set_xlabel('Frame')
            self.axs[1,0].set_ylabel('z error')

            self.axs[1,1].cla()
            self.axs[1,1].plot(t, error_yaw, label='yaw error')
            self.axs[1,1].legend()
            self.axs[1,1].set_xlabel('Frame')
            self.axs[1,1].set_ylabel('yaw error')

            plt.tight_layout()
            plt.pause(0.01)

def main():
    rclpy.init()
    node = ErrorPlot('armor_plot_error')
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    plt.ioff()
    plt.show()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
