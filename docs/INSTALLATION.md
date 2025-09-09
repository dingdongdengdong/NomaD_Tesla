# 🛠️ Installation Guide

This guide provides comprehensive instructions for installing and setting up the Visual Navigation Transformer (ViNT) models with ROS2 on Ubuntu 22.04.

## System Requirements

### Operating System
- **Ubuntu 22.04 LTS** (ARM64 or x86_64)
- **ROS2 Humble Hawksbill**
- **Python 3.10+**

### Hardware Requirements
- **Minimum**: 8GB RAM, 20GB storage
- **Recommended**: 16GB RAM, 50GB storage, CUDA-capable GPU
- **Robot Hardware**: RGB camera, joystick/gamepad, robot platform

## Installation Methods

Choose the installation method that best fits your needs:

| Method | Best For | Complexity | Setup Time |
|--------|----------|------------|------------|
| **[Docker](#docker-installation)** | Testing, quick start | Low | 10 minutes |
| **[Native ROS2](#native-ros2-installation)** | Development, production | Medium | 30 minutes |
| **[Development Setup](#development-installation)** | Contributing, customization | High | 45 minutes |

---

## Docker Installation

### Prerequisites
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install NVIDIA Docker (for GPU support)
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update && sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker
```

### Build and Run
```bash
# Clone repository
git clone https://github.com/RobotecAI/visualnav-transformer-ros2
cd visualnav-transformer-ros2

# Build Docker image
docker build -t visualnav_transformer:latest .

# Run container
docker run -it --gpus=all --net=host visualnav_transformer:latest
```

**→ Continue with [Quick Start Guide](QUICK_START.md) for Docker usage.**

---

## Native ROS2 Installation

### Step 1: Install ROS2 Humble

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install software-properties-common curl -y

# Add ROS2 repository
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | sudo apt-key add -
sudo sh -c 'echo "deb [arch=$(dpkg --print-architecture)] http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" > /etc/apt/sources.list.d/ros2-latest.list'

# Install ROS2 Humble
sudo apt update
sudo apt install ros-humble-desktop ros-humble-rmw-fastrtps* ros-humble-rmw-cyclonedx* -y
```

### Step 2: Install ROS2 Development Tools

```bash
# Development tools
sudo apt install python3-colcon-common-extensions python3-rosdep python3-argcomplete -y

# Initialize rosdep
sudo rosdep init
rosdep update

# Source ROS2 (add to ~/.bashrc for persistence)
source /opt/ros/humble/setup.bash
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
```

### Step 3: Install Required ROS2 Packages

```bash
# Core packages
sudo apt install ros-humble-usb-cam ros-humble-joy ros-humble-teleop-twist-keyboard -y
sudo apt install ros-humble-geometry-msgs ros-humble-sensor-msgs ros-humble-std-msgs -y

# Additional useful packages
sudo apt install ros-humble-rqt-image-view ros-humble-rviz2 -y
```

### Step 4: Python Environment Setup

```bash
# Install Poetry (modern Python dependency management)
curl -sSL https://install.python-poetry.org | python3 -

# Add Poetry to PATH
export PATH="$HOME/.local/bin:$PATH"
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc

# Clone repository
git clone https://github.com/RobotecAI/visualnav-transformer-ros2
cd visualnav-transformer-ros2

# Install Python dependencies
poetry install

# Activate environment
poetry shell
```

### Step 5: Install Additional Python Dependencies

```bash
# ROS2 Python packages
pip install rclpy
pip install sensor-msgs-py geometry-msgs-py std-msgs-py

# Install training dependencies
cd src/visualnav_transformer/train
pip install -e .
cd ../../..

# Install diffusion policy (for NoMaD model)
git clone https://github.com/real-stanford/diffusion_policy.git
pip install -e diffusion_policy/
```

### Step 6: Build ROS2 Workspace

```bash
# Source ROS2
source /opt/ros/humble/setup.bash

# Build workspace
colcon build --symlink-install

# Source workspace
source install/setup.bash
echo "source $(pwd)/install/setup.bash" >> ~/.bashrc
```

### Step 7: Install Optional Dependencies

```bash
# For visualization
sudo apt install ffmpeg -y

# For camera debugging
sudo apt install v4l-utils -y

# For joystick support
sudo apt install jstest-gtk -y

# For tmux (used in scripts)
sudo apt install tmux -y
```

---

## Development Installation

For developers who want to modify the code:

### Additional Development Tools

```bash
# Development packages
sudo apt install git-lfs python3-pytest python3-black python3-flake8 -y

# Pre-commit hooks
pip install pre-commit
pre-commit install

# Jupyter for analysis
pip install jupyter matplotlib seaborn
```

### IDE Setup

**VS Code with recommended extensions:**
```bash
# Install VS Code
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > packages.microsoft.gpg
sudo install -o root -g root -m 644 packages.microsoft.gpg /etc/apt/trusted.gpg.d/
sudo sh -c 'echo "deb [arch=amd64,arm64,armhf signed-by=/etc/apt/trusted.gpg.d/packages.microsoft.gpg] https://packages.microsoft.com/repos/code stable main" > /etc/apt/sources.list.d/vscode.list'
sudo apt update && sudo apt install code -y

# Install extensions
code --install-extension ms-python.python
code --install-extension ms-iot.vscode-ros
code --install-extension ms-vscode.cpptools
```

### Development Environment Variables

```bash
# Add to ~/.bashrc
export RCUTILS_LOGGING_SEVERITY=INFO
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
export ROS_DOMAIN_ID=0
```

---

## Hardware-Specific Setup

### ODrive Motor Controller

```bash
# Install ODrive tools
pip install odrive

# Add user to dialout group
sudo usermod -a -G dialout $USER

# Configure udev rules
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="1209", ATTR{idProduct}=="0d[0-9][0-9]", MODE="0666"' | sudo tee /etc/udev/rules.d/50-odrive.rules
sudo udevadm control --reload-rules
```

### Camera Setup

```bash
# Add user to video group
sudo usermod -a -G video $USER

# Install camera utilities
sudo apt install guvcview cheese -y

# Test camera
v4l2-ctl --list-devices
```

### Joystick Setup

```bash
# Test joystick
jstest /dev/input/js0

# Configure permissions
sudo usermod -a -G input $USER
```

---

## Verification

### Test Installation

```bash
# Test ROS2
ros2 doctor

# Test workspace build
colcon test

# Test Python environment
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import rclpy; print('ROS2 Python OK')"

# Test CUDA (if available)
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

### Run Basic Tests

```bash
# Hardware tests
python tests/test_odrive_connection.py
python tests/test_ros2_twist.py

# Integration test
python tests/test_integration.py
```

---

## Performance Optimization

### GPU Setup

```bash
# Install NVIDIA drivers (if not already installed)
ubuntu-drivers autoinstall

# Install CUDA (optional, for training)
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-ubuntu2204.pin
sudo mv cuda-ubuntu2204.pin /etc/apt/preferences.d/cuda-repository-pin-600
wget https://developer.download.nvidia.com/compute/cuda/12.0.0/local_installers/cuda-repo-ubuntu2204-12-0-local_12.0.0-525.60.13-1_amd64.deb
sudo dpkg -i cuda-repo-ubuntu2204-12-0-local_12.0.0-525.60.13-1_amd64.deb
sudo cp /var/cuda-repo-ubuntu2204-12-0-local/cuda-*-keyring.gpg /usr/share/keyrings/
sudo apt-get update
sudo apt-get -y install cuda
```

### System Optimization

```bash
# Increase network buffer sizes
echo 'net.core.rmem_max = 134217728' | sudo tee -a /etc/sysctl.conf
echo 'net.core.rmem_default = 134217728' | sudo tee -a /etc/sysctl.conf
sudo sysctl -p

# Set CPU governor to performance
echo 'performance' | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

---

## Troubleshooting

### Common Issues

**ROS2 not found:**
```bash
# Check installation
dpkg -l | grep ros-humble

# Re-source setup
source /opt/ros/humble/setup.bash
```

**Poetry not found:**
```bash
# Check PATH
echo $PATH | grep poetry

# Reinstall Poetry
curl -sSL https://install.python-poetry.org | python3 -
```

**Build failures:**
```bash
# Clean build
rm -rf build install log
colcon build --symlink-install

# Check dependencies
rosdep check --from-paths src --ignore-src -r -y
```

**Permission issues:**
```bash
# Fix common permission issues
sudo usermod -a -G dialout,video,input $USER
# Logout and login again
```

### Getting Help

- **Installation issues**: Check [Troubleshooting Guide](TROUBLESHOOTING.md)
- **Hardware problems**: See [Hardware Setup Guide](HARDWARE.md)
- **Build errors**: Review [Development Guide](DEVELOPMENT.md)

---

## Next Steps

After successful installation:

1. **[Test your setup](TESTING.md)** - Verify everything works
2. **[Configure hardware](HARDWARE.md)** - Set up camera, joystick, robot
3. **[Quick start](QUICK_START.md)** - Run your first navigation
4. **[Deploy on robot](DEPLOYMENT.md)** - Real robot deployment

---

## Alternative Installation Methods

### Conda Environment (Alternative to Poetry)

```bash
# Create conda environment
conda create -n vint python=3.10
conda activate vint

# Install dependencies
cd src/visualnav_transformer/train
conda env create -f train_environment.yml
conda activate nomad_train
```

### Pip-only Installation (Not Recommended)

```bash
# Basic pip installation
pip install -r requirements.txt
pip install rclpy
pip install -e src/visualnav_transformer/train/
```

**Note**: Poetry is recommended for better dependency management and reproducibility.
