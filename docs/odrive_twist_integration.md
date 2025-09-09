# ODrive Twist Integration Guide

## Overview

This guide explains how to convert ROS2 `geometry_msgs/Twist` messages from the visual navigation system to ODrive motor controller commands for differential drive robots.

## ODrive Velocity Control Fundamentals

### Control Modes

ODrive supports two primary velocity control modes:

1. **Direct Velocity Control**
```python
odrv0.axis0.controller.config.control_mode = CONTROL_MODE_VELOCITY_CONTROL
odrv0.axis0.controller.input_vel = 1.0  # turns/second
```

2. **Ramped Velocity Control** (Recommended for smooth motion)
```python
odrv0.axis0.controller.config.control_mode = CONTROL_MODE_VELOCITY_CONTROL
odrv0.axis0.controller.config.vel_ramp_rate = 0.5  # acceleration limit
odrv0.axis0.controller.config.input_mode = INPUT_MODE_VEL_RAMP
odrv0.axis0.controller.input_vel = 1.0  # target velocity
```

### Motor Setup for Velocity Control

```python
# Set velocity limits (turns/second)
odrv0.axis0.controller.config.vel_limit = 2.0
odrv0.axis1.controller.config.vel_limit = 2.0

# Set current limits (Amperes)  
odrv0.axis0.motor.config.current_lim = 10.0
odrv0.axis1.motor.config.current_lim = 10.0

# Enter closed-loop control
odrv0.axis0.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
odrv0.axis1.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
```

## Twist Message to ODrive Conversion

### Understanding Twist Messages

From your `publish_cmd.py` output:
```python
geometry_msgs/Twist:
  linear:
    x: float64  # Forward velocity (m/s)
    y: 0.0      # Lateral velocity (unused for differential drive)
    z: 0.0      # Vertical velocity (unused)
  angular:
    x: 0.0      # Roll rate (unused)
    y: 0.0      # Pitch rate (unused)  
    z: float64  # Yaw rate (rad/s)
```

### Differential Drive Kinematics

For a differential drive robot:
- **Linear velocity** (`linear.x`) moves the robot forward/backward
- **Angular velocity** (`angular.z`) rotates the robot left/right

**Conversion Formula:**
```python
# Robot parameters
wheel_base = 0.5  # Distance between wheels (meters)
wheel_radius = 0.1  # Wheel radius (meters)

# Extract from Twist message
linear_vel = twist.linear.x    # m/s
angular_vel = twist.angular.z  # rad/s

# Calculate wheel velocities
left_wheel_vel = linear_vel - (angular_vel * wheel_base / 2)
right_wheel_vel = linear_vel + (angular_vel * wheel_base / 2)

# Convert to motor units (turns/second)
left_motor_vel = left_wheel_vel / (2 * math.pi * wheel_radius)
right_motor_vel = right_wheel_vel / (2 * math.pi * wheel_radius)
```

## ODrive 3.6 Compatibility

**Important**: The official ODrive ROS package (`https://github.com/odriverobotics/ros_odrive`) is **NOT compatible with ODrive 3.x** versions. Since you have ODrive 3.6, you need to use alternative approaches.

## Compatible Implementation Options for ODrive 3.6

### Prerequisites for ODrive 3.6

**Install ODrive Python Library:**
```bash
pip install odrive==0.6.9  # Compatible with ODrive 3.6
```

**ODrive 3.6 Setup Requirements:**
- USB connection to ODrive controller
- Properly calibrated motors and encoders
- ODrive firmware version compatible with Python library
- Motors configured for velocity control mode

**Check ODrive Connection:**
```bash
# Test connection
python -c "import odrive; odrv0 = odrive.find_any(); print(f'Found ODrive: {odrv0.serial_number}')"
```

### Option 1: Direct Python Integration (Recommended for ODrive 3.6)

Create a ROS2 node that subscribes to `/cmd_vel` and controls ODrive directly:

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import odrive
import math

