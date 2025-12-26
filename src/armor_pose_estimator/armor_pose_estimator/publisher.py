# publisher.py
# 读取csv并发布topic的节点，后续实现
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from queue import Queue
from csv import reader
import pkg_resources

class ArmorPosePublisher(Node):
    def __init__(self):
        super().__init__('armor_pose_publisher')
        #创建队列
        self.armor_queue_ = Queue()
        #创建发布者
        self.armor_publisher_ = self.create_publisher(String, 'armor_pose', 10)
        # 获取data的路径（兼容源码和安装后）
        self.data_path_ = pkg_resources.resource_filename('armor_pose_estimator', 'data/data.csv')
        self.date_ = self.read_csv()
        self.timer_ = self.create_timer(0.05, self.publish_next)
        self.index = 0

    def read_csv(self):
        data = []
        with open(self.data_path_, 'r') as file:
            csv_reader = reader(file)
            for row in csv_reader:
                #每行为 left_top_x,left_top_y,left_bottom_x,left_bottom_y,right_bottom_x,right_bottom_y,right_top_x,right_top_y
                coords = [
                    (int(row[0]), int(row[1])),
                    (int(row[2]), int(row[3])),
                    (int(row[4]), int(row[5])),
                    (int(row[6]), int(row[7]))
                ]
                data.append(coords)
        return data
    
    def publish_next(self):
        if self.index < len(self.date_):
            coords = self.date_[self.index]
            msg = String()
            msg.data = str(coords)
            self.armor_publisher_.publish(msg)
            self.get_logger().info(f'Published armor pose: {msg.data}')
            self.index += 1
        else:
            self.get_logger().info('All armor poses have been published.')
            self.timer_.cancel()

    
def main():
    rclpy.init()
    node = ArmorPosePublisher()
    rclpy.spin(node)
    rclpy.shutdown()


