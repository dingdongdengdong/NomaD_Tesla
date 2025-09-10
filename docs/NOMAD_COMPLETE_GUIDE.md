# 🧭 NoMaD Complete Guide: Hardware, Testing, Training & Deployment

**NoMaD (Goal Masking Diffusion Policies)** is a diffusion-based navigation model designed for autonomous exploration and navigation in unknown environments.

## 📋 Table of Contents

1. [Overview & Features](#overview--features)
2. [Hardware Requirements](#hardware-requirements)
3. [Software Installation](#software-installation)
4. [Testing NoMaD](#testing-nomad)
5. [Training NoMaD](#training-nomad)
6. [Deployment & Running](#deployment--running)
7. [Advanced Configuration](#advanced-configuration)
8. [Troubleshooting](#troubleshooting)
9. [Performance Optimization](#performance-optimization)

---

## 🎯 Overview & Features

### What is NoMaD?

NoMaD is a **diffusion-based navigation model** that excels at:
- ✅ **Autonomous exploration** without prior maps
- ✅ **Goal-directed navigation** using diffusion policies
- ✅ **Handling uncertainty** in navigation decisions
- ✅ **Multi-modal trajectory generation**
- ✅ **Robust performance** in unknown environments

### Key Advantages over ViNT/GNM

| Feature | ViNT/GNM | NoMaD |
|---------|----------|-------|
| **Map Requirement** | Requires topological map | No map needed |
| **Exploration** | Limited | Excellent |
| **Uncertainty Handling** | Basic | Advanced (diffusion) |
| **Multi-modal Outputs** | Single trajectory | Multiple trajectory options |
| **Unknown Environments** | Struggles | Designed for this |

### Research Paper
[NoMaD: Goal Masking Diffusion Policies for Navigation and Exploration](https://general-navigation-models.github.io/nomad/index.html)

---

## 🖥️ Hardware Requirements

### Minimum Hardware Requirements

| Component | Minimum Spec | Recommended | Notes |
|-----------|-------------|-------------|-------|
| **GPU** | NVIDIA GTX 1080 (8GB VRAM) | RTX 3080+ (16GB+ VRAM) | Critical for diffusion inference |
| **CPU** | Intel i5-8400 / AMD Ryzen 5 | Intel i7-10700K / AMD Ryzen 7 | Multi-core for data processing |
| **RAM** | 16GB | 32GB+ | NoMaD uses more memory than ViNT |
| **Storage** | 50GB SSD | 100GB+ NVMe SSD | Fast I/O for training data |
| **OS** | Ubuntu 20.04+ | Ubuntu 22.04 LTS | ROS2 Humble compatibility |

### Robot Hardware Requirements

#### Essential Components
```bash
# Robot Platform
- Differential drive robot (TurtleBot, LoCoBot, etc.)
- Maximum speed: 0.5 m/s recommended
- Minimum turning radius: 0.3m

# Sensors
- RGB Camera (wide-angle preferred)
  - Resolution: 640x480 minimum
  - FPS: 30 recommended
  - USB 3.0 connection preferred

# Control Interface  
- Joystick/Gamepad for safety override
- Emergency stop capability
- WiFi or wired connection to compute platform
```

#### Optional Components
```bash
# Enhanced Hardware
- IMU sensor for better odometry
- LiDAR for safety (collision avoidance)
- Additional cameras for 360° coverage
- ODrive motor controller for precise control
```

### Compute Platform Options

#### Option 1: Desktop Workstation
```bash
# Recommended Desktop Setup
GPU: NVIDIA RTX 4080/4090 (16-24GB VRAM)
CPU: Intel i9-13900K / AMD Ryzen 9 7950X
RAM: 64GB DDR5
Storage: 1TB NVMe SSD + 2TB HDD
Power: 850W+ PSU
```

#### Option 2: Mobile Platform (Robot-mounted)
```bash
# NVIDIA Jetson AGX Orin (64GB)
- GPU: 2048-core Ampere
- CPU: 12-core ARM Cortex-A78AE
- RAM: 64GB LPDDR5
- Power: 15-60W configurable
- Note: May need model optimization for real-time performance
```

#### Option 3: Laptop Development
```bash
# Gaming Laptop Minimum
GPU: NVIDIA RTX 3070 (8GB VRAM)
CPU: Intel i7-11800H / AMD Ryzen 7 5800H
RAM: 32GB DDR4
Storage: 512GB NVMe SSD
Power: 150W+ charger
```

---

## 💾 Software Installation

### Step 1: Base System Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install essential packages
sudo apt install -y \
    build-essential \
    cmake \
    git \
    curl \
    wget \
    python3-dev \
    python3-pip
```

### Step 2: NVIDIA Drivers & CUDA

```bash
# Install NVIDIA drivers (if not already installed)
sudo apt install nvidia-driver-525  # or latest stable

# Install CUDA 11.8 (compatible with PyTorch)
wget https://developer.download.nvidia.com/compute/cuda/11.8.0/local_installers/cuda_11.8.0_520.61.05_linux.run
sudo sh cuda_11.8.0_520.61.05_linux.run

# Add to PATH
echo 'export PATH=/usr/local/cuda-11.8/bin${PATH:+:${PATH}}' >> ~/.bashrc
echo 'export LD_LIBRARY_PATH=/usr/local/cuda-11.8/lib64${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}' >> ~/.bashrc
source ~/.bashrc

# Verify installation
nvidia-smi
nvcc --version
```

### Step 3: ROS2 Humble Installation

```bash
# Add ROS2 repository
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | sudo apt-key add -
sudo sh -c 'echo "deb [arch=$(dpkg --print-architecture)] http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" > /etc/apt/sources.list.d/ros2-latest.list'

# Install ROS2 Humble
sudo apt update
sudo apt install ros-humble-desktop -y

# Install additional packages
sudo apt install -y \
    ros-humble-usb-cam \
    ros-humble-joy \
    ros-humble-teleop-twist-keyboard \
    python3-colcon-common-extensions \
    python3-rosdep

# Initialize rosdep
sudo rosdep init
rosdep update

# Source ROS2
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### Step 4: Python Environment Setup

```bash
# Install Miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh

# Clone repository (use the actual repository)
# Note: Replace with your actual repository URL
git clone https://github.com/dingdongdengdong/NomaD_Tesla.git
cd NomaD_Tesla
# OR if you have the visualnav-transformer-ros2 fork:
# git clone https://github.com/your-username/visualnav-transformer-ros2
# cd visualnav-transformer-ros2

# Create NoMaD training environment
cd src/visualnav_transformer/train
conda env create -f train_environment.yml
conda activate nomad_train

# Install training package
pip install -e .
```

### Step 5: Install Diffusion Policy (Essential for NoMaD)

```bash
# Install diffusion-related packages
pip install diffusers==0.21.0
pip install transformers
pip install accelerate

# Alternative: Install from conda-forge
# conda install -c conda-forge diffusers

# Verify installation
python -c "
try:
    import diffusers
    from diffusers.schedulers.scheduling_ddpm import DDPMScheduler
    print(f'✅ Diffusers version: {diffusers.__version__}')
    scheduler = DDPMScheduler(num_train_timesteps=1000)
    print('✅ DDPM Scheduler working')
except Exception as e:
    print(f'❌ Installation failed: {e}')
"
```

### Step 6: Build ROS2 Workspace

```bash
# Return to project root
cd /path/to/visualnav-transformer-ros2

# Source ROS2 and build
source /opt/ros/humble/setup.bash
colcon build --symlink-install

# Source workspace
source install/setup.bash
echo "source $(pwd)/install/setup.bash" >> ~/.bashrc
```

---

## 🧪 Testing NoMaD

### Hardware Testing

#### Test 1: GPU and CUDA
```bash
# Test CUDA availability
python -c "
import torch
print(f'CUDA available: {torch.cuda.is_available()}')
print(f'CUDA version: {torch.version.cuda}')
print(f'GPU count: {torch.cuda.device_count()}')
if torch.cuda.is_available():
    print(f'GPU name: {torch.cuda.get_device_name(0)}')
    print(f'GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB')
"
```

#### Test 2: Camera Hardware
```bash
# List available cameras
ls /dev/video*

# Test camera with v4l-utils
sudo apt install v4l-utils
v4l2-ctl --list-devices
v4l2-ctl --device=/dev/video0 --list-formats-ext

# Test ROS2 camera
ros2 run usb_cam usb_cam_node_exe --ros-args -p video_device:="/dev/video0"

# In another terminal, check camera topics
ros2 topic list | grep image
ros2 topic hz /image_raw
```

#### Test 3: Joystick/Controller
```bash
# Install joystick tools
sudo apt install jstest-gtk

# Test joystick hardware
ls /dev/input/js*
jstest /dev/input/js0

# Test ROS2 joystick
ros2 run joy joy_node
ros2 topic echo /joy
```

### Software Testing

#### Test 4: NoMaD Model Loading
```bash
# Test NoMaD imports
python -c "
try:
    from visualnav_transformer.train.vint_train.models.nomad.nomad import NoMaDModel
    from visualnav_transformer.train.vint_train.models.nomad.nomad_vint import NoMaDViNT
    print('✅ NoMaD models imported successfully')
except ImportError as e:
    print(f'❌ Import failed: {e}')
"

# Test diffusion policy
python -c "
try:
    from diffusers.schedulers.scheduling_ddpm import DDPMScheduler
    scheduler = DDPMScheduler(num_train_timesteps=1000)
    print('✅ Diffusion policy working')
except Exception as e:
    print(f'❌ Diffusion policy failed: {e}')
"
```

#### Test 5: NoMaD Configuration
```bash
# Test configuration loading
cd src/visualnav_transformer/deployment/src
python -c "
import yaml
import os

# Test model config
if os.path.exists('../../config/models.yaml'):
    with open('../../config/models.yaml', 'r') as f:
        models = yaml.safe_load(f)
    if 'nomad' in models:
        print('✅ NoMaD model configuration found')
        print(f'Config path: {models[\"nomad\"][\"config_path\"]}')
        print(f'Checkpoint path: {models[\"nomad\"][\"ckpt_path\"]}')
    else:
        print('❌ NoMaD not found in model config')
else:
    print('❌ Model config file not found')
"
```

### Integration Testing

#### Test 6: End-to-End Pipeline Test
```bash
# Test exploration script help
cd src/visualnav_transformer/deployment/src
python explore.py --help

# Test with dummy model (no actual model file needed for this test)
python -c "
import argparse
import sys
sys.path.append('.')

try:
    from explore import main
    print('✅ Exploration script imports work')
except ImportError as e:
    print(f'❌ Exploration script import failed: {e}')
"
```

#### Test 7: ROS2 Integration Test
```bash
# Test ROS2 node creation
python -c "
import rclpy
try:
    rclpy.init()
    from rclpy.node import Node
    
    class TestNode(Node):
        def __init__(self):
            super().__init__('nomad_test_node')
            
    node = TestNode()
    print('✅ ROS2 node creation successful')
    rclpy.shutdown()
except Exception as e:
    print(f'❌ ROS2 node creation failed: {e}')
"
```

---

## 🧠 Training NoMaD

### Data Preparation

#### Step 1: Collect Training Data

```bash
# Option A: Use existing datasets
mkdir -p data/datasets

# Download RECON dataset
wget https://drive.google.com/file/d/dataset_id/recon_dataset.zip
unzip recon_dataset.zip -d data/datasets/

# Download TartanDrive dataset
git clone https://github.com/castacks/tartan_drive data/datasets/tartan_drive
```

#### Step 2: Record Your Own Data (Recommended)

```bash
# Set up data recording
cd src/visualnav_transformer/deployment/src

# Make script executable (if needed)
chmod +x record_bag.sh

# Record demonstration trajectories
./record_bag.sh nomad_training_data

# This ROS2 script will:
# 1. Launch USB camera node (/image_raw topic)
# 2. Start joystick teleop for manual control
# 3. Record ROS2 bag with: /image_raw, /cmd_vel, /odom, /joy
# 4. Create 4 tmux panes for easy monitoring

# The script creates the following setup:
# - Pane 0: USB camera node
# - Pane 1: Joystick teleop
# - Pane 2: Robot base connection
# - Pane 3: ROS2 bag recording

# Record multiple environments:
# - Indoor hallways
# - Outdoor paths  
# - Different lighting conditions
# - Various terrain types

# Stop recording: Press CTRL+C in the bag recording pane
# Close all panes: tmux kill-session -t <session_name>
```

#### Step 3: Process Recorded Data

```bash
# Process ROS2 bags to NoMaD training format
cd src/visualnav_transformer/train

python process_bags.py \
    --data_dir ../deployment/topomaps/bags \
    --output_dir data/processed/my_nomad_data \
    --image_topic /camera/image_raw \
    --odom_topic /odom \
    --downsample_rate 3

# Create train/test splits
python data_split.py \
    --data_dir data/processed/my_nomad_data \
    --train_ratio 0.8 \
    --val_ratio 0.1 \
    --test_ratio 0.1
```

### Training Configuration

#### Step 4: Configure NoMaD Training

Create `config/nomad_custom.yaml`:

```yaml
project_name: my_nomad_model
run_name: nomad_custom_v1

# Training setup
use_wandb: true  # Set to false if no W&B account
train: true
batch_size: 128  # Reduce if GPU memory limited
epochs: 100
gpu_ids: [0]
num_workers: 8   # Adjust based on CPU cores
lr: 1e-4
optimizer: adamw
scheduler: "cosine"
warmup: true
warmup_epochs: 4
seed: 42

# Model parameters
model_type: nomad
vision_encoder: nomad_vint
encoding_size: 256
obs_encoder: efficientnet-b0

# Diffusion model parameters
num_diffusion_iters: 10
goal_mask_prob: 0.5

# Data parameters
normalize: true
context_type: temporal
context_size: 3
image_size: [96, 96]  # Smaller for faster training

# Action prediction
len_traj_pred: 8
learn_angle: false

# Distance bounds
distance:
  min_dist_cat: 0
  max_dist_cat: 20
action:
  min_dist_cat: 3
  max_dist_cat: 20

# Your dataset configuration
datasets:
  my_nomad_data:
    data_folder: data/processed/my_nomad_data
    train: data/data_splits/my_nomad_data/train/
    test: data/data_splits/my_nomad_data/test/
    end_slack: 3
    goals_per_obs: 1
    negative_mining: true

# Logging
print_log_freq: 100
eval_freq: 5
wandb_log_freq: 50
```

#### Step 5: Start Training

```bash
# Activate training environment
conda activate nomad_train

# Start training
python train.py -c config/nomad_custom.yaml

# Monitor training progress
# - Check console output for loss metrics
# - View Weights & Biases dashboard (if enabled)
# - Monitor GPU usage: nvidia-smi -l 1
```

### Training Monitoring

#### Track Training Progress

```bash
# Monitor GPU usage
watch -n 1 nvidia-smi

# Monitor training logs
tail -f logs/my_nomad_model/train.log

# Check training checkpoints
ls -la logs/my_nomad_model/checkpoints/
```

#### Weights & Biases Setup (Optional)

```bash
# Install W&B
pip install wandb

# Login to W&B
wandb login

# Your training metrics will be logged to: 
# https://wandb.ai/your_username/my_nomad_model
```

### Training Optimization

#### Memory Optimization

```bash
# If running out of GPU memory:
# 1. Reduce batch size in config
batch_size: 64  # or 32

# 2. Use gradient checkpointing
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

# 3. Mixed precision training
# Add to config:
use_amp: true
```

#### Speed Optimization

```bash
# Use more data workers (if CPU allows)
num_workers: 16  # Up to CPU core count

# Use SSD for dataset storage
# Move data to fast storage:
mv data/processed /path/to/fast/ssd/storage/
```

---

## 🚀 Deployment & Running

### Pre-trained Models

#### Download Pre-trained NoMaD Model

```bash
# Create model weights directory
mkdir -p src/visualnav_transformer/deployment/model_weights

# Download pre-trained NoMaD model
cd src/visualnav_transformer/deployment/model_weights
wget https://drive.google.com/file/d/nomad_model_id/nomad_pretrained.pth

# Verify model download
ls -la nomad_pretrained.pth
```

#### Configure Model

Edit `config/models.yaml`:

```yaml
nomad:
  config_path: "src/visualnav_transformer/train/config/nomad.yaml"
  ckpt_path: "src/visualnav_transformer/deployment/model_weights/nomad_pretrained.pth"
```

### Robot Setup

#### Step 1: Hardware Preparation

```bash
# 1. Connect camera to robot
# 2. Connect joystick to compute platform
# 3. Ensure robot base is powered and connected
# 4. Test all connections

# Verify hardware
ros2 run usb_cam usb_cam_node_exe --ros-args -p video_device:="/dev/video0"
ros2 run joy joy_node
```

#### Step 2: Robot Configuration

Edit `config/robot.yaml`:

```yaml
# Robot physical parameters
max_v: 0.3          # Conservative for exploration
max_w: 0.6          # Conservative turning
wheel_base: 0.235   # Your robot's wheelbase
frame_rate: 20      # Reduce for stability

# Safety parameters
emergency_stop_topic: "/emergency_stop"
max_goal_distance: 5.0     # Conservative for exploration
collision_threshold: 0.3   # Safe distance from obstacles
```

### Exploration Modes

#### Mode 1: Free Exploration

```bash
cd src/visualnav_transformer/deployment/src

# Start free exploration
python explore.py --model nomad --mode free

# With custom parameters
python explore.py \
    --model nomad \
    --mode free \
    --exploration-radius 10.0 \
    --max-time 600 \
    --safety-distance 0.5
```

#### Mode 2: Bounded Exploration

```bash
# Explore within defined boundaries
python explore.py \
    --model nomad \
    --mode bounded \
    --bounds "[[0,0], [10,10]]" \
    --max-time 1200
```

#### Mode 3: Goal-Directed Exploration

```bash
# Explore toward specific areas
python explore.py \
    --model nomad \
    --mode directed \
    --target-regions "kitchen,living_room" \
    --exploration-strategy "frontier"
```

### Safety Systems

#### Emergency Stop Setup

```bash
# Terminal 1: Run exploration
python explore.py --model nomad

# Terminal 2: Emergency stop (if needed)
ros2 topic pub /emergency_stop std_msgs/msg/Bool "data: true"

# Terminal 3: Monitor robot state
ros2 topic echo /cmd_vel
ros2 topic echo /odom
```

#### Joystick Override

```bash
# Start joystick teleop (runs automatically with exploration)
python joy_teleop.py

# Joystick controls:
# - Hold deadman switch for manual control
# - Release to return to autonomous mode
# - Emergency button for immediate stop
```

### Monitoring & Visualization

#### Real-time Monitoring

```bash
# Terminal 1: Run visualization
python scripts/visualize.py

# Terminal 2: Monitor topics
ros2 topic hz /camera/image_raw /waypoint /cmd_vel

# Terminal 3: System monitoring
htop
nvidia-smi -l 1
```

#### Data Logging

```bash
# Record exploration session
ros2 bag record \
    /camera/image_raw \
    /cmd_vel \
    /odom \
    /waypoint \
    -o exploration_session

# Analyze recorded data later
ros2 bag info exploration_session.db3
ros2 bag play exploration_session.db3
```

---

## ⚙️ Advanced Configuration

### Model Optimization

#### TensorRT Optimization (for Jetson)

```bash
# Install TensorRT
sudo apt install tensorrt

# Optimize NoMaD model for inference
python -c "
import torch
import torch.nn as nn
from torch2trt import torch2trt

# Load your trained model
model = torch.load('model_weights/nomad_model.pth')
model.eval()

# Create example input
x = torch.randn(1, 3, 96, 96).cuda()

# Convert to TensorRT
model_trt = torch2trt(model, [x])

# Save optimized model
torch.save(model_trt.state_dict(), 'model_weights/nomad_trt.pth')
print('TensorRT optimization completed')
"
```

#### ONNX Export

```bash
# Export to ONNX for cross-platform compatibility
python -c "
import torch
import onnx

# Load model
model = torch.load('model_weights/nomad_model.pth')
model.eval()

# Export to ONNX
dummy_input = torch.randn(1, 3, 96, 96)
torch.onnx.export(
    model,
    dummy_input,
    'model_weights/nomad_model.onnx',
    verbose=True,
    input_names=['image'],
    output_names=['waypoints']
)
print('ONNX export completed')
"
```

### Multi-Robot Deployment

#### Robot 1 Configuration

```bash
# Set unique ROS domain
export ROS_DOMAIN_ID=1

# Run exploration with robot ID
python explore.py \
    --model nomad \
    --robot-id robot_1 \
    --exploration-radius 5.0
```

#### Robot 2 Configuration

```bash
# Set different ROS domain
export ROS_DOMAIN_ID=2

# Run exploration with different robot ID
python explore.py \
    --model nomad \
    --robot-id robot_2 \
    --exploration-radius 5.0
```

### Cloud Integration

#### Remote Inference Server

```bash
# Set up model server
python -c "
import flask
import torch
from flask import Flask, request, jsonify

app = Flask(__name__)
model = torch.load('model_weights/nomad_model.pth')

@app.route('/predict', methods=['POST'])
def predict():
    # Handle image input and return waypoints
    pass

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
"

# Configure robot for remote inference
export MODEL_SERVER_URL="http://your-server:8080"
python explore.py --model nomad --remote-inference
```

---

## 🔧 Troubleshooting

### Common Issues

#### Issue 1: CUDA Out of Memory

**Symptoms:**
```
RuntimeError: CUDA out of memory
```

**Solutions:**
```bash
# Reduce batch size
# Edit config file:
batch_size: 32  # or 16

# Use gradient checkpointing
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:256

# Clear CUDA cache
python -c "import torch; torch.cuda.empty_cache()"

# Check GPU memory usage
nvidia-smi
```

#### Issue 2: Diffusion Policy Import Error

**Symptoms:**
```
ImportError: No module named 'diffusers'
```

**Solutions:**
```bash
# Reinstall diffusion policy
pip uninstall diffusers
pip install diffusers==0.11.1

# Install from source
git clone https://github.com/real-stanford/diffusion_policy.git
cd diffusion_policy
pip install -e .

# Verify installation
python -c "import diffusers; print(diffusers.__version__)"
```

#### Issue 3: Slow Inference Speed

**Symptoms:**
- Low FPS (< 5 Hz)
- Robot jerky movement
- High latency

**Solutions:**
```bash
# Optimize inference
# 1. Use smaller image size
image_size: [64, 64]  # Instead of [96, 96]

# 2. Reduce diffusion steps
num_diffusion_iters: 5  # Instead of 10

# 3. Use mixed precision
model.half()  # Use FP16

# 4. Enable CUDA optimization
torch.backends.cudnn.benchmark = True
```

#### Issue 4: Robot Not Moving

**Symptoms:**
- Model outputs waypoints but robot doesn't move
- `/cmd_vel` topic not publishing

**Solutions:**
```bash
# Check ROS2 connections
ros2 topic list | grep cmd_vel
ros2 topic echo /cmd_vel

# Verify robot configuration
cat config/robot.yaml

# Test direct robot control
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
    '{linear: {x: 0.1}, angular: {z: 0.0}}'

# Check emergency stop status
ros2 topic echo /emergency_stop
```

#### Issue 5: Poor Exploration Performance

**Symptoms:**
- Robot gets stuck
- Doesn't explore effectively
- Repetitive behavior

**Solutions:**
```bash
# Adjust exploration parameters
python explore.py \
    --model nomad \
    --exploration-radius 3.0 \
    --safety-distance 0.3 \
    --exploration-strategy "entropy"

# Retrain with more diverse data
# Record training data in various environments

# Check model quality
python -c "
import torch
model = torch.load('model_weights/nomad_model.pth')
print('Model parameters:', sum(p.numel() for p in model.parameters()))
"
```

### Debugging Tools

#### Enable Debug Logging

```bash
# Enable verbose ROS2 logging
export RCUTILS_LOGGING_SEVERITY=DEBUG

# Enable NoMaD debug output
python explore.py --model nomad --verbose --debug
```

#### Performance Profiling

```bash
# Profile Python code
python -m cProfile -o nomad_profile.stats explore.py --model nomad

# Analyze profile
python -c "
import pstats
p = pstats.Stats('nomad_profile.stats')
p.sort_stats('cumulative').print_stats(10)
"

# GPU profiling
pip install py3nvml
python -c "
import py3nvml.py3nvml as nvml
nvml.nvmlInit()
handle = nvml.nvmlDeviceGetHandleByIndex(0)
info = nvml.nvmlDeviceGetMemoryInfo(handle)
print(f'GPU Memory: {info.used/1e6:.0f}/{info.total/1e6:.0f} MB')
"
```

### Log Analysis

#### Check Training Logs

```bash
# View training progress
tail -f logs/my_nomad_model/train.log

# Search for specific errors
grep -i "error\|failed\|exception" logs/my_nomad_model/train.log

# Check loss convergence
grep "Loss:" logs/my_nomad_model/train.log | tail -20
```

#### Check Deployment Logs

```bash
# Monitor ROS2 logs
ros2 log show

# Check specific node logs
journalctl -u your_nomad_service --follow

# Monitor system resources
dmesg | tail -20
```

---

## 🚄 Performance Optimization

### Training Optimization

#### Data Loading Optimization

```bash
# Use fast storage for datasets
# Move to NVMe SSD:
sudo mkdir /mnt/fast_ssd
sudo mount /dev/nvme0n1 /mnt/fast_ssd
mv data/processed /mnt/fast_ssd/

# Increase data workers
num_workers: 16  # Match CPU cores

# Use memory mapping
use_mmap: true
```

#### Mixed Precision Training

```yaml
# Add to training config
use_amp: true
amp_opt_level: "O1"

# Gradient scaling
grad_scale: true
```

#### Multi-GPU Training

```bash
# Use multiple GPUs
export CUDA_VISIBLE_DEVICES=0,1

# Update config
gpu_ids: [0, 1]
batch_size: 256  # Increase with more GPUs
```

### Inference Optimization

#### Model Optimization

```python
# Optimize model for inference
import torch

# Load model
model = torch.load('nomad_model.pth')
model.eval()

# Compile model (PyTorch 2.0+)
model = torch.compile(model)

# Use TorchScript
scripted_model = torch.jit.script(model)
scripted_model.save('nomad_optimized.pt')
```

#### Batch Processing

```python
# Process multiple images at once
batch_size = 4  # Adjust based on GPU memory
images = torch.stack([img1, img2, img3, img4])
with torch.no_grad():
    waypoints = model(images)
```

### Real-time Performance

#### System Optimization

```bash
# Set CPU governor to performance
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor

# Increase process priority
sudo chrt -f 80 python explore.py --model nomad

# Disable swap
sudo swapoff -a

# Optimize network stack
sudo sysctl -w net.core.rmem_max=134217728
```

#### Memory Optimization

```bash
# Preallocate GPU memory
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

# Use memory pool
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512

# Monitor memory usage
python -c "
import psutil
import torch
print(f'CPU Memory: {psutil.virtual_memory().percent}%')
print(f'GPU Memory: {torch.cuda.memory_allocated()/1e9:.1f}GB')
"
```

### Benchmark Results

#### Expected Performance Targets

| Platform | Inference FPS | Training Speed | Memory Usage |
|----------|---------------|----------------|--------------|
| **RTX 4090** | 30+ FPS | 1.2 epochs/hour | 12GB VRAM |
| **RTX 3080** | 20+ FPS | 0.8 epochs/hour | 8GB VRAM |
| **Jetson AGX Orin** | 10+ FPS | N/A (inference only) | 4GB VRAM |
| **RTX 3070 Laptop** | 15+ FPS | 0.6 epochs/hour | 6GB VRAM |

#### Performance Testing

```bash
# Benchmark inference speed
python -c "
import time
import torch
from your_model import load_nomad_model

model = load_nomad_model()
dummy_input = torch.randn(1, 3, 96, 96).cuda()

# Warmup
for _ in range(10):
    _ = model(dummy_input)

# Benchmark
times = []
for _ in range(100):
    start = time.time()
    with torch.no_grad():
        _ = model(dummy_input)
    torch.cuda.synchronize()
    times.append(time.time() - start)

avg_time = sum(times) / len(times)
fps = 1.0 / avg_time
print(f'Average inference time: {avg_time*1000:.1f}ms')
print(f'Inference FPS: {fps:.1f}')
"
```

---

## 📚 Additional Resources

### Documentation Links
- **NoMaD Paper**: https://general-navigation-models.github.io/nomad/index.html
- **Diffusion Policy**: https://github.com/real-stanford/diffusion_policy
- **ROS2 Humble Docs**: https://docs.ros.org/en/humble/
- **PyTorch Documentation**: https://pytorch.org/docs/

### Community Resources
- **GitHub Issues**: Report problems and get help
- **Discord/Slack**: Real-time community support
- **Research Papers**: Latest advances in diffusion-based navigation

### Development Tools
- **Weights & Biases**: Experiment tracking
- **TensorBoard**: Training visualization
- **RViz2**: Robot visualization
- **Gazebo**: Simulation testing

---

This comprehensive guide should get you started with NoMaD from hardware setup through advanced deployment. For specific issues or advanced use cases, refer to the troubleshooting section or community resources.
