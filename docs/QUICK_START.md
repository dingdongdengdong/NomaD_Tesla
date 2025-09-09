# 🚀 Quick Start with Docker

This guide gets you running ViNT models in minutes using Docker. Perfect for first-time users who want to test the models quickly without complex setup.

## Prerequisites

- Docker installed with GPU support
- NVIDIA GPU with CUDA support (recommended)
- USB camera connected to your system
- ROS2 environment (if connecting to external robots)

## Quick Setup

### 1. Clone the Repository
```bash
git clone https://github.com/RobotecAI/visualnav-transformer-ros2
cd visualnav-transformer-ros
```

### 2. Build Docker Image
```bash
docker build -t visualnav_transformer:latest .
```

### 3. Run Docker Container
```bash
# With GPU support (recommended)
docker run -it --env ROS_DOMAIN_ID=$ROS_DOMAIN_ID --rm --gpus=all --net=host visualnav_transformer:latest

# Without GPU (CPU only)
docker run -it --env ROS_DOMAIN_ID=$ROS_DOMAIN_ID --rm --net=host visualnav_transformer:latest
```

## Running the Models

### Option 1: Exploration Mode (NoMaD)

Inside the container:

```bash
# Activate the environment
poetry shell

# Start exploration
python src/visualnav_transformer/deployment/src/explore.py
```

This runs the NoMaD model for autonomous exploration. The model will publish waypoints to ROS2 topics, but your robot won't move yet.

### Option 2: Navigation Mode (ViNT/GNM)

For goal-directed navigation, you need a topological map first:

```bash
# Create a topological map
python src/visualnav_transformer/deployment/src/create_topomap.py

# Start navigation
python src/visualnav_transformer/deployment/src/navigate.py
```

## Robot Control

### Start Motor Commands
In a separate terminal (or tmux session within the container):

```bash
# Publish movement commands to your robot
python scripts/publish_cmd.py
```

Now your robot should start moving based on the model's predictions!

### Visualization
To see what the model is predicting:

```bash
# Open visualization window
python scripts/visualize.py
```

A window will show the camera image with model outputs updated in real-time.

## Creating Environment Maps

### Recording a Trajectory

To create a map for navigation:

```bash
# Record images while driving the robot manually
python src/visualnav_transformer/deployment/src/create_topomap.py
```

- The script saves a camera image every second (configurable with `-t` parameter)
- Drive your robot around the environment using your navigation stack or teleop
- Stop the script when you've covered the desired area

### Navigation with Maps

```bash
# Navigate using the recorded map
python src/visualnav_transformer/deployment/src/navigate.py

# Navigate to specific goal (image index in the map)
python src/visualnav_transformer/deployment/src/navigate.py --goal-node 10
```

By default, the robot follows the map to reach the last captured image.

## Container Configuration

### Environment Variables
```bash
# Set ROS domain for multi-robot scenarios
export ROS_DOMAIN_ID=0

# Configure camera device
export CAMERA_DEVICE=/dev/video0
```

### Volume Mounting
To persist data between container runs:

```bash
docker run -it \
  --env ROS_DOMAIN_ID=$ROS_DOMAIN_ID \
  --rm --gpus=all --net=host \
  -v $(pwd)/data:/workspace/data \
  -v $(pwd)/models:/workspace/models \
  visualnav_transformer:latest
```

### Device Access
For camera and joystick access:

```bash
docker run -it \
  --env ROS_DOMAIN_ID=$ROS_DOMAIN_ID \
  --rm --gpus=all --net=host \
  --device=/dev/video0 \
  --device=/dev/input/js0 \
  visualnav_transformer:latest
```

## Available Models

The container includes pre-configured models:

| Model | Use Case | Command |
|-------|----------|---------|
| **ViNT** | Goal-directed navigation | `--model vint` |
| **GNM** | General navigation | `--model gnm` |  
| **NoMaD** | Exploration & navigation | `--model nomad` |

## Troubleshooting

### Common Issues

**Container won't start:**
```bash
# Check Docker installation
docker --version

# Check GPU support
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi
```

**No camera detected:**
```bash
# List available cameras
ls /dev/video*

# Test camera access
docker run --rm --device=/dev/video0 -it ubuntu:22.04 ls /dev/video*
```

**ROS2 communication issues:**
```bash
# Check ROS_DOMAIN_ID
echo $ROS_DOMAIN_ID

# Test ROS2 inside container
docker exec -it <container_id> ros2 topic list
```

**Model loading errors:**
```bash
# Check GPU memory
nvidia-smi

# Run with more verbose output
python src/visualnav_transformer/deployment/src/explore.py --verbose
```

### Performance Tips

1. **Use GPU acceleration** for real-time performance
2. **Adjust image resolution** in camera config for faster processing
3. **Monitor GPU memory** usage with `nvidia-smi`
4. **Use SSD storage** for model weights and data

## Next Steps

- **Hardware Setup**: Configure your robot → [Hardware Guide](HARDWARE.md)
- **Custom Training**: Train with your data → [Training Guide](TRAINING.md) 
- **Production Deployment**: Native installation → [Installation Guide](INSTALLATION.md)
- **Advanced Configuration**: Customize parameters → [Configuration Guide](CONFIGURATION.md)

## Docker Advanced Usage

### Custom Builds
```bash
# Build with specific CUDA version
docker build --build-arg CUDA_VERSION=11.8 -t visualnav_transformer:cuda118 .

# Build development version
docker build --target development -t visualnav_transformer:dev .
```

### Multi-Stage Usage
```bash
# Training stage
docker build --target training -t visualnav_transformer:train .

# Deployment stage  
docker build --target deployment -t visualnav_transformer:deploy .
```

For more Docker options, see the [Docker Reference Guide](DOCKER.md).



👥 User Paths
🔰 New Users: README → QUICK_START → TESTING → DEPLOYMENT
👨‍💻 Developers: README → INSTALLATION → TESTING → TRAINING
🤖 Robot Users: README → INSTALLATION → TESTING → DEPLOYMENT
🆘 Troubleshooting: TROUBLESHOOTING → specific guides