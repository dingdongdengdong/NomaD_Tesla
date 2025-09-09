# ODrive 3.6 Setup Guide for Visual Navigation

## Complete Integration: /cmd_vel → ODrive Protocol

This guide shows exactly how to connect your navigation system's `/cmd_vel` output to ODrive 3.6 motor control.

## Connection Flow

```
Visual Navigation → Waypoints → publish_cmd.py → /cmd_vel → ODrive Bridge → ODrive USB → Motors
```

## Step-by-Step Setup

### Step 1: Install ODrive Python Library

```bash
# Install ODrive library compatible with 3.6
pip install odrive==0.6.9

# Verify installation
python3 -c "import odrive; print('ODrive library installed successfully')"
```

### Step 2: Prepare ODrive Hardware

**Physical Connections:**
- Connect ODrive to computer via USB
- Connect motors to ODrive (M0, M1)
- Connect encoders if using
- Ensure power supply connected

**Basic ODrive Configuration:**
```bash
# Launch ODrive configuration tool
odrivetool

# In odrivetool, run motor calibration:
odrv0.axis0.requested_state = AXIS_STATE_MOTOR_CALIBRATION
odrv0.axis1.requested_state = AXIS_STATE_MOTOR_CALIBRATION

# If using encoders, calibrate them too:
odrv0.axis0.requested_state = AXIS_STATE_ENCODER_OFFSET_CALIBRATION
odrv0.axis1.requested_state = AXIS_STATE_ENCODER_OFFSET_CALIBRATION

# Save configuration
odrv0.save_configuration()
odrv0.reboot()
```

### Step 3: Configure Robot Parameters

Edit your `config/robot.yaml` (already updated):

```yaml
# Physical robot parameters - MEASURE YOUR ROBOT
wheel_base: 0.5      # Distance between wheel centers (meters)
wheel_radius: 0.1    # Wheel radius (meters)
gear_ratio: 1.0      # Motor:wheel gear ratio

# Velocity limits
max_v: 0.2          # Maximum linear velocity (m/s)
max_w: 0.1          # Maximum angular velocity (rad/s)

# ODrive motor limits
max_motor_vel: 2.0   # Maximum motor speed (turns/s)
vel_ramp_rate: 1.0   # Motor acceleration limit (turns/s²)
current_limit: 10.0  # Motor current limit (Amperes)
```

### Step 4: Test ODrive Connection

```bash
# Test basic connection
python3 -c "
import odrive
import time
print('Searching for ODrive...')
odrv0 = odrive.find_any()
print(f'Found ODrive: {odrv0.serial_number}')
print(f'Bus voltage: {odrv0.vbus_voltage:.1f}V')
print('Connection successful!')
"
```

### Step 5: Launch the Complete System

**Terminal 1: Start Navigation**
```bash
# Navigate to your project directory
cd /Users/dong/Robotics/visualnav-transformer-ros2

# Start navigation (example)
python src/visualnav_transformer/deployment/src/navigate.py --goal-node 5
```

**Terminal 2: Start Velocity Publisher**
```bash
# This converts waypoints to /cmd_vel Twist messages
python scripts/publish_cmd.py
```

**Terminal 3: Start ODrive Bridge**
```bash
# This converts /cmd_vel to ODrive motor commands
python scripts/odrive_bridge.py
```

### Step 6: Test Manual Control

**Terminal 4: Manual Testing**
```bash
# Test forward motion
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.1}, angular: {z: 0.0}}'

# Test rotation
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.2}}'

# Stop
ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.0}, angular: {z: 0.0}}'
```

## Data Flow Details

### 1. Navigation System Output
```python
# From navigate.py or explore.py
waypoint = [dx, dy]  # or [dx, dy, hx, hy]
# Published to /waypoint topic
```

