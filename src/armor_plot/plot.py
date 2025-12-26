import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import matplotlib.pyplot as plt
import numpy as np
import matplotlib

matplotlib.use('TkAgg')

class RealTimePlot(Node):
	def __init__(self, node_name):
		super().__init__(node_name)
		self.subscription = self.create_subscription(
			Float32MultiArray,
			'armor_pose_ekf',
			self.ekf_callback,
			10
		)
		self.xs, self.ys, self.zs, self.yaws = [], [], [], []
		plt.ion()
		self.fig, self.axs = plt.subplots(2,2,figsize=(12,8))

	def ekf_callback(self, msg):
		data = msg.data
		self.xs.append(data[0])
		self.ys.append(data[1])
		self.zs.append(data[2])
		self.yaws.append(data[3])
		self.update_plot()

	def update_plot(self):
		t = np.arange(len(self.xs))
		self.axs[0,0].cla()
		self.axs[0,0].plot(t, self.xs, label='x')
		self.axs[0,0].legend()
		self.axs[0,0].set_xlabel('Frame')
		self.axs[0,0].set_ylabel('x')

		self.axs[0,1].cla()
		self.axs[0,1].plot(t, self.ys, label='y')
		self.axs[0,1].legend()
		self.axs[0,1].set_xlabel('Frame')
		self.axs[0,1].set_ylabel('y')

		self.axs[1,0].cla()
		self.axs[1,0].plot(t, self.zs, label='z')
		self.axs[1,0].legend()
		self.axs[1,0].set_xlabel('Frame')
		self.axs[1,0].set_ylabel('z')

		self.axs[1,1].cla()
		self.axs[1,1].plot(t, self.yaws, label='yaw')
		self.axs[1,1].legend()
		self.axs[1,1].set_xlabel('Frame')
		self.axs[1,1].set_ylabel('yaw')

		plt.tight_layout()
		plt.pause(0.01)

def main():
	rclpy.init()
	node = RealTimePlot('armor_plot')
	try:
		rclpy.spin(node)
	except KeyboardInterrupt:
		pass
	plt.ioff()
	plt.show()
	rclpy.shutdown()

if __name__ == '__main__':
	main()
