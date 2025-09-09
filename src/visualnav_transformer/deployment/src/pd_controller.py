from typing import Tuple

import numpy as np

# ROS2
import rclpy
from rclpy.node import Node
import yaml
from geometry_msgs.msg import Twist
from ros_data import ROSData
from std_msgs.msg import Bool, Float32MultiArray
from topic_names import REACHED_GOAL_TOPIC, WAYPOINT_TOPIC
from utils import clip_angle

# CONSTS
CONFIG_PATH = "../config/robot.yaml"
with open(CONFIG_PATH, "r") as f:
    robot_config = yaml.safe_load(f)
MAX_V = robot_config["max_v"]
MAX_W = robot_config["max_w"]
VEL_TOPIC = robot_config["vel_navi_topic"]
DT = 1 / robot_config["frame_rate"]
RATE = 9
EPS = 1e-8
WAYPOINT_TIMEOUT = 1  # seconds # TODO: tune this
FLIP_ANG_VEL = np.pi / 4

# GLOBALS
vel_msg = Twist()
waypoint = ROSData(WAYPOINT_TIMEOUT, name="waypoint")
reached_goal = False
reverse_mode = False
current_yaw = None


def clip_angle(theta) -> float:
    """Clip angle to [-pi, pi]"""
    theta %= 2 * np.pi
    if -np.pi < theta < np.pi:
        return theta
    return theta - 2 * np.pi


def pd_controller(waypoint: np.ndarray) -> Tuple[float]:
    """PD controller for the robot"""
    assert (
        len(waypoint) == 2 or len(waypoint) == 4
    ), "waypoint must be a 2D or 4D vector"
    if len(waypoint) == 2:
        dx, dy = waypoint
    else:
        dx, dy, hx, hy = waypoint
    # this controller only uses the predicted heading if dx and dy near zero
    if len(waypoint) == 4 and np.abs(dx) < EPS and np.abs(dy) < EPS:
        v = 0
        w = clip_angle(np.arctan2(hy, hx)) / DT
    elif np.abs(dx) < EPS:
        v = 0
        w = np.sign(dy) * np.pi / (2 * DT)
    else:
        v = dx / DT
        w = np.arctan(dy / dx) / DT
    v = np.clip(v, 0, MAX_V)
    w = np.clip(w, -MAX_W, MAX_W)
    return v, w


def callback_drive(waypoint_msg: Float32MultiArray):
    """Callback function for the waypoint subscriber"""
    global vel_msg
    print("seting waypoint")
    waypoint.set(waypoint_msg.data)


def callback_reached_goal(reached_goal_msg: Bool):
    """Callback function for the reached goal subscriber"""
    global reached_goal
    reached_goal = reached_goal_msg.data


class PDControllerNode(Node):
    def __init__(self):
        super().__init__('pd_controller')
        global vel_msg, reverse_mode
        
        self.waypoint_sub = self.create_subscription(
            Float32MultiArray, WAYPOINT_TOPIC, callback_drive, 1
        )
        self.reached_goal_sub = self.create_subscription(
            Bool, REACHED_GOAL_TOPIC, callback_reached_goal, 1
        )
        self.vel_out = self.create_publisher(Twist, VEL_TOPIC, 1)
        self.timer = self.create_timer(1.0/RATE, self.timer_callback)
        print("Registered with master node. Waiting for waypoints...")
        
    def timer_callback(self):
        global vel_msg, reached_goal, waypoint, reverse_mode
        vel_msg = Twist()
        if reached_goal:
            self.vel_out.publish(vel_msg)
            print("Reached goal! Stopping...")
            rclpy.shutdown()
            return
        elif waypoint.is_valid(verbose=True):
            v, w = pd_controller(waypoint.get())
            if reverse_mode:
                v *= -1
            vel_msg.linear.x = v
            vel_msg.angular.z = w
            print(f"publishing new vel: {v}, {w}")
        self.vel_out.publish(vel_msg)


def main():
    rclpy.init()
    pd_controller_node = PDControllerNode()
    rclpy.spin(pd_controller_node)
    pd_controller_node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