### 2. Velocity Conversion (publish_cmd.py)
```python
# PD controller converts waypoints to velocities
v, w = pd_controller(waypoint)  # linear, angular velocities

# Published as Twist message to /cmd_vel
twist_msg = Twist()
twist_msg.linear.x = v    # m/s
twist_msg.angular.z = w   # rad/s
```

### 3. ODrive Bridge Conversion (odrive_bridge.py)
```python
# Differential drive kinematics
angular_component = (angular_vel * wheel_base) / 2
left_wheel_vel = linear_vel - angular_component
right_wheel_vel = linear_vel + angular_component

# Convert to motor units (turns/second)
left_motor_vel = left_wheel_vel / (2 * π * wheel_radius)
right_motor_vel = right_wheel_vel / (2 * π * wheel_radius)

# Send to ODrive
odrv0.axis0.controller.input_vel = left_motor_vel
odrv0.axis1.controller.input_vel = right_motor_vel
```

### 4. ODrive Protocol
```python
# ODrive USB protocol commands:
odrv0.axis0.controller.input_vel = velocity  # turns/s
odrv0.axis1.controller.input_vel = velocity  # turns/s
```

## Troubleshooting

### Common Issues

**ODrive Not Found:**
```bash
# Check USB connection
lsusb | grep STM

# Check permissions
sudo chmod 666 /dev/ttyACM*

# Try specific serial number
python3 -c "
import odrive
odrv0 = odrive.find_any(serial_number='YOUR_SERIAL_HERE')
"
```

**Motors Not Moving:**
```bash
# Check ODrive state
python3 -c "
import odrive
odrv0 = odrive.find_any()
print(f'Axis 0 state: {odrv0.axis0.current_state}')
print(f'Axis 1 state: {odrv0.axis1.current_state}')
print('State 8 = CLOSED_LOOP_CONTROL (good)')
print('State 1 = IDLE (needs configuration)')
"
```

**High Current/Heating:**
```bash
# Check current limits and mechanical load
python3 -c "
import odrive
odrv0 = odrive.find_any()
print(f'Motor 0 current: {odrv0.axis0.motor.current_control.Iq_measured:.2f}A')
print(f'Motor 1 current: {odrv0.axis1.motor.current_control.Iq_measured:.2f}A')
print(f'Current limits: {odrv0.axis0.motor.config.current_lim}A')
"
```

### Debug Commands

**Monitor Real-time Data:**
```bash
# Watch motor velocities
watch -n 0.1 'python3 -c "
import odrive
odrv0 = odrive.find_any()
print(f\"L: {odrv0.axis0.encoder.vel_estimate:.3f} turns/s\")
print(f\"R: {odrv0.axis1.encoder.vel_estimate:.3f} turns/s\")
"'
```

**Check ROS Topics:**
```bash
# Monitor /cmd_vel messages
ros2 topic echo /cmd_vel

# Check message rate
ros2 topic hz /cmd_vel

# List all topics
ros2 topic list
```

## Safety Features

The ODrive bridge includes several safety features:

1. **Velocity Limiting**: Enforces max_v and max_w from config
2. **Safety Timeout**: Stops motors if no commands for 1 second
3. **Emergency Stop**: Ctrl+C immediately stops all motors
4. **Error Handling**: Graceful handling of ODrive disconnection

## Performance Tuning

**For Smoother Motion:**
```python
# In odrive_bridge.py, adjust:
vel_ramp_rate = 0.5  # Lower = smoother, slower response
safety_timeout = 2.0  # Longer timeout for slower networks
```

**For Faster Response:**
```python
vel_ramp_rate = 2.0   # Higher = faster, more aggressive
safety_timeout = 0.5  # Shorter timeout for safety
```

**For Better Accuracy:**
```yaml
# In config/robot.yaml, measure precisely:
wheel_base: 0.485    # Measure actual distance between wheel contact points
wheel_radius: 0.097  # Measure actual wheel radius under load
```

This setup provides a complete, robust connection from your visual navigation system to ODrive 3.6 motors with proper safety features and error handling.