class ODriveTwistController(Node):
    def __init__(self):
        super().__init__('odrive_twist_controller')
        
        # Robot parameters
        self.wheel_base = 0.5  # meters
        self.wheel_radius = 0.1  # meters
        
        # Connect to ODrive
        self.get_logger().info("Connecting to ODrive...")
        self.odrv0 = odrive.find_any()
        
        # Configure ODrive for velocity control
        self.configure_odrive()
        
        # ROS subscription
        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.twist_callback, 10)
            
    def configure_odrive(self):
        # ODrive 3.6 specific constants
        CONTROL_MODE_VELOCITY_CONTROL = 2
        INPUT_MODE_VEL_RAMP = 2
        AXIS_STATE_CLOSED_LOOP_CONTROL = 8
        
        # Set control mode to velocity control
        self.odrv0.axis0.controller.config.control_mode = CONTROL_MODE_VELOCITY_CONTROL
        self.odrv0.axis1.controller.config.control_mode = CONTROL_MODE_VELOCITY_CONTROL
        
        # Enable ramped velocity mode for smooth motion
        self.odrv0.axis0.controller.config.input_mode = INPUT_MODE_VEL_RAMP
        self.odrv0.axis1.controller.config.input_mode = INPUT_MODE_VEL_RAMP
        
        # Set velocity ramp rate (acceleration limit)
        self.odrv0.axis0.controller.config.vel_ramp_rate = 0.5  # turns/s²
        self.odrv0.axis1.controller.config.vel_ramp_rate = 0.5
        
        # Set velocity limits
        self.odrv0.axis0.controller.config.vel_limit = 2.0  # turns/s
        self.odrv0.axis1.controller.config.vel_limit = 2.0
        
        # Enter closed-loop control
        self.odrv0.axis0.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
        self.odrv0.axis1.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
        
        self.get_logger().info("ODrive configured for velocity control")
    
    def twist_callback(self, twist_msg):
        # Extract velocities
        linear_vel = twist_msg.linear.x    # m/s
        angular_vel = twist_msg.angular.z  # rad/s
        
        # Calculate wheel velocities (m/s)
        left_wheel_vel = linear_vel - (angular_vel * self.wheel_base / 2)
        right_wheel_vel = linear_vel + (angular_vel * self.wheel_base / 2)
        
        # Convert to motor velocities (turns/second)
        left_motor_vel = left_wheel_vel / (2 * math.pi * self.wheel_radius)
        right_motor_vel = right_wheel_vel / (2 * math.pi * self.wheel_radius)
        
        # Send commands to ODrive
        self.odrv0.axis0.controller.input_vel = left_motor_vel
        self.odrv0.axis1.controller.input_vel = right_motor_vel
        
        self.get_logger().debug(f"Commanding: L={left_motor_vel:.2f}, R={right_motor_vel:.2f} turns/s")

def main():
    rclpy.init()
    controller = ODriveTwistController()
    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        pass
    finally:
        # Stop motors
        controller.odrv0.axis0.controller.input_vel = 0
        controller.odrv0.axis1.controller.input_vel = 0
        controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Option 2: Factor Robotics ODrive ROS2 Control (Recommended for ODrive 3.6)

**Best option for ODrive 3.6** - Uses ros2_control framework with proper hardware interface:

```bash
# Install Factor Robotics ODrive ROS2 Control
git clone https://github.com/Factor-Robotics/odrive_ros2_control.git
cd odrive_ros2_control
colcon build
```

**Key Features:**
- ✅ Compatible with ODrive firmware 0.5.1 and 0.5.3 (ODrive 3.6 support)
- ✅ Supports position, velocity, and torque control modes
- ✅ Proper ros2_control hardware interface
- ✅ Multiple ODrives and axes support
- ✅ Automatic watchdog feeding
- ✅ Works with differential drive controller

**Alternative Community Packages:**

**Framework Robotics ODrive ROS2 Node:**
```bash
git clone https://github.com/Framework-Robotics-GmbH/odrive-ros2-node.git
cd odrive-ros2-node
colcon build
```

**madlab-uc3m/ros2_odrive:**
```bash
git clone https://github.com/madlab-uc3m/ros2_odrive.git
cd ros2_odrive
colcon build
```

### Option 3: Factor Robotics ros2_control Setup (Detailed)

**Complete setup for ODrive 3.6 with differential drive:**

#### Installation
```bash
# Create workspace
mkdir -p ~/odrive_ws/src
cd ~/odrive_ws/src

# Clone the package
git clone https://github.com/Factor-Robotics/odrive_ros2_control.git

# Install dependencies
cd ~/odrive_ws
rosdep install --from-paths src --ignore-src -r -y

# Build
colcon build --packages-select odrive_ros2_control
source install/setup.bash
```

