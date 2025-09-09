# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This repository is a ROS2 port of the visualnav-transformer project, implementing General Navigation Models (GNM), Visual Navigation Transformer (ViNT), and NoMaD for visual navigation. It provides a Dockerized environment for running neural network-based visual navigation on robots.

## Architecture

### Core Components

- **Deployment Pipeline**: Located in `src/visualnav_transformer/deployment/src/`
  - `navigate.py` - Main navigation script that loads models and publishes waypoints
  - `explore.py` - Exploration mode for autonomous navigation
  - `create_topomap.py` - Creates topological maps by capturing images during manual navigation
  - `utils.py` - Utility functions for model loading and data transformation
  - `topic_names.py` - Centralized ROS topic definitions

- **Training Pipeline**: Located in `src/visualnav_transformer/train/`
  - `train.py` - Main training script with support for GNM, ViNT, and NoMaD models
  - `vint_train/` - Core training modules including models, data processing, and training loops

- **Models**: Three main architectures supported
  - **GNM**: General Navigation Models (`src/visualnav_transformer/train/vint_train/models/gnm/`)
  - **ViNT**: Vision and Navigation Transformer (`src/visualnav_transformer/train/vint_train/models/vint/`)
  - **NoMaD**: Diffusion-based navigation model (`src/visualnav_transformer/train/vint_train/models/nomad/`)

### Configuration System

- Model configurations in `config/models.yaml` define checkpoint paths and config files
- Training configurations in `src/visualnav_transformer/train/config/` (defaults.yaml, nomad.yaml, etc.)
- Robot-specific settings in `config/robot.yaml`

## Development Commands

### Docker Development (Primary Workflow)

```bash
# Build container
docker build -t visualnav_transformer:latest .

# Run container with GPU support
docker run -it --env ROS_DOMAIN_ID=$ROS_DOMAIN_ID --rm --gpus=all --net=host visualnav_transformer:latest

# Inside container - activate poetry environment
poetry shell
```

### Navigation Commands (Inside Container)

```bash
# Create a topological map (drive robot manually while running)
python src/visualnav_transformer/deployment/src/create_topomap.py

# Run exploration mode
python src/visualnav_transformer/deployment/src/explore.py

# Run navigation to goal
python src/visualnav_transformer/deployment/src/navigate.py --goal-node <index>

# Control robot movement (separate terminal)
python scripts/publish_cmd.py

# Visualize model outputs
python scripts/visualize.py
```

### Training Commands

```bash
# Train a model (requires proper dataset setup)
python src/visualnav_transformer/train/train.py --config <config_name>

# Process bag files for training data
python src/visualnav_transformer/train/process_bags.py
```

### Shell Scripts for Multi-Process Launch

- `explore.sh` - Launches exploration mode with tmux session (roslaunch + explore.py + teleop + controller)
- `navigate.sh` - Launches navigation mode with tmux session
- Uses tmux to manage multiple processes simultaneously

## Poetry Environment

This project uses Poetry for Python dependency management. The main dependencies include:
- PyTorch for neural networks
- ROS2 Humble integration
- Custom diffusion-policy package from RobotecAI fork
- Various computer vision and robotics libraries

Key commands:
- `poetry install` - Install dependencies
- `poetry shell` - Activate environment
- Dependencies defined in `pyproject.toml`

## ROS2 Integration

### Key Topics (defined in topic_names.py)

**Input Topics:**
- `/camera/camera/color/image_raw` - Main camera feed
- `/usb_cam_front/image_raw` - Front camera
- `/usb_cam_reverse/image_raw` - Reverse camera

**Output Topics:**
- `/waypoint` - Predicted navigation waypoints
- `/sampled_actions` - Action predictions
- `/subgoals` - Subgoal targets

**Visualization:**
- `/annotated_image` - Images with navigation overlays
- `/nav_image` - Navigation visualization

### ROS2 Node Structure

Navigation nodes subscribe to camera topics and publish waypoint/action commands. The system is designed to work with various robot platforms through configurable topic names and robot parameters.

## Model Weights

Pre-trained model weights are automatically downloaded during Docker build:
- NoMaD model weights downloaded via gdown
- Weights stored in `model_weights/` directory
- Model configurations specify paths in `config/models.yaml`

## Key Files for Development

- `src/visualnav_transformer/deployment/src/navigate.py:47` - Main navigation logic
- `src/visualnav_transformer/train/train.py:1` - Training entry point
- `config/models.yaml` - Model configuration registry
- `src/visualnav_transformer/deployment/src/topic_names.py` - ROS topic definitions