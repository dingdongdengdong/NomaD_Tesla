# ROS2
import rclpy
from rclpy.node import Node
import yaml
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Joy
from std_msgs.msg import Bool
from topic_names import JOY_BUMPER_TOPIC

vel_msg = Twist()
CONFIG_PATH = "../config/robot.yaml"
with open(CONFIG_PATH, "r") as f:
    robot_config = yaml.safe_load(f)
MAX_V = 0.4
MAX_W = 0.8
VEL_TOPIC = robot_config["vel_teleop_topic"]
JOY_CONFIG_PATH = "../config/joystick.yaml"
with open(JOY_CONFIG_PATH, "r") as f:
    joy_config = yaml.safe_load(f)
DEADMAN_SWITCH = joy_config["deadman_switch"]  # button index
LIN_VEL_BUTTON = joy_config["lin_vel_button"]
ANG_VEL_BUTTON = joy_config["ang_vel_button"]
RATE = 9
# Publishers will be created in the node class
button = None
bumper = False


def callback_joy(data: Joy):
    """Callback function for the joystick subscriber"""
    global vel_msg, button, bumper
    button = data.buttons[DEADMAN_SWITCH]
    bumper_button = data.buttons[DEADMAN_SWITCH - 1]
    if button is not None:  # hold down the dead-man switch to teleop the robot
        vel_msg.linear.x = MAX_V * data.axes[LIN_VEL_BUTTON]
        vel_msg.angular.z = MAX_W * data.axes[ANG_VEL_BUTTON]
    else:
        vel_msg = Twist()
    if bumper_button is not None:
        bumper = bool(data.buttons[DEADMAN_SWITCH - 1])
    else:
        bumper = False


class JoyTeleopNode(Node):
    def __init__(self):
        super().__init__('joy_teleop')
        
        self.vel_pub = self.create_publisher(Twist, VEL_TOPIC, 1)
        self.bumper_pub = self.create_publisher(Bool, JOY_BUMPER_TOPIC, 1)
        self.joy_sub = self.create_subscription(Joy, "joy", callback_joy, 1)
        self.timer = self.create_timer(1.0/RATE, self.timer_callback)
        print("Registered with master node. Waiting for joystick input...")
        
    def timer_callback(self):
        global button, vel_msg, bumper
        if button:
            print(f"Teleoperating the robot:\n {vel_msg}")
            self.vel_pub.publish(vel_msg)
        bumper_msg = Bool()
        bumper_msg.data = bumper
        self.bumper_pub.publish(bumper_msg)
        if bumper:
            print("Bumper pressed!")

def main():
    rclpy.init()
    joy_teleop_node = JoyTeleopNode()
    rclpy.spin(joy_teleop_node)
    joy_teleop_node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