#### Hardware Configuration
Create `config/odrive_hardware.yaml`:
```yaml
controller_manager:
  ros__parameters:
    update_rate: 100  # Hz
    
    odrive_diff_drive_controller:
      type: diff_drive_controller/DiffDriveController
    
    joint_state_broadcaster:
      type: joint_state_broadcaster/JointStateBroadcaster

odrive_diff_drive_controller:
  ros__parameters:
    left_wheel_names: ["left_wheel_joint"]
    right_wheel_names: ["right_wheel_joint"]
    
    wheel_separation: 0.5  # Distance between wheels (m)
    wheel_radius: 0.1      # Wheel radius (m)
    
    publish_rate: 50.0
    odom_frame_id: "odom"
    base_frame_id: "base_link"
    
    # Velocity limits
    linear:
      x:
        has_velocity_limits: true
        max_velocity: 1.0  # m/s
        has_acceleration_limits: true
        max_acceleration: 0.8
    angular:
      z:
        has_velocity_limits: true
        max_velocity: 1.7  # rad/s
        has_acceleration_limits: true
        max_acceleration: 1.5
```

#### Robot URDF Configuration
Create `urdf/robot.urdf.xacro`:
```xml
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="odrive_robot">
  
  <ros2_control name="ODriveHardwareInterface" type="system">
    <hardware>
      <plugin>odrive_ros2_control/ODriveHardwareInterface</plugin>
      <param name="left_wheel_joint">left_wheel_joint</param>
      <param name="right_wheel_joint">right_wheel_joint</param>
      <param name="odrive_serial_number">YOUR_ODRIVE_SERIAL</param>
    </hardware>
    
    <joint name="left_wheel_joint">
      <command_interface name="velocity"/>
      <state_interface name="position"/>
      <state_interface name="velocity"/>
    </joint>
    
    <joint name="right_wheel_joint">
      <command_interface name="velocity"/>
      <state_interface name="position"/>
      <state_interface name="velocity"/>
    </joint>
  </ros2_control>

</robot>
```

#### Launch File
Create `launch/odrive_robot.launch.py`:
```python
#!/usr/bin/env python3
from launch import LaunchDescription
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # Get robot description
    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name="xacro")]),
        " ",
        PathJoinSubstitution([FindPackageShare("your_package"), "urdf", "robot.urdf.xacro"]),
    ])
    
    robot_description = {"robot_description": robot_description_content}
    
    # Controller manager
    controller_manager = Node(
        package="controller_manager",
        executable="ros2_control_node",
        parameters=[robot_description, "config/odrive_hardware.yaml"],
        output="both",
    )
    
    # Robot state publisher
    robot_state_pub_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="both",
        parameters=[robot_description],
    )
    
    # Joint state broadcaster spawner
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
    )
    
    # Differential drive controller spawner
    diff_drive_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["odrive_diff_drive_controller", "--controller-manager", "/controller_manager"],
    )
    
    # Delay diff drive controller spawner after joint state broadcaster
    delay_diff_drive_spawner_after_joint_state_broadcaster_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[diff_drive_spawner],
        )
    )
    
    return LaunchDescription([
        controller_manager,
        robot_state_pub_node,
        joint_state_broadcaster_spawner,
        delay_diff_drive_spawner_after_joint_state_broadcaster_spawner,
    ])
```

#### Integration with Your Navigation System
```bash
# Terminal 1: Start ODrive ros2_control system
ros2 launch your_package odrive_robot.launch.py

# Terminal 2: Start your navigation
python src/visualnav_transformer/deployment/src/navigate.py --goal-node 5

# Terminal 3: Start publish_cmd.py
python scripts/publish_cmd.py

# The diff_drive_controller automatically subscribes to /cmd_vel
```

### Option 4: Advanced ros2_control Integration

For complete robot control with feedback and odometry:

```yaml
# controller_config.yaml
controller_manager:
  ros__parameters:
    update_rate: 100  # Hz

    diff_drive_controller:
      type: diff_drive_controller/DiffDriveController

diff_drive_controller:
  ros__parameters:
    left_wheel_names: ["left_wheel_joint"]
    right_wheel_names: ["right_wheel_joint"]
    
    wheel_separation: 0.5
    wheel_radius: 0.1
    
    wheel_separation_multiplier: 1.0
    left_wheel_radius_multiplier: 1.0
    right_wheel_radius_multiplier: 1.0
    
    publish_rate: 50.0
    odom_frame_id: odom
    base_frame_id: base_link
    
    pose_covariance_diagonal: [0.001, 0.001, 0.001, 0.001, 0.001, 0.01]
    twist_covariance_diagonal: [0.001, 0.001, 0.001, 0.001, 0.001, 0.01]
    
    open_loop: false
    enable_odom_tf: true
    
    cmd_vel_timeout: 0.5
    publish_limited_velocity: true
    velocity_rolling_window_size: 10
    
    linear:
      x:
        has_velocity_limits: true
        max_velocity: 1.0
        min_velocity: -0.5
        has_acceleration_limits: true
        max_acceleration: 0.8
        min_acceleration: -0.4
        has_jerk_limits: false
        max_jerk: 0.0
    angular:
      z:
        has_velocity_limits: true
        max_velocity: 1.7
        has_acceleration_limits: true
        max_acceleration: 1.5
        has_jerk_limits: false
        max_jerk: 0.0
```

