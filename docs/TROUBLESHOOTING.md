# 🔧 Troubleshooting Guide

This guide helps you diagnose and resolve common issues with the ViNT navigation system.

## Quick Diagnosis

| Symptom | Likely Cause | Quick Fix |
|---------|-------------|-----------|
| **No camera feed** | Driver/permission issue | Check [Camera Issues](#camera-issues) |
| **Robot not moving** | Topic/control issue | Check [Robot Control Issues](#robot-control-issues) |
| **Poor navigation** | Model/calibration issue | Check [Navigation Issues](#navigation-issues) |
| **ROS2 errors** | Environment/build issue | Check [ROS2 Issues](#ros2-issues) |
| **Slow performance** | Hardware/optimization | Check [Performance Issues](#performance-issues) |

---

## ROS2 Issues

### ROS2 Environment Problems

**Symptoms:**
- `ros2` command not found
- Nodes can't communicate
- Package not found errors

**Diagnosis:**
```bash
# Check ROS2 installation
which ros2
echo $ROS_DISTRO

# Check environment
printenv | grep ROS
```

**Solutions:**
```bash
# Fix missing ROS2 environment
source /opt/ros/humble/setup.bash
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc

# Fix workspace environment  
source install/setup.bash
echo "source $(pwd)/install/setup.bash" >> ~/.bashrc

# Reset ROS2 daemon
ros2 daemon stop
ros2 daemon start
```

### Communication Issues

**Symptoms:**
- Nodes can't see each other
- Topics not publishing/subscribing
- Service calls failing

**Diagnosis:**
```bash
# Check node discovery
ros2 node list

# Check topic communication
ros2 topic list
ros2 topic hz /camera/image_raw

# Check domain conflicts
echo $ROS_DOMAIN_ID
```

**Solutions:**
```bash
# Fix domain conflicts
export ROS_DOMAIN_ID=0
echo "export ROS_DOMAIN_ID=0" >> ~/.bashrc

# Reset network stack
sudo systemctl restart systemd-resolved

# Check firewall
sudo ufw status
sudo ufw allow from 224.0.0.0/4  # Allow multicast
```

### Build Issues

**Symptoms:**
- `colcon build` fails
- Package dependencies missing
- Import errors

**Diagnosis:**
```bash
# Check build output
colcon build --symlink-install 2>&1 | tee build.log

# Check dependencies
rosdep check --from-paths src --ignore-src -r -y
```

**Solutions:**
```bash
# Clean build
rm -rf build install log
colcon build --symlink-install

# Install missing dependencies
rosdep install --from-paths src --ignore-src -r -y

# Fix Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
```

---

## Camera Issues

### Camera Not Detected

**Symptoms:**
- No `/dev/video*` devices
- Camera node fails to start
- Permission denied errors

**Diagnosis:**
```bash
# List cameras
ls -la /dev/video*

# Check USB devices
lsusb | grep -i camera

# Test camera access
v4l2-ctl --list-devices
```

**Solutions:**
```bash
# Fix permissions
sudo usermod -a -G video $USER
# Logout and login again

# Install camera drivers
sudo apt install v4l-utils guvcview

# Load USB video driver
sudo modprobe uvcvideo

# Test camera directly
ffplay /dev/video0
```

### Camera Performance Issues

**Symptoms:**
- Low frame rate
- Poor image quality
- Delayed video stream

**Diagnosis:**
```bash
# Check camera capabilities
v4l2-ctl --device=/dev/video0 --list-formats-ext

# Monitor topic performance
ros2 topic hz /camera/image_raw
ros2 topic bw /camera/image_raw
```

**Solutions:**
```bash
# Adjust camera parameters
ros2 param set /usb_cam width 640
ros2 param set /usb_cam height 480
ros2 param set /usb_cam framerate 30

# Reduce image compression
ros2 param set /usb_cam image_quality 80

# Use different USB port (USB 3.0 if available)
```

### Camera Calibration Issues

**Symptoms:**
- Distorted navigation behavior
- Poor depth perception
- Inaccurate obstacle detection

**Solutions:**
```bash
# Recalibrate camera
ros2 run camera_calibration cameracalibrator.py \
  --size 8x6 --square 0.024 \
  image:=/camera/image_raw

# Update calibration file
# Edit config/camera_front.yaml with new parameters

# Test calibration
ros2 run image_proc image_proc --ros-args \
  --remap image_raw:=/camera/image_raw
```

---

## Robot Control Issues

### Robot Not Moving

**Symptoms:**
- No response to commands
- Motors not engaging
- Safety systems blocking movement

**Diagnosis:**
```bash
# Check command topics
ros2 topic list | grep cmd_vel
ros2 topic echo /cmd_vel --max-count 5

# Test direct motor control
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 0.1}, angular: {z: 0.0}}' --rate 10

# Check robot state
ros2 topic echo /odom --max-count 3
```

**Solutions:**
```bash
# Check emergency stop
ros2 topic echo /emergency_stop
ros2 topic pub /emergency_stop std_msgs/msg/Bool "data: false"

# Verify motor connections
python tests/test_odrive_connection.py

# Reset motor controller
# Power cycle robot base
```

### Erratic Movement

**Symptoms:**
- Jerky or unstable motion
- Oscillating behavior
- Unpredictable responses

**Diagnosis:**
```bash
# Monitor control signals
ros2 topic echo /waypoint
ros2 topic echo /cmd_vel

# Check timing
ros2 topic delay /camera/image_raw
```

**Solutions:**
```bash
# Tune PD controller parameters
# Edit config/robot.yaml
max_v: 0.2  # Reduce max velocity
max_w: 0.5  # Reduce max angular velocity

# Adjust control frequency
frame_rate: 20  # Reduce from 30 Hz

# Check wheel calibration
# Verify wheel_base parameter in config/robot.yaml
```

### ODrive Issues

**Symptoms:**
- ODrive not detected
- Motor errors
- Communication timeouts

**Diagnosis:**
```bash
# Check ODrive connection
python tests/test_odrive_connection.py

# List USB devices
lsusb | grep ODrive

# Check serial ports
ls /dev/ttyACM*
```

**Solutions:**
```bash
# Fix permissions
sudo usermod -a -G dialout $USER
# Logout and login again

# Install ODrive tools
pip install odrive

# Configure udev rules
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="1209", ATTR{idProduct}=="0d[0-9][0-9]", MODE="0666"' | \
  sudo tee /etc/udev/rules.d/50-odrive.rules
sudo udevadm control --reload-rules

# Calibrate ODrive
python scripts/calibrate_odrive.py
```

---

## Navigation Issues

### Poor Navigation Performance

**Symptoms:**
- Robot gets stuck
- Inefficient paths
- Frequent collisions

**Diagnosis:**
```bash
# Check model inference manually
cd src/visualnav_transformer/deployment/src
python -c "
import time
import torch
print('Testing inference speed...')
# Manual timing test - implement specific model timing
print('Add your model loading and timing code here')
"

# Monitor navigation metrics
ros2 topic echo /navigation/metrics

# Analyze trajectory manually  
python -c "
import numpy as np
import matplotlib.pyplot as plt
# Add trajectory analysis code
print('Manual trajectory analysis - implement as needed')
"

# Check ROS2 bag recordings
ros2 bag info trajectory.db3
ros2 bag play trajectory.db3
```

**Solutions:**
```bash
# Improve map quality
# Re-record topological map with:
# - Better lighting
# - Smoother trajectories  
# - More waypoints
./record_bag.sh new_improved_map

# Adjust navigation parameters
# Edit config/models.yaml
goal_tolerance: 0.5      # meters
max_goal_distance: 5.0   # meters
obstacle_threshold: 0.3  # meters

# Try different model
./navigate.sh "--model gnm --dir my_map"  # Instead of vint
```

### Model Loading Issues

**Symptoms:**
- Model fails to load
- CUDA out of memory
- Import errors

**Diagnosis:**
```bash
# Check model files
ls -la src/visualnav_transformer/deployment/model_weights/

# Test model loading
python -c "
import torch
model = torch.load('path/to/model.pth')
print('Model loaded successfully')
"

# Check GPU memory
nvidia-smi
```

**Solutions:**
```bash
# Download correct model
cd src/visualnav_transformer/deployment/model_weights
wget <CORRECT_MODEL_URL>

# Reduce batch size for inference
# Edit navigation code to use smaller batches

# Use CPU inference if GPU issues
export CUDA_VISIBLE_DEVICES=""  # Force CPU mode
```

### Goal Selection Issues

**Symptoms:**
- Robot goes to wrong location
- Goal not reachable
- Navigation gets confused

**Solutions:**
```bash
# Verify goal indexing and visualize map
python -c "
import os
import cv2
import matplotlib.pyplot as plt

map_dir = 'src/visualnav_transformer/deployment/topomaps/images/my_map'
if os.path.exists(map_dir):
    images = sorted(os.listdir(map_dir))
    print(f'Map has {len(images)} waypoints')
    # Display first few images
    for i, img_name in enumerate(images[:5]):
        img_path = os.path.join(map_dir, img_name)
        img = cv2.imread(img_path)
        if img is not None:
            print(f'Waypoint {i}: {img_name} - Shape: {img.shape}')
else:
    print('Map directory not found')
"

# Check goal waypoint
ros2 topic pub /goal_waypoint std_msgs/msg/Int32 "data: 10"

# Re-create topological map with better coverage
./create_topomap.sh improved_map trajectory.db3 --dt 1.0
```

---

## Performance Issues

### Slow Inference

**Symptoms:**
- Low FPS navigation
- High latency responses
- Choppy robot movement

**Diagnosis:**
```bash
# Benchmark inference speed
python scripts/benchmark_inference.py

# Monitor system resources
htop
nvidia-smi -l 1

# Check topic delays
ros2 topic delay /camera/image_raw /waypoint
```

**Solutions:**
```bash
# Optimize GPU usage
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

# Reduce image resolution
# Edit config/camera_front.yaml
image_width: 320   # Reduce from 640
image_height: 240  # Reduce from 480

# Use model optimization
python scripts/optimize_model.py --backend tensorrt

# Increase process priority
sudo chrt -f 80 python navigate.py
```

### Memory Issues

**Symptoms:**
- Out of memory errors
- System freezing
- Swap usage high

**Solutions:**
```bash
# Reduce memory usage
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:256

# Clear CUDA cache
python -c "import torch; torch.cuda.empty_cache()"

# Monitor memory usage
free -h
watch -n 1 'cat /proc/meminfo | grep -E "MemTotal|MemFree|MemAvailable"'

# Add swap space (if needed)
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Network Latency

**Symptoms:**
- Delayed responses
- Topic message drops
- Inconsistent timing

**Solutions:**
```bash
# Optimize network settings
sudo sysctl -w net.core.rmem_max=134217728
sudo sysctl -w net.core.rmem_default=134217728

# Use efficient transport
export RMW_IMPLEMENTATION=rmw_cyclonedx_cpp

# Reduce message size
ros2 param set /usb_cam image_compressed true
```

---

## Hardware-Specific Issues

### Joystick Problems

**Symptoms:**
- Joystick not detected
- Buttons not responsive
- Inconsistent input

**Solutions:**
```bash
# Check joystick detection
ls /dev/input/js*
jstest /dev/input/js0

# Fix permissions
sudo usermod -a -G input $USER

# Install joystick tools
sudo apt install jstest-gtk

# Calibrate joystick
jstest-gtk
```

### Power Issues

**Symptoms:**
- Random shutdowns
- Voltage drops
- Inconsistent behavior

**Solutions:**
```bash
# Monitor power consumption
# Check battery voltage
# Verify power supply capacity

# Add power management
echo 'performance' | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor

# Check for brownouts
dmesg | grep -i "under-voltage"
```

---

## Software Environment Issues

### Python Environment

**Symptoms:**
- Import errors
- Version conflicts
- Package not found

**Solutions:**
```bash
# Check Python environment
which python
python --version
pip list | grep torch

# Fix Poetry environment
poetry shell
poetry install --no-cache

# Reset environment
rm -rf .venv
poetry install
```

### Dependency Conflicts

**Symptoms:**
- Version mismatch errors
- Conflicting packages
- Build failures

**Solutions:**
```bash
# Check dependency tree
pip show torch
poetry show --tree

# Update dependencies
poetry update

# Resolve conflicts manually
poetry add torch==1.13.0  # Specific version
```

---

## Development and Debugging

### Debugging Tools

```bash
# Enable debug logging
export RCUTILS_LOGGING_SEVERITY=DEBUG

# Use ROS2 debugging tools
ros2 run rqt_console rqt_console
ros2 run rqt_graph rqt_graph

# Monitor all topics
ros2 bag record -a -o debug_session
```

### Code Debugging

```bash
# Python debugging
python -m pdb navigate.py

# Add debug prints
print(f"Debug: waypoint={waypoint}, velocity={velocity}")

# Use logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Performance Profiling

```bash
# Profile Python code
python -m cProfile -o profile.stats navigate.py
python -c "import pstats; pstats.Stats('profile.stats').sort_stats('time').print_stats(10)"

# Monitor system performance
iotop  # I/O usage
nethogs  # Network usage
```

---

## Getting Help

### Before Asking for Help

1. **Check this troubleshooting guide**
2. **Search existing GitHub issues**
3. **Try the suggested solutions**
4. **Gather diagnostic information**

### Information to Include

When reporting issues, include:

```bash
# System information
uname -a
lsb_release -a
echo $ROS_DISTRO

# Package versions
pip list | grep -E "(torch|opencv|rclpy)"
ros2 pkg list | grep visualnav

# Error logs
journalctl -u ros2* --since "1 hour ago"
cat ~/.ros/log/latest/rosout.log

# Hardware information
lscpu
lsusb
nvidia-smi  # if applicable
```

### Support Channels

| Issue Type | Channel | Response Time |
|------------|---------|---------------|
| **Bugs** | GitHub Issues | 1-3 days |
| **Questions** | GitHub Discussions | 1-7 days |
| **Urgent Issues** | Discord/Slack | Hours |
| **Documentation** | Wiki/Docs PRs | 1-2 weeks |

### Community Resources

- **FAQ**: Frequently asked questions
- **Wiki**: Community knowledge base
- **Discord**: Real-time chat support
- **Forums**: Long-form discussions
- **Video Tutorials**: Step-by-step guides

---

## Prevention

### Regular Maintenance

```bash
# Weekly system updates
sudo apt update && sudo apt upgrade

# Monthly dependency updates
poetry update

# Quarterly recalibration
python scripts/calibrate_all.py
```

### Monitoring

```bash
# Set up system monitoring
sudo apt install htop iotop nethogs

# Monitor logs
tail -f ~/.ros/log/latest/rosout.log

# Track performance metrics
python scripts/performance_monitor.py --log-to-file
```

### Backup

```bash
# Backup configuration
tar -czf config_backup.tar.gz config/

# Backup trained models
cp -r model_weights/ model_weights_backup/

# Version control
git add . && git commit -m "Working configuration backup"
```
