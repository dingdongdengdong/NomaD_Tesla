#!/usr/bin/env python3
"""
ODrive Bridge Node for ODrive 3.6
Converts /cmd_vel Twist messages to ODrive motor commands
"""

try:
    import rclpy
    from rclpy.node import Node
    from geometry_msgs.msg import Twist
except ImportError as e:
    print(f"ROS2 import error: {e}")
    print("Make sure ROS2 is installed and sourced")
    exit(1)

try:
    import odrive
except ImportError as e:
    print(f"ODrive import error: {e}")
    print("Install ODrive library: pip install --upgrade odrive")
    exit(1)

import math
import yaml
import time

class ODriveBridge(Node):
    def __init__(self):
        super().__init__('odrive_bridge')
        
        # Load robot configuration
        try:
            with open('config/robot.yaml', 'r') as f:
                config = yaml.safe_load(f)
        except:
            self.get_logger().warn("Could not load robot.yaml, using defaults")
            config = {}
            
        # Robot parameters
        self.wheel_base = config.get('wheel_base', 0.5)  # meters
        self.wheel_radius = config.get('wheel_radius', 0.1)  # meters
        self.max_linear_vel = config.get('max_v', 0.2)  # m/s
        self.max_angular_vel = config.get('max_w', 0.1)  # rad/s
        
        # ODrive connection
        self.odrv0 = None
        self.connect_odrive()
        
        # ROS2 subscription to /cmd_vel
        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)
            
        # Safety timer - stop motors if no commands received
        self.last_cmd_time = time.time()
        self.safety_timeout = 1.0  # seconds
        self.timer = self.create_timer(0.1, self.safety_check)
        
        self.get_logger().info("ODrive Bridge Node started")
        
    def connect_odrive(self):
        """Connect to ODrive and configure for velocity control"""
        try:
            self.get_logger().info("Searching for ODrive...")
            self.odrv0 = odrive.find_any()
            self.get_logger().info(f"Connected to ODrive: {self.odrv0.serial_number}")
            
            # Configure ODrive for velocity control
            self.configure_odrive()
            
        except Exception as e:
            self.get_logger().error(f"Failed to connect to ODrive: {e}")
            self.get_logger().error("Make sure ODrive is connected via USB and powered on")
            
    def configure_odrive(self):
        """Configure ODrive 3.6 for velocity control"""
        if not self.odrv0:
            return
            
        try:
            # ODrive 3.6 constants
            CONTROL_MODE_VELOCITY_CONTROL = 2
            INPUT_MODE_VEL_RAMP = 2
            AXIS_STATE_CLOSED_LOOP_CONTROL = 8
            
            # Configure both axes for velocity control
            for axis_num in [0, 1]:
                axis = getattr(self.odrv0, f'axis{axis_num}')
                
                # Set control mode
                axis.controller.config.control_mode = CONTROL_MODE_VELOCITY_CONTROL
                axis.controller.config.input_mode = INPUT_MODE_VEL_RAMP
                
                # Set velocity limits (convert m/s to turns/s)
                max_motor_vel = self.max_linear_vel / (2 * math.pi * self.wheel_radius)
                axis.controller.config.vel_limit = max_motor_vel * 2  # Extra headroom
                
                # Set reasonable ramp rate for smooth motion
                axis.controller.config.vel_ramp_rate = max_motor_vel * 2  # turns/s²
                
                # Enter closed loop control
                axis.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
                
            self.get_logger().info("ODrive configured for velocity control")
            
        except Exception as e:
            self.get_logger().error(f"Failed to configure ODrive: {e}")
            
    def cmd_vel_callback(self, twist_msg):
        """Convert Twist message to ODrive motor commands"""
        if not self.odrv0:
            return
            
        # Update safety timer
        self.last_cmd_time = time.time()
        
        try:
            # Extract velocities from Twist message
            linear_vel = twist_msg.linear.x    # m/s forward
            angular_vel = twist_msg.angular.z  # rad/s rotation
            
            # Apply safety limits
            linear_vel = max(-self.max_linear_vel, min(self.max_linear_vel, linear_vel))
            angular_vel = max(-self.max_angular_vel, min(self.max_angular_vel, angular_vel))
            
            # Differential drive kinematics
            # Left wheel: linear - angular_component
            # Right wheel: linear + angular_component
            angular_component = (angular_vel * self.wheel_base) / 2
            
            left_wheel_vel = linear_vel - angular_component   # m/s
            right_wheel_vel = linear_vel + angular_component  # m/s
            
            # Convert wheel velocities to motor velocities (turns/second)
            left_motor_vel = left_wheel_vel / (2 * math.pi * self.wheel_radius)
            right_motor_vel = right_wheel_vel / (2 * math.pi * self.wheel_radius)
            
            # Send commands to ODrive
            self.odrv0.axis0.controller.input_vel = left_motor_vel
            self.odrv0.axis1.controller.input_vel = right_motor_vel
            
            self.get_logger().debug(
                f"Twist→ODrive: linear={linear_vel:.3f}m/s, angular={angular_vel:.3f}rad/s "
                f"→ L={left_motor_vel:.3f}, R={right_motor_vel:.3f} turns/s"
            )
            
        except Exception as e:
            self.get_logger().error(f"Failed to send commands to ODrive: {e}")
            
    def safety_check(self):
        """Safety timer - stop motors if no recent commands"""
        if self.odrv0 and (time.time() - self.last_cmd_time) > self.safety_timeout:
            try:
                self.odrv0.axis0.controller.input_vel = 0
                self.odrv0.axis1.controller.input_vel = 0
            except:
                pass  # ODrive might be disconnected
                
    def emergency_stop(self):
        """Emergency stop - immediately halt all motors"""
        if self.odrv0:
            try:
                self.odrv0.axis0.controller.input_vel = 0
                self.odrv0.axis1.controller.input_vel = 0
                self.get_logger().info("Emergency stop activated")
            except Exception as e:
                self.get_logger().error(f"Emergency stop failed: {e}")

def main():
    rclpy.init()
    
    try:
        bridge = ODriveBridge()
        rclpy.spin(bridge)
    except KeyboardInterrupt:
        pass
    finally:
        # Clean shutdown
        if 'bridge' in locals() and bridge.odrv0:
            bridge.emergency_stop()
        rclpy.shutdown()

if __name__ == '__main__':
    main()