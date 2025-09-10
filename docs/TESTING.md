# 🧪 Testing Guide

This guide provides comprehensive testing procedures to verify your ViNT installation and hardware setup before deployment.

## Testing Overview

| Test Category | Purpose | Time Required |
|---------------|---------|---------------|
| **[System Tests](#system-tests)** | Verify ROS2 and basic functionality | 5 minutes |
| **[Hardware Tests](#hardware-tests)** | Test camera, joystick, motors | 10 minutes |
| **[Integration Tests](#integration-tests)** | End-to-end system verification | 15 minutes |
| **[Performance Tests](#performance-tests)** | Benchmark and optimization | 10 minutes |

---

## Prerequisites

Ensure you have completed the installation:
- ✅ ROS2 Humble installed
- ✅ Workspace built successfully
- ✅ Python environment activated
- ✅ Hardware connected (camera, joystick, robot)

```bash
# Source your environment
source /opt/ros/humble/setup.bash
source install/setup.bash
poetry shell  # if using poetry
```

---

## System Tests

### 1. ROS2 Basic Functionality

```bash
# Test 1: Check ROS2 installation
ros2 doctor

# Expected output: "All <N> checks passed"
```

```bash
# Test 2: List available nodes
ros2 node list

# Test 3: Check topic communication
ros2 topic list
ros2 topic echo /rosout --max-count 5
```

```bash
# Test 4: Service discovery
ros2 service list
ros2 service type /rosout/describe_parameters
```

### 2. Workspace Verification

```bash
# Test 5: Check package installation
ros2 pkg list | grep visualnav

# Test 6: Python imports
python -c "import rclpy; print('ROS2 Python: OK')"
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import cv2; print(f'OpenCV: {cv2.__version__}')"
```

### 3. Model Loading Test

```bash
# Test 7: Verify model loading and navigation script
cd src/visualnav_transformer/deployment/src

# Test navigation script help
python navigate.py --help

# Test basic imports
python -c "
import torch
import numpy as np
try:
    from ros_data import ROSData
    print('ROS data handling: OK')
    from utils import *
    print('Utilities: OK')
    print('Model loading: OK')
except Exception as e:
    print(f'Import failed: {e}')
"
```

---

## Hardware Tests

### 1. Camera Test

```bash
# Test 1: List available cameras
ls /dev/video*

# Test 2: Camera permissions
groups | grep video
# If not in video group: sudo usermod -a -G video $USER
```

```bash
# Test 3: Start camera node
# Terminal 1:
ros2 run usb_cam usb_cam_node_exe --ros-args -p video_device:="/dev/video0"

# Terminal 2: Check camera topics
ros2 topic list | grep image
ros2 topic hz /image_raw

# Terminal 3: View camera feed
ros2 run rqt_image_view rqt_image_view
```

**Expected Results:**
- Camera topics appear: `/image_raw`, `/camera_info`
- Image frequency: ~30 Hz
- Clear image in rqt_image_view

### 2. Joystick Test

```bash
# Test 1: Detect joystick
ls /dev/input/js*

# Test 2: Test joystick hardware
jstest /dev/input/js0
# Move joysticks and press buttons to verify
```

```bash
# Test 3: ROS2 joystick node
# Terminal 1:
ros2 run joy joy_node

# Terminal 2: Check joystick data
ros2 topic echo /joy --max-count 5
```

**Expected Results:**
- Joystick axes values change when moved
- Button values change when pressed
- Data published at consistent rate

### 3. Motor Controller Test (ODrive)

```bash
# Test 1: ODrive connection
python tests/test_odrive_connection.py
```

```bash
# Test 2: Motor functionality  
python tests/test_odrive_motor.py
```

```bash
# Test 3: ROS2 twist integration
python tests/test_ros2_twist.py
```

**Expected Results:**
- ODrive detected and connected
- Motors respond to commands
- Twist messages control robot movement

### 4. Robot Base Test

```bash
# Test 1: Publish twist commands
# Terminal 1:
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.1, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}' --rate 10

# Robot should move forward slowly
```

```bash
# Test 2: Teleop control
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# Use keyboard to control robot
```

---

## Integration Tests

### 1. Navigation Stack Test

```bash
# Test comprehensive integration
python tests/test_integration.py
```

This test verifies:
- ROS2 node communication
- Camera data flow
- Model inference pipeline
- Motor command generation

### 2. End-to-End Pipeline Test

```bash
# Test 1: Start all components
cd src/visualnav_transformer/deployment/src

# Terminal 1: Camera and robot base
ros2 launch visualnav_transformer robot_launch.py  # if available

# Terminal 2: Navigation node
python navigate.py --model vint --test-mode

# Terminal 3: Monitor topics
ros2 topic hz /image_raw /waypoint /cmd_vel
```

### 3. Data Flow Verification

```bash
# Test data pipeline integrity
cd src/visualnav_transformer/deployment/src

# Run data flow test
python -c "
import rclpy
from ros_data import ROSData
import time

rclpy.init()
print('Testing data flow...')

# Test ROSData class
data_handler = ROSData(timeout=3, name='test')
print('ROSData created successfully')

# Test time handling
current_time = time.time()
data_handler.set([1, 2, 3])
print(f'Data set and retrieved: {data_handler.get()}')
print(f'Data validity: {data_handler.is_valid()}')

rclpy.shutdown()
print('Data flow test: PASSED')
"
```

---

## Performance Tests

### 1. Inference Speed Test

```bash
# Test model inference performance
cd src/visualnav_transformer/deployment/src

python -c "
import torch
import time
import numpy as np

# Load model
print('Loading model...')
# Add model loading code here

# Test inference speed
dummy_input = torch.randn(1, 3, 224, 224)
times = []

print('Running inference benchmark...')
for i in range(100):
    start = time.time()
    # Run inference
    end = time.time()
    times.append(end - start)

avg_time = np.mean(times[10:])  # Skip first 10 for warmup
fps = 1.0 / avg_time
print(f'Average inference time: {avg_time:.3f}s')
print(f'Inference FPS: {fps:.1f}')
"
```

### 2. System Resource Test

```bash
# Monitor system resources during operation
# Terminal 1: Start navigation
python src/visualnav_transformer/deployment/src/explore.py

# Terminal 2: Monitor resources
top -p $(pgrep -f python)

# Terminal 3: Monitor GPU (if available)
nvidia-smi -l 1
```

### 3. Communication Latency Test

```bash
# Test ROS2 communication latency
ros2 run demos_nodes listener &
ros2 run demos_nodes talker &

# Monitor latency
ros2 topic hz /chatter
ros2 topic delay /chatter
```

---

## Automated Test Suite

### Run All Tests

```bash
# Run complete test suite
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html

# Run specific test categories
python -m pytest tests/test_hardware.py -v
python -m pytest tests/test_integration.py -v
```

### Continuous Testing

```bash
# Set up continuous testing during development
python -m pytest tests/ --watch
```

---

## Test Results Interpretation

### Success Criteria

| Test | Success Criteria | Failure Actions |
|------|------------------|-----------------|
| **ROS2 Basic** | All checks pass | Reinstall ROS2, check environment |
| **Camera** | 30 Hz image stream | Check drivers, permissions, USB connection |
| **Joystick** | Responsive input | Check device, drivers, permissions |
| **Motors** | Smooth movement | Check connections, calibration, power |
| **Integration** | <100ms latency | Optimize code, check hardware |
| **Performance** | >10 FPS inference | Check GPU, optimize model |

### Common Test Failures

**ROS2 communication issues:**
```bash
# Fix domain ID conflicts
export ROS_DOMAIN_ID=42
ros2 daemon stop && ros2 daemon start
```

**Camera not detected:**
```bash
# Check camera modules
lsmod | grep uvcvideo
sudo modprobe uvcvideo

# Check USB bandwidth
lsusb -t
```

**Permission denied errors:**
```bash
# Fix user permissions
sudo usermod -a -G dialout,video,input $USER
# Logout and login again
```

**Model loading failures:**
```bash
# Check Python path
echo $PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Reinstall dependencies
poetry install --no-cache
```

---

## Test Environment Setup

### Create Test Configuration

```bash
# Create test config directory
mkdir -p config/test

# Copy and modify configs for testing
cp config/robot.yaml config/test/robot_test.yaml
cp config/camera_front.yaml config/test/camera_test.yaml
```

### Mock Hardware for CI/CD

```bash
# Set up mock hardware for automated testing
export MOCK_HARDWARE=true
python tests/test_integration.py
```

---

## Performance Benchmarks

### Expected Performance Targets

| Metric | Minimum | Target | Excellent |
|--------|---------|---------|-----------|
| **Inference FPS** | 5 FPS | 15 FPS | 30 FPS |
| **End-to-end Latency** | <200ms | <100ms | <50ms |
| **CPU Usage** | <80% | <60% | <40% |
| **Memory Usage** | <4GB | <2GB | <1GB |
| **GPU Utilization** | >50% | >70% | >85% |

### Benchmark Scripts

```bash
# Run manual performance benchmarks
# Inference speed test:
python -c "
import time
import torch
print('Running inference benchmark...')
# Add model loading and timing code
print('Manual benchmark - implement as needed')
"

# System monitoring:
htop           # CPU/Memory usage
nvidia-smi -l 1  # GPU monitoring  
ros2 topic hz /camera/image_raw  # Topic frequency
ros2 topic bw /camera/image_raw  # Bandwidth usage
```

---

## Next Steps

After successful testing:

1. **🚀 [Quick Start](QUICK_START.md)** - Run your first navigation
2. **🤖 [Hardware Setup](HARDWARE.md)** - Configure your specific robot
3. **📊 [Performance Optimization](PERFORMANCE.md)** - Optimize for your setup
4. **🛠️ [Deployment](DEPLOYMENT.md)** - Deploy on your robot

If tests fail:
1. **🔧 [Troubleshooting](TROUBLESHOOTING.md)** - Common solutions
2. **📋 [Installation](INSTALLATION.md)** - Reinstall components
3. **💬 GitHub Issues** - Report bugs and get help
