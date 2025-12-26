import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from queue import Queue
import time
import threading

class ArmorPoseSubscriber(Node):
    def __init__(self, node_name):
        super().__init__(node_name)
        # 创建队列
        self.armor_queue_ = Queue()
        # 创建订阅者
        self.armor_subscriber_ = self.create_subscription(
            String,
            'armor_pose',
            self.armor_callback,
            10
        )
        self.speech_thread_ = threading.Thread(target=self.process_armor_poses)
        self.speech_thread_.start()
    
    def armor_callback(self, msg):
        self.get_logger().info(f'Received armor pose: {msg.data}')
        self.armor_queue_.put(msg.data)
        while not self.armor_queue_.empty():
            pose = self.armor_queue_.get()
            self.get_logger().info(f'Processing armor pose from queue: {pose}')

    def process_armor_poses(self):
        while rclpy.ok():
            if not self.armor_queue_.empty():
                pose = self.armor_queue_.get()
                self.get_logger().info(f'Processing armor pose in thread: {pose}')
            time.sleep(0.1)
        
def main():
    rclpy.init()
    node = ArmorPoseSubscriber('armor_pose_subscriber')
    rclpy.spin(node)
    rclpy.shutdown()
