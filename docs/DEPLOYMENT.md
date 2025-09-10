# 🤖 Robot Deployment Guide

This guide covers deploying ViNT models on real robots for autonomous navigation.

## Deployment Overview

The deployment system supports two main modes:

| Mode | Description | Models | Use Case |
|------|-------------|---------|----------|
| **[Navigation](#navigation-mode)** | Goal-directed navigation with topological maps | ViNT, GNM | Structured environments |
| **[Exploration](#exploration-mode)** | Autonomous exploration without prior maps | NoMaD | Unknown environments |

## Prerequisites

### Hardware Setup
- ✅ Robot platform with differential drive
- ✅ RGB camera (wide-angle recommended)
- ✅ Joystick/gamepad for teleoperation
- ✅ Computing platform (Jetson, PC, etc.)
- ✅ Optional: ODrive motor controller

### Software Requirements
- ✅ ROS2 Humble installed
- ✅ Workspace built and sourced
- ✅ Models downloaded and configured
- ✅ Hardware tested and calibrated

## Supported Robot Platforms

| Platform | Status | Configuration |
|----------|---------|---------------|
| **LoCoBot** | ✅ Fully Supported | Native support |
| **TurtleBot 2/3** | ✅ Supported | Standard config |
| **Clearpath Jackal** | ✅ Community Verified | Custom config |
| **DJI Tello** | ✅ Community Verified | Drone config |
| **Unitree A1** | ✅ Community Verified | Quadruped config |
| **Custom Robot** | ⚠️ Requires Config | Adaptation needed |

---

## Model Setup

### Download Pre-trained Models

```bash
# Create model directory
mkdir -p src/visualnav_transformer/deployment/model_weights

# Download models (example URLs)
cd src/visualnav_transformer/deployment/model_weights

# ViNT model
wget https://drive.google.com/...vint_model.pth

# GNM model  
wget https://drive.google.com/...gnm_model.pth

# NoMaD model
wget https://drive.google.com/...nomad_model.pth
```

### Configure Models

Edit `config/models.yaml`:

```yaml
vint:
  config_path: "train/config/vint.yaml"
  ckpt_path: "deployment/model_weights/vint_model.pth"
  
gnm:
  config_path: "train/config/gnm.yaml"
  ckpt_path: "deployment/model_weights/gnm_model.pth"
  
nomad:
  config_path: "train/config/nomad.yaml"  
  ckpt_path: "deployment/model_weights/nomad_model.pth"
```

---

## Robot Configuration

### Basic Robot Setup

Edit `config/robot.yaml`:

```yaml
# Robot physical parameters
max_v: 0.3          # max linear velocity (m/s)
max_w: 0.8          # max angular velocity (rad/s)
wheel_base: 0.235   # distance between wheels (m)
frame_rate: 30      # control loop frequency (Hz)

# ROS topics
vel_navi_topic: "/cmd_vel"           # navigation commands
vel_teleop_topic: "/teleop/cmd_vel"  # teleoperation commands
odom_topic: "/odom"                  # odometry feedback

# Safety limits
emergency_stop_topic: "/emergency_stop"
max_goal_distance: 10.0  # maximum goal distance (m)
collision_threshold: 0.1 # minimum obstacle distance (m)
```

### Camera Configuration

#### Primary Camera Setup

Edit `config/camera_front.yaml`:

```yaml
# Camera parameters
image_width: 640
image_height: 480
fps: 30

# Camera topics
image_topic: "/camera/image_raw"
camera_info_topic: "/camera/camera_info"

# Camera calibration (update for your camera)
camera_matrix: [525.0, 0.0, 320.0,
                0.0, 525.0, 240.0, 
                0.0, 0.0, 1.0]
distortion_coeffs: [0.0, 0.0, 0.0, 0.0, 0.0]

# Image processing
do_rectification: true
crop_params: [50, 50, 540, 380]  # x, y, width, height
```

#### Dual-Camera Setup (Optional/Advanced)

**Note**: The reverse camera configuration (`config/camera_reverse.yaml`) is currently **not used** in the ROS2 implementation. It's provided for future dual-camera support.

If you want to implement dual-camera navigation:

1. **Hardware**: Connect second camera to `/dev/video2`
2. **Launch Configuration**: Create custom launch file with both cameras
3. **Code Modification**: Update navigation nodes to handle dual streams
4. **Performance**: Ensure sufficient USB bandwidth and processing power

For details, see comments in `config/camera_reverse.yaml`.

### Joystick Configuration

Edit `config/joystick.yaml`:

```yaml
# Joystick button/axis mappings
deadman_switch: 4      # button index for safety switch
lin_vel_button: 1      # axis for linear velocity
ang_vel_button: 0      # axis for angular velocity

# Button functions
record_button: 0       # start/stop recording
goal_button: 1         # set navigation goal
emergency_button: 6    # emergency stop

# Velocity scaling
max_teleop_vel: 0.5    # max velocity in teleop mode
max_teleop_ang: 1.0    # max angular velocity in teleop mode
```

---

## Navigation Mode

Navigation mode uses pre-built topological maps for goal-directed navigation.

### Step 1: Data Collection

#### Record Demonstration Trajectory

```bash
cd src/visualnav_transformer/deployment/src

# Start recording session
./record_bag.sh my_environment
```

This launches three terminals:
1. **Robot & Camera Nodes**: ROS2 launch files for hardware
2. **Joystick Teleoperation**: Manual control interface  
3. **Data Recording**: ROS2 bag recording

**Recording Best Practices:**
- Drive smoothly at consistent speed (~0.3 m/s)
- Cover the entire area you want the robot to navigate
- Include multiple paths between locations
- Record 5-10 minutes of diverse trajectories
- Avoid sudden stops or jerky movements

#### Stop Recording

1. Stop the bag recording (Ctrl+C in recording terminal)
2. Kill all tmux sessions
3. Verify bag file was created in `deployment/topomaps/bags/`

### Step 2: Create Topological Map

```bash
# Convert recorded trajectory to navigation map
./create_topomap.sh my_map my_environment.db3
```

This process:
1. Plays back the recorded ROS2 bag
2. Extracts images at regular intervals (default: 1.5 seconds)
3. Saves waypoint images to `deployment/topomaps/images/my_map/`
4. Creates navigation graph structure

**Map Quality Tips:**
- Ensure good lighting and image quality
- Verify images cover all desired navigation areas
- Check for sufficient density of waypoints
- Remove blurry or corrupted images

### Step 3: Navigation Deployment

```bash
# Start autonomous navigation
./navigate.sh "--model vint --dir my_map"
```

This launches four components:

1. **Robot System**: Camera, joystick, and base control
2. **Navigation Node**: Model inference and planning
3. **Joystick Override**: Safety teleoperation capability
4. **PD Controller**: Low-level motor commands

#### Navigation Parameters

```bash
# Navigation with custom parameters
./navigate.sh "--model vint --dir my_map --goal-node 15 --max-speed 0.2"
```

**Available Options:**
- `--model`: Model to use (vint, gnm, nomad)
- `--dir`: Topological map directory
- `--goal-node`: Specific goal waypoint index
- `--max-speed`: Maximum robot velocity
- `--verbose`: Enable detailed logging

### Step 4: Goal Selection

#### Interactive Goal Selection

```bash
# Launch goal selection interface
python goal_selector.py --map my_map
```

Click on desired waypoints to set navigation goals.

#### Programmatic Goal Setting

```bash
# Set goal via ROS2 topic
ros2 topic pub /goal_waypoint std_msgs/msg/Int32 "data: 15"

# Set goal via service
ros2 service call /set_navigation_goal vint_msgs/srv/SetGoal "{goal_id: 15}"
```

---

## Exploration Mode

Exploration mode uses NoMaD for autonomous exploration without prior maps.

### Start Exploration

```bash
cd src/visualnav_transformer/deployment/src

# Start autonomous exploration
./explore.sh "--model nomad"
```

This launches:
1. **Robot System**: Camera and base control
2. **Exploration Node**: NoMaD model for autonomous exploration
3. **Joystick Override**: Safety intervention capability
4. **PD Controller**: Motor command execution

### Exploration Parameters

```bash
# Exploration with custom settings
python explore.py \
  --model nomad \
  --exploration-radius 5.0 \
  --max-time 600 \
  --safety-distance 0.5
```

**Parameters:**
- `--exploration-radius`: Maximum exploration distance (meters)
- `--max-time`: Maximum exploration time (seconds)
- `--safety-distance`: Minimum obstacle clearance (meters)
- `--save-map`: Save discovered areas as topological map

### Exploration Modes

#### Free Exploration
```bash
# Unconstrained exploration
python explore.py --model nomad --mode free
```

#### Bounded Exploration
```bash
# Exploration within defined area
python explore.py --model nomad --mode bounded --bounds "[[0,0], [10,10]]"
```

#### Goal-Directed Exploration
```bash
# Explore toward specific regions
python explore.py --model nomad --mode directed --target-regions "kitchen,bedroom"
```

---

## Safety and Monitoring

### Emergency Stop Mechanisms

1. **Joystick Deadman Switch**: Release to stop immediately
2. **Emergency Stop Button**: Configured joystick button
3. **ROS2 Emergency Topic**: `ros2 topic pub /emergency_stop std_msgs/msg/Bool "data: true"`
4. **Collision Detection**: Automatic stop on obstacle proximity

### Real-time Monitoring

#### Visualization and Monitoring

```bash
# Launch real-time visualization of model predictions
python scripts/visualize.py
```

This displays:
- Camera feed with model waypoint predictions
- Real-time trajectory visualization
- Model inference outputs

For comprehensive monitoring, use ROS2 tools:
```bash
# Monitor system topics
ros2 topic list
ros2 topic hz /camera/image_raw /cmd_vel /waypoint

# Visual monitoring with rqt
rqt_graph  # Node graph
rqt_image_view  # Camera feed
rqt_plot  # Real-time plotting
```

#### Command Line Monitoring

```bash
# Monitor key topics
ros2 topic hz /camera/image_raw /cmd_vel /waypoint

# Check system resources
htop
nvidia-smi  # if using GPU

# Monitor network latency
ros2 topic delay /camera/image_raw
```

### Logging and Debugging

```bash
# Enable detailed logging
export RCUTILS_LOGGING_SEVERITY=DEBUG

# Log all topics during operation
ros2 bag record -a -o debug_session

# Monitor specific components
ros2 run rqt_console rqt_console
```

---

## Advanced Deployment

### Multi-Robot Coordination

```bash
# Set unique ROS domain per robot
export ROS_DOMAIN_ID=1  # Robot 1
export ROS_DOMAIN_ID=2  # Robot 2

# Launch with robot-specific configs
./navigate.sh "--model vint --dir shared_map --robot-id 1"
```

### Cloud-Based Inference

```bash
# Configure remote model server
export MODEL_SERVER_URL="http://gpu-server:8080"
python navigate.py --remote-inference
```

### Edge Deployment (Jetson)

```bash
# Optimize for Jetson platforms
export CUDA_CACHE_DISABLE=1
export TRT_OPTIMIZE=true
python navigate.py --jetson-optimized
```

---

## Adapting to Different Robots

### Custom Robot Integration

1. **Create robot-specific config** in `config/robots/my_robot.yaml`
2. **Implement robot interface** in `src/robot_interfaces/`
3. **Update launch files** for your robot's topics/nodes
4. **Calibrate control parameters** for your robot's dynamics

#### Example: Custom Robot Config

```yaml
# config/robots/my_robot.yaml
robot_name: "my_custom_robot"

# Physical parameters
wheel_radius: 0.1
wheel_base: 0.4
gear_ratio: 10.0

# ROS interface
cmd_vel_topic: "/my_robot/cmd_vel"
odom_topic: "/my_robot/odom"
camera_topic: "/my_robot/camera/image"

# Control parameters
pid_gains:
  linear: {kp: 1.0, ki: 0.1, kd: 0.05}
  angular: {kp: 2.0, ki: 0.2, kd: 0.1}

# Safety limits
max_linear_vel: 0.5
max_angular_vel: 1.0
emergency_decel: 2.0
```

### Platform-Specific Guides

#### TurtleBot3
```bash
# Install TurtleBot3 packages
sudo apt install ros-humble-turtlebot3*

# Set TurtleBot3 model
export TURTLEBOT3_MODEL=burger  # or waffle, waffle_pi

# Use TurtleBot3 config
./navigate.sh "--model vint --dir my_map --robot turtlebot3"
```

#### Clearpath Jackal
```bash
# Install Jackal drivers
sudo apt install ros-humble-jackal*

# Configure for outdoor use
./navigate.sh "--model gnm --dir outdoor_map --robot jackal --outdoor"
```

---

## Performance Optimization

### Real-time Performance

```bash
# Set real-time priorities
sudo chrt -f 80 python navigate.py

# Optimize CPU governor
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor

# Increase network buffers
sudo sysctl -w net.core.rmem_max=134217728
```

### GPU Optimization

```bash
# Monitor GPU utilization
nvidia-smi -l 1

# Optimize GPU memory
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

# Use TensorRT optimization (if available)
# Note: Model optimization scripts not yet implemented
# For now, use standard PyTorch models
```

### Network Optimization

```bash
# Use efficient message transport
export RMW_IMPLEMENTATION=rmw_cyclonedx_cpp

# Optimize topic communication
ros2 param set /navigate use_compressed_images true
ros2 param set /navigate image_quality 80
```

---

## Troubleshooting Deployment

### Common Issues

**Robot not responding to commands:**
```bash
# Check topic connections
ros2 topic list | grep cmd_vel
ros2 topic echo /cmd_vel --max-count 5

# Verify robot driver
ros2 node list | grep robot
```

**Poor navigation performance:**
```bash
# Check model inference speed
# Benchmark model inference manually:
python -c "
import time
import torch
# Add your model loading and timing code here
print('Manual benchmark - implement as needed')
"

# Verify camera quality  
ros2 run rqt_image_view rqt_image_view

# Monitor system resources
htop
```

**Inconsistent behavior:**
```bash
# Check sensor data quality
ros2 topic hz /camera/image_raw /odom

# Verify calibration
# Verify camera calibration manually:
ros2 run image_proc image_proc --ros-args --remap image_raw:=/camera/image_raw

# Check for timing issues
ros2 topic delay /camera/image_raw
```

**Safety system activation:**
```bash
# Check emergency stop status
ros2 topic echo /emergency_stop

# Verify joystick connection
ros2 topic echo /joy

# Review safety logs
tail -f logs/safety.log
```

---

## Deployment Checklist

### Pre-deployment
- [ ] Hardware tested and calibrated
- [ ] Software installed and configured
- [ ] Models downloaded and verified
- [ ] Safety systems tested
- [ ] Emergency procedures reviewed

### During Deployment
- [ ] Monitor robot behavior continuously
- [ ] Keep emergency stop readily accessible
- [ ] Log all sessions for analysis
- [ ] Maintain clear operational area
- [ ] Have backup control method ready

### Post-deployment
- [ ] Review performance logs
- [ ] Analyze failure modes
- [ ] Update configurations as needed
- [ ] Document lessons learned
- [ ] Share results with community

---

## Next Steps

After successful deployment:

1. **📊 [Performance Analysis](PERFORMANCE.md)** - Optimize your deployment
2. **🔧 [Troubleshooting](TROUBLESHOOTING.md)** - Solve common issues
3. **🧠 [Model Training](TRAINING.md)** - Train custom models for your environment
4. **🛠️ [Development](DEVELOPMENT.md)** - Contribute improvements

---

## Support and Community

- **GitHub Issues**: Report deployment problems
- **Discussions**: Share deployment experiences
- **Wiki**: Community deployment guides
- **Discord**: Real-time help and discussion
