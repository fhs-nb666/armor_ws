import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import matplotlib.pyplot as plt
import numpy as np
import matplotlib
matplotlib.use('TkAgg')

class ComparePlot(Node):
    def __init__(self, node_name):
        super().__init__(node_name)
        self.sub_ekf = self.create_subscription(
            Float32MultiArray, 'armor_pose_ekf', self.ekf_callback, 10)
        self.sub_pred = self.create_subscription(
            Float32MultiArray, 'armor_pose_predict', self.pred_callback, 10)
        self.sub_true = self.create_subscription(
            Float32MultiArray, 'armor_pose_true', self.true_callback, 10)
        self.x_ekf, self.y_ekf, self.z_ekf, self.yaw_ekf = [], [], [], []
        self.x_pred, self.y_pred, self.z_pred, self.yaw_pred = [], [], [], []
        self.x_true, self.y_true, self.z_true, self.yaw_true = [], [], [], []
        plt.ion()
        self.fig, self.axs = plt.subplots(2,2,figsize=(12,8))

    def ekf_callback(self, msg):
        data = msg.data
        self.x_ekf.append(data[0])
        self.y_ekf.append(data[1])
        self.z_ekf.append(data[2])
        self.yaw_ekf.append(data[3])
        self.update_plot()

    def pred_callback(self, msg):
        data = msg.data
        self.x_pred.append(data[0])
        self.y_pred.append(data[1])
        self.z_pred.append(data[2])
        self.yaw_pred.append(data[3])
        self.update_plot()

    def true_callback(self, msg):
        data = msg.data
        self.x_true.append(data[0])
        self.y_true.append(data[1])
        self.z_true.append(data[2])
        self.yaw_true.append(data[3])
        self.update_plot()

    def update_plot(self):
        t = np.arange(len(self.x_ekf))
        # x
        self.axs[0,0].cla()
        if len(self.x_true) == len(self.x_ekf):
            self.axs[0,0].plot(t, self.x_true, 'k-', label='True')
        self.axs[0,0].plot(t, self.x_ekf, 'b-', label='EKF')
        if len(self.x_pred) == len(self.x_ekf):
            self.axs[0,0].plot(t, self.x_pred, 'r-', label='Predicted')
        self.axs[0,0].legend(title='x', loc='upper right')
        self.axs[0,0].set_xlabel('Frame')
        self.axs[0,0].set_ylabel('x')
        # y
        self.axs[0,1].cla()
        if len(self.y_true) == len(self.y_ekf):
            self.axs[0,1].plot(t, self.y_true, 'k-', label='True')
        self.axs[0,1].plot(t, self.y_ekf, 'b-', label='EKF')
        if len(self.y_pred) == len(self.y_ekf):
            self.axs[0,1].plot(t, self.y_pred, 'r-', label='Predicted')
        self.axs[0,1].legend(title='y', loc='upper right')
        self.axs[0,1].set_xlabel('Frame')
        self.axs[0,1].set_ylabel('y')
        # z
        self.axs[1,0].cla()
        if len(self.z_true) == len(self.z_ekf):
            self.axs[1,0].plot(t, self.z_true, 'k-', label='True')
        self.axs[1,0].plot(t, self.z_ekf, 'b-', label='EKF')
        if len(self.z_pred) == len(self.z_ekf):
            self.axs[1,0].plot(t, self.z_pred, 'r-', label='Predicted')
        self.axs[1,0].legend(title='z', loc='upper right')
        self.axs[1,0].set_xlabel('Frame')
        self.axs[1,0].set_ylabel('z')
        # yaw
        self.axs[1,1].cla()
        if len(self.yaw_true) == len(self.yaw_ekf):
            self.axs[1,1].plot(t, self.yaw_true, 'k-', label='True')
        self.axs[1,1].plot(t, self.yaw_ekf, 'b-', label='EKF')
        if len(self.yaw_pred) == len(self.yaw_ekf):
            self.axs[1,1].plot(t, self.yaw_pred, 'r-', label='Predicted')
        self.axs[1,1].legend(title='yaw', loc='upper right')
        self.axs[1,1].set_xlabel('Frame')
        self.axs[1,1].set_ylabel('yaw')
        plt.tight_layout()
        plt.pause(0.01)

def main():
    rclpy.init()
    node = ComparePlot('armor_plot_compare')
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    plt.ioff()
    plt.show()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