## Integration with Your Navigation System

### Modify publish_cmd.py for ODrive

Update the `VelPublisher` class to support ODrive:

```python
class ODriveVelPublisher(VelPublisher):
    def __init__(self):
        super().__init__()
        
        # ODrive connection
        self.odrv0 = None
        self.connect_odrive()
        
        # Robot parameters (from config)
        self.wheel_base = robot_config.get("wheel_base", 0.5)
        self.wheel_radius = robot_config.get("wheel_radius", 0.1)
        
    def connect_odrive(self):
        try:
            self.get_logger().info("Connecting to ODrive...")
            self.odrv0 = odrive.find_any()
            self.configure_odrive()
            self.get_logger().info("ODrive connected and configured")
        except Exception as e:
            self.get_logger().error(f"Failed to connect to ODrive: {e}")
            
    def waypoint_callback(self, msg):
        v, w = pd_controller(msg.data)
        
        # Send to ROS (for visualization/logging)
        twist = Twist()
        twist.linear.x = v
        twist.angular.z = w
        self.publisher.publish(twist)
        
        # Send directly to ODrive
        if self.odrv0:
            self.send_to_odrive(v, w)
    
    def send_to_odrive(self, linear_vel, angular_vel):
        # Calculate wheel velocities
        left_wheel_vel = linear_vel - (angular_vel * self.wheel_base / 2)
        right_wheel_vel = linear_vel + (angular_vel * self.wheel_base / 2)
        
        # Convert to motor units
        left_motor_vel = left_wheel_vel / (2 * math.pi * self.wheel_radius)
        right_motor_vel = right_wheel_vel / (2 * math.pi * self.wheel_radius)
        
        # Command ODrive
        try:
            self.odrv0.axis0.controller.input_vel = left_motor_vel
            self.odrv0.axis1.controller.input_vel = right_motor_vel
        except Exception as e:
            self.get_logger().warn(f"ODrive command failed: {e}")
```

### Configuration Updates

Add ODrive parameters to `config/robot.yaml`:

```yaml
# Existing parameters
max_v: 0.2
max_w: 0.1
frame_rate: 6

# ODrive parameters  
wheel_base: 0.5      # Distance between wheels (meters)
wheel_radius: 0.1    # Wheel radius (meters)
gear_ratio: 1.0      # Motor to wheel gear ratio

# ODrive motor limits
max_motor_vel: 2.0   # Maximum motor velocity (turns/s)
vel_ramp_rate: 0.5   # Velocity ramp rate (turns/s²)
current_limit: 10.0  # Motor current limit (A)

# ODrive connection
odrive_serial: null  # Specific ODrive serial number (null for any)
```

## Safety Considerations

### Emergency Stop Implementation

```python
def emergency_stop(self):
    """Emergency stop - immediately halt all motors"""
    if self.odrv0:
        self.odrv0.axis0.controller.input_vel = 0
        self.odrv0.axis1.controller.input_vel = 0
        self.odrv0.axis0.requested_state = 1  # IDLE
        self.odrv0.axis1.requested_state = 1  # IDLE
```

### Velocity Limiting

```python
def apply_velocity_limits(self, left_vel, right_vel):
    """Apply safety velocity limits"""
    max_vel = self.max_motor_vel
    
    left_vel = max(-max_vel, min(max_vel, left_vel))
    right_vel = max(-max_vel, min(max_vel, right_vel))
    
    return left_vel, right_vel
```

### Connection Monitoring

```python
def check_odrive_connection(self):
    """Monitor ODrive connection health"""
    try:
        # Check if ODrive is still responsive
        voltage = self.odrv0.vbus_voltage
        if voltage < 10.0:  # Low voltage warning
            self.get_logger().warn(f"Low ODrive voltage: {voltage}V")
        return True
    except:
        self.get_logger().error("ODrive connection lost!")
        return False
```

## Testing and Validation

### Basic Functionality Test

```bash
# 1. Start navigation system
python src/visualnav_transformer/deployment/src/navigate.py --goal-node 5

# 2. Start ODrive controller  
python scripts/odrive_twist_controller.py

# 3. Monitor motor commands
ros2 topic echo /cmd_vel

# 4. Test emergency stop
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.0}}'
```

