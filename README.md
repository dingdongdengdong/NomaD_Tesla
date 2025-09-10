# Visual Navigation Transformer (ViNT) - ROS2 Implementation

**Contributors**: Dhruv Shah, Ajay Sridhar, Nitish Dashora, Catherine Glossop, Kyle Stachowicz, Arjun Bhorkar, Kevin Black, Noriaki Hirose, Sergey Levine

_Berkeley AI Research_

[Project Page](https://general-navigation-models.github.io) | [Citing](#citing) | [Pre-Trained Models](https://drive.google.com/drive/folders/1a9yWR2iooXFAqjQHetz263--4_2FFggg?usp=sharing)

---

## Overview

This repository contains a **ROS2 implementation** of General Navigation Models (GNM), Visual Navigation Transformer (ViNT), and NoMaD (Goal Masking Diffusion Policies). These are general-purpose goal-conditioned visual navigation policies trained on diverse, cross-embodiment training data, capable of controlling different robots in zero-shot scenarios.

**Key Features:**
- ✅ **ROS2 Humble** support on Ubuntu 22.04
- ✅ **Docker containerization** for easy deployment
- ✅ **Real robot deployment** (LoCoBot, TurtleBot, Jackal, etc.)
- ✅ **Pre-trained models** available for immediate use
- ✅ **Training pipeline** for custom datasets
- ✅ **Comprehensive testing suite**

### Research Papers
1. [GNM: A General Navigation Model to Drive Any Robot](https://sites.google.com/view/drive-any-robot) (_ICRA 2023_)
2. [ViNT: A Foundation Model for Visual Navigation](https://general-navigation-models.github.io/vint/index.html) (_CoRL 2023_)
3. [NoMaD: Goal Masking Diffusion Policies for Navigation and Exploration](https://general-navigation-models.github.io/nomad/index.html) (_2023_)

---

## 📚 Documentation Table of Contents

### 🚀 Getting Started
- **[Quick Start with Docker](docs/QUICK_START.md)** - Get running in minutes with pre-built containers
- **[Installation Guide](docs/INSTALLATION.md)** - Complete setup for ROS2 development environment
- **[Testing Procedures](docs/TESTING.md)** - Verify your installation and hardware setur

### 🤖 Robot Deployment
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Deploy models on real robots
- **[Hardware Setup](docs/HARDWARE.md)** - Camera, joystick, and robot configuration
- **[Configuration Files](docs/CONFIGURATION.md)** - Customize for your robot platform

### 🧠 Model Training
- **[Training Guide](docs/TRAINING.md)** - Train custom models with your data
- **[Data Processing](docs/DATA_PROCESSING.md)** - Process ROS bags and datasets
- **[Model Configuration](docs/MODEL_CONFIG.md)** - Configure training parameters

### 🔧 Development & Troubleshooting
- **[Development Workflow](docs/DEVELOPMENT.md)** - Code development and contribution guidelines
- **[Troubleshooting Guide](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[Performance Optimization](docs/PERFORMANCE.md)** - Optimize for real-time operation

### 📖 Reference
- **[API Documentation](docs/API.md)** - Code APIs and interfaces
- **[ROS2 Topics & Services](docs/ROS2_INTERFACE.md)** - ROS2 communication interfaces
- **[Docker Reference](docs/DOCKER.md)** - Advanced Docker usage

---

## 🏃 Quick Start Options

### Option 1: Docker (Recommended for First-Time Users)
    ```bash
# Clone and run with Docker
git clone https://github.com/RobotecAI/visualnav-transformer-ros2
cd visualnav-transformer-ros2
docker build -t visualnav_transformer:latest .
docker run -it --gpus=all --net=host visualnav_transformer:latest
```
**→ [Full Docker Guide](docs/QUICK_START.md)**

### Option 2: Native ROS2 Installation
```bash
# Install ROS2 Humble and dependencies
source /opt/ros/humble/setup.bash
poetry install && poetry shell
colcon build --symlink-install
```
**→ [Full Installation Guide](docs/INSTALLATION.md)**

### Option 3: Development Setup
```bash
# For developers wanting to modify the code
git clone https://github.com/RobotecAI/visualnav-transformer-ros2
cd visualnav-transformer-ros2
# Follow development setup...
```
**→ [Development Guide](docs/DEVELOPMENT.md)**

---

## 🎯 Use Cases & Workflows

### 🔍 **Exploration Mode** (No Prior Map)
Use NoMaD model for autonomous exploration:
```bash
python src/visualnav_transformer/deployment/src/explore.py --model nomad
```
**→ [Exploration Setup Guide](docs/DEPLOYMENT.md#exploration-mode)**

### 🗺️ **Navigation Mode** (With Topological Map)
Create a map and navigate to goals:
```bash
# 1. Record trajectory
./record_bag.sh my_trajectory
# 2. Create topological map  
./create_topomap.sh my_topomap my_trajectory.db3
# 3. Navigate
./navigate.sh "--model vint --dir my_topomap"
```
**→ [Navigation Setup Guide](docs/DEPLOYMENT.md#navigation-mode)**

### 🧪 **Model Training** (Custom Data)
Train models with your robot's data:
```bash
# Process your ROS2 bags
python process_bags.py --data_dir /path/to/bags
# Train model
python train.py -c config/vint.yaml
```
**→ [Training Guide](docs/TRAINING.md)**

---

## 🤖 Supported Platforms

| Platform | Status | Notes |
|----------|---------|-------|
| **LoCoBot** | ✅ Fully Supported | Primary development platform |
| **TurtleBot2/3** | ✅ Supported | Well tested |
| **Clearpath Jackal** | ✅ Community Verified | User deployments |
| **DJI Tello** | ✅ Community Verified | Drone platform |
| **Unitree A1** | ✅ Community Verified | Quadruped robot |
| **Custom Robots** | ⚠️ Configuration Required | See [adaptation guide](docs/DEPLOYMENT.md#adapting-to-different-robots) |

---

## 📋 System Requirements

### Minimum Requirements
- **OS**: Ubuntu 22.04 LTS
- **ROS**: ROS2 Humble Hawksbill  
- **Python**: 3.10+
- **RAM**: 8GB
- **Storage**: 20GB available space

### Recommended Requirements
- **GPU**: CUDA-capable GPU for training/inference
- **RAM**: 16GB+ for training
- **CPU**: Multi-core for real-time operation

### Hardware Requirements
- RGB Camera (wide-angle recommended)
- Joystick/gamepad for teleoperation
- Robot platform with differential drive
- Optional: ODrive motor controller

---

## 🆘 Getting Help

### Common Issues
- **Installation problems?** → [Installation Guide](docs/INSTALLATION.md) & [Troubleshooting](docs/TROUBLESHOOTING.md)
- **Robot not moving?** → [Testing Guide](docs/TESTING.md) & [Hardware Setup](docs/HARDWARE.md)
- **Poor navigation performance?** → [Performance Guide](docs/PERFORMANCE.md)
- **Training questions?** → [Training Guide](docs/TRAINING.md)

### Support Channels
- **GitHub Issues**: For bugs and feature requests
- **Discussions**: For questions and community support
- **Documentation**: Comprehensive guides in `/docs`

---

## 🔄 Project Status

| Component | Status | Version |
|-----------|---------|---------|
| **ROS2 Integration** | ✅ Complete | v1.0 |
| **Docker Support** | ✅ Complete | v1.0 |
| **Pre-trained Models** | ✅ Available | Latest |
| **Documentation** | ✅ Complete | v1.0 |
| **Testing Suite** | ✅ Complete | v1.0 |

---

## 🙏 Citing

If you use this work, please cite:

```bibtex
@inproceedings{shah2022gnm,
  author    = {Dhruv Shah and Ajay Sridhar and Arjun Bhorkar and Noriaki Hirose and Sergey Levine},
  title     = {{GNM: A General Navigation Model to Drive Any Robot}},
  booktitle = {International Conference on Robotics and Automation (ICRA)},
  year      = {2023},
  url       = {https://arxiv.org/abs/2210.03370}
}

@inproceedings{shah2023vint,
  title     = {Vi{NT}: A Foundation Model for Visual Navigation},
  author    = {Dhruv Shah and Ajay Sridhar and Nitish Dashora and Kyle Stachowicz and Kevin Black and Noriaki Hirose and Sergey Levine},
  booktitle = {7th Annual Conference on Robot Learning},
  year      = {2023},
  url       = {https://arxiv.org/abs/2306.14846}
}

@article{sridhar2023nomad,
  author  = {Ajay Sridhar and Dhruv Shah and Catherine Glossop and Sergey Levine},
  title   = {{NoMaD: Goal Masked Diffusion Policies for Navigation and Exploration}},
  journal = {arXiv pre-print},
  year    = {2023},
  url     = {https://arxiv.org/abs/2310.xxxx}
}
```

---

## 📄 License

This project is licensed under the terms specified in the [LICENSE](LICENSE) file.

---

**Happy Navigating! 🚀🤖**