### Performance Monitoring

```python
# Add to ODrive controller for monitoring
def monitor_performance(self):
    left_current = self.odrv0.axis0.motor.current_control.Iq_measured
    right_current = self.odrv0.axis1.motor.current_control.Iq_measured
    
    self.get_logger().info(f"Motor currents: L={left_current:.1f}A, R={right_current:.1f}A")
    
    if abs(left_current) > self.current_limit * 0.9:
        self.get_logger().warn("Left motor near current limit!")
    if abs(right_current) > self.current_limit * 0.9:
        self.get_logger().warn("Right motor near current limit!")
```

## Troubleshooting

### Common Issues

1. **ODrive Not Found**: Check USB connection and permissions
2. **Motors Not Moving**: Verify calibration and closed-loop control state
3. **Jerky Motion**: Adjust velocity ramp rate or PID gains
4. **High Current**: Check mechanical load and current limits

### Debug Commands

```python
# Check ODrive status
print(f"Axis 0 state: {odrv0.axis0.current_state}")
print(f"Axis 1 state: {odrv0.axis1.current_state}")

# Check error flags
print(f"Axis 0 errors: {hex(odrv0.axis0.error)}")
print(f"Axis 1 errors: {hex(odrv0.axis1.error)}")

# Monitor real-time values
print(f"Velocities: {odrv0.axis0.encoder.vel_estimate}, {odrv0.axis1.encoder.vel_estimate}")
```

## Quick Start for ODrive 3.6 Users

### Step 1: Install Dependencies
```bash
# Install ODrive Python library
pip install odrive==0.6.9

# Install additional ROS2 dependencies
sudo apt install ros-humble-geometry-msgs
```

### Step 2: Test ODrive Connection
```bash
python3 -c "
import odrive
odrv0 = odrive.find_any()
print(f'ODrive found: Serial {odrv0.serial_number}')
print(f'Voltage: {odrv0.vbus_voltage:.2f}V')
print(f'Axis 0 state: {odrv0.axis0.current_state}')
print(f'Axis 1 state: {odrv0.axis1.current_state}')
"
```

### Step 3: Create Simple Test Script
Save this as `test_odrive_twist.py`:
```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import odrive
import math

class SimpleODriveTest(Node):
    def __init__(self):
        super().__init__('odrive_test')
        self.odrv0 = odrive.find_any()
        
        # Configure for velocity control
        self.odrv0.axis0.controller.config.control_mode = 2
        self.odrv0.axis1.controller.config.control_mode = 2
        self.odrv0.axis0.requested_state = 8
        self.odrv0.axis1.requested_state = 8
        
        self.subscription = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_callback, 10)
    
    def cmd_callback(self, msg):
        # Simple direct velocity mapping (adjust for your robot)
        left_vel = msg.linear.x - msg.angular.z * 0.25  # Adjust 0.25 for wheelbase
        right_vel = msg.linear.x + msg.angular.z * 0.25
        
        # Convert m/s to turns/s (adjust for your wheel radius)
        wheel_radius = 0.1  # meters
        left_turns_s = left_vel / (2 * math.pi * wheel_radius)
        right_turns_s = right_vel / (2 * math.pi * wheel_radius)
        
        self.odrv0.axis0.controller.input_vel = left_turns_s
        self.odrv0.axis1.controller.input_vel = right_turns_s
        
        self.get_logger().info(f'Commanding: L={left_turns_s:.2f}, R={right_turns_s:.2f} turns/s')

def main():
    rclpy.init()
    node = SimpleODriveTest()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Step 4: Test with Your Navigation System
```bash
# Terminal 1: Start your navigation
python src/visualnav_transformer/deployment/src/navigate.py --goal-node 5

# Terminal 2: Start publish_cmd.py (outputs to /cmd_vel)
python scripts/publish_cmd.py

# Terminal 3: Start ODrive controller
python3 test_odrive_twist.py

# Terminal 4: Test manual commands
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.1}, angular: {z: 0.0}}'
```

### Step 5: Integration with Your Project
Once tested, integrate the ODrive controller directly into your `publish_cmd.py` or create a dedicated ODrive bridge node that subscribes to `/cmd_vel` and controls the motors.

**Key Parameters to Adjust:**
- `wheel_base`: Distance between your robot's wheels
- `wheel_radius`: Radius of your robot's wheels  
- `max_velocity`: Maximum safe motor speed
- Motor current limits and calibration parameters

This integration enables your visual navigation transformer system to directly control ODrive 3.6 motors through the standard ROS2 Twist interface, providing precise velocity control for autonomous navigation.