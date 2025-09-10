# 🧠 Model Training Guide

This guide covers training custom ViNT, GNM, and NoMaD models with your own data.

## Overview

The training pipeline supports three model architectures:

| Model | Type | Use Case | Training Time |
|-------|------|----------|---------------|
| **GNM** | CNN-based | General navigation | 2-4 hours |
| **ViNT** | Vision Transformer | Goal-conditioned navigation | 4-8 hours |
| **NoMaD** | Diffusion Policy | Exploration + navigation | 8-16 hours |

## Prerequisites

### Hardware Requirements
- **GPU**: NVIDIA GPU with 8GB+ VRAM (16GB+ recommended for NoMaD)
- **RAM**: 16GB+ system RAM
- **Storage**: 100GB+ free space for datasets
- **CPU**: Multi-core processor (8+ cores recommended)

### Software Requirements
- Ubuntu 22.04 LTS
- CUDA 11.8+ 
- Python 3.10+
- ROS2 Humble (for data collection)

## Training Environment Setup

### Option 1: Conda Environment (Recommended)

```bash
# Navigate to training directory
cd src/visualnav_transformer/train

# Create conda environment
conda env create -f train_environment.yml

# Activate environment
conda activate nomad_train

# Install the training package
pip install -e .
```

### Option 2: Poetry Environment

```bash
# From project root
poetry shell
cd src/visualnav_transformer/train
pip install -e .

# Install additional training dependencies
pip install wandb tensorboard
```

### Install Diffusion Policy (for NoMaD)

```bash
# Clone and install diffusion policy
git clone https://github.com/real-stanford/diffusion_policy.git
pip install -e diffusion_policy/
```

---

## Data Preparation

### Supported Data Sources

1. **ROS2 Bags** - Recorded robot trajectories
2. **Public Datasets** - RECON, TartanDrive, SCAND, etc.
3. **Custom Datasets** - Your own robot data

### Public Datasets

```bash
# Download public datasets
mkdir -p data/datasets

# RECON Dataset
wget <RECON_DOWNLOAD_URL>
# TartanDrive Dataset  
git clone https://github.com/castacks/tartan_drive
# SCAND Dataset
wget <SCAND_DOWNLOAD_URL>
```

**Available Datasets:**
- [RECON](https://sites.google.com/view/recon-robot/dataset) - Indoor navigation
- [TartanDrive](https://github.com/castacks/tartan_drive) - Outdoor driving
- [SCAND](https://www.cs.utexas.edu/~xiao/SCAND/SCAND.html) - Diverse environments
- [GoStanford2](https://drive.google.com/drive/folders/1RYseCpbtHEFOsmSX2uqNY_kvSxwZLVP_?usp=sharing) - Stanford campus
- [SACSoN/HuRoN](https://sites.google.com/view/sacson-review/huron-dataset) - Multi-robot data

### Collecting Your Own Data

#### Record ROS2 Trajectories

```bash
# Start data collection
cd src/visualnav_transformer/deployment/src

# Record bag with camera and odometry
ros2 bag record \
  /camera/image_raw \
  /odom \
  /tf \
  /tf_static \
  -o my_dataset_bag
```

#### Data Collection Tips

1. **Diverse Environments**: Collect in various lighting, weather, and terrain
2. **Multiple Viewpoints**: Different heights, angles, and orientations  
3. **Smooth Trajectories**: Avoid jerky movements and sudden stops
4. **Sufficient Duration**: 10+ minutes per environment
5. **Rich Behaviors**: Include turning, backing up, obstacle avoidance

### Data Processing

#### Process ROS2 Bags

```bash
# Process ROS2 bags to training format
python process_bags.py \
  --data_dir /path/to/bags \
  --output_dir /path/to/processed \
  --image_topic /camera/image_raw \
  --odom_topic /odom \
  --downsample_rate 3
```

#### Process Public Datasets

```bash
# Process RECON HDF5 files
python process_recon.py \
  --data_dir /path/to/recon \
  --output_dir /path/to/processed

# Process custom format
python process_custom.py \
  --input_format your_format \
  --data_dir /path/to/data \
  --output_dir /path/to/processed
```

#### Data Split

```bash
# Create train/test splits
python data_split.py \
  --data_dir /path/to/processed \
  --train_ratio 0.8 \
  --val_ratio 0.1 \
  --test_ratio 0.1
```

### Expected Data Structure

After processing, your data should look like:

```
processed_data/
├── dataset_name/
│   ├── trajectory_001/
│   │   ├── 0.jpg
│   │   ├── 1.jpg
│   │   ├── ...
│   │   ├── 150.jpg
│   │   └── traj_data.pkl
│   ├── trajectory_002/
│   │   └── ...
│   └── ...
└── data_splits/
    └── dataset_name/
        ├── train/
        │   └── traj_names.txt
        ├── val/
        │   └── traj_names.txt
        └── test/
            └── traj_names.txt
```

**traj_data.pkl contains:**
- `position`: [T, 2] array of xy coordinates
- `yaw`: [T] array of robot orientations

---

## Training Configuration

### Model Configurations

Training configs are in `src/visualnav_transformer/train/config/`:

| Config File | Model | Description |
|-------------|-------|-------------|
| `gnm.yaml` | GNM | CNN-based navigation model |
| `vint.yaml` | ViNT | Vision transformer model |
| `nomad.yaml` | NoMaD | Diffusion policy model |
| `defaults.yaml` | Base | Default parameters |

### Custom Dataset Configuration

1. **Add dataset info** to `vint_train/data/data_config.yaml`:

```yaml
my_dataset:
    metric_waypoints_distance: 0.5  # meters between waypoints
```

2. **Update training config** (e.g., `config/my_config.yaml`):

```yaml
# Base configuration
defaults:
  - vint  # or gnm, nomad

# Override dataset configuration
datasets:
  my_dataset:
    data_folder: /path/to/processed_data/my_dataset
    train: data/data_splits/my_dataset/train/
    test: data/data_splits/my_dataset/test/
    end_slack: 3  # frames to cut from trajectory end
    goals_per_obs: 1  # goals sampled per observation
    negative_mining: true  # use negative mining

# Training parameters
batch_size: 32
learning_rate: 5e-4
num_epochs: 100
```

### Advanced Configuration Options

```yaml
# Model architecture
model:
  arch: "vint"  # gnm, vint, nomad
  image_size: [224, 224]
  hidden_dim: 512
  num_heads: 8  # for ViNT
  num_layers: 6  # for ViNT

# Data augmentation
data_aug:
  random_crop: true
  color_jitter: 0.2
  horizontal_flip: false  # usually false for navigation
  rotation: 5  # degrees

# Training dynamics
optimizer: "adamw"
scheduler: "cosine"
weight_decay: 1e-4
warmup_epochs: 10

# Logging
wandb:
  project: "vint_training"
  entity: "your_team"
  
# Checkpointing
save_freq: 10  # epochs
early_stopping: 20  # epochs
```

---

## Training Process

### Start Training

```bash
# Basic training
python train.py -c config/vint.yaml

# Training with custom config
python train.py -c config/my_config.yaml

# Resume from checkpoint
python train.py -c config/my_config.yaml --resume logs/my_run/latest.pth

# Training with specific GPU
CUDA_VISIBLE_DEVICES=0 python train.py -c config/vint.yaml
```

### Monitor Training

#### Weights & Biases (Recommended)

```bash
# Set up W&B
pip install wandb
wandb login

# Training automatically logs to W&B
# View at: https://wandb.ai/your_team/vint_training
```

#### TensorBoard

```bash
# Start TensorBoard
tensorboard --logdir logs/

# View at: http://localhost:6006
```

#### Command Line Monitoring

```bash
# Monitor training progress
tail -f logs/my_run/train.log

# Watch GPU usage
nvidia-smi -l 1
```

### Training from Pretrained Models

```bash
# Download pretrained weights
mkdir -p pretrained_models
wget <PRETRAINED_MODEL_URL> -O pretrained_models/vint_pretrained.pth

# Configure training to load pretrained weights
```

Add to your config:
```yaml
load_run: "pretrained_models/vint_pretrained"
freeze_backbone: false  # set to true for feature extraction only
```

---

## Model-Specific Training

### GNM Training

```yaml
# config/gnm_custom.yaml
defaults:
  - gnm

model:
  arch: "gnm"
  backbone: "mobilenet"
  pretrained: true

training:
  batch_size: 64
  num_epochs: 50
  learning_rate: 1e-3
```

```bash
python train.py -c config/gnm_custom.yaml
```

### ViNT Training

```yaml
# config/vint_custom.yaml
defaults:
  - vint

model:
  arch: "vint"
  image_size: [224, 224]
  patch_size: 16
  hidden_dim: 768
  num_heads: 12
  num_layers: 12

training:
  batch_size: 32
  num_epochs: 100
  learning_rate: 5e-4
```

```bash
python train.py -c config/vint_custom.yaml
```

### NoMaD Training

```yaml
# config/nomad_custom.yaml
defaults:
  - nomad

model:
  arch: "nomad"
  diffusion_steps: 100
  beta_schedule: "cosine"
  
training:
  batch_size: 16  # Smaller due to memory requirements
  num_epochs: 200
  learning_rate: 1e-4
```

```bash
# NoMaD requires more memory
python train.py -c config/nomad_custom.yaml
```

---

## Evaluation and Validation

### Validation During Training

Training automatically evaluates on validation set every few epochs:

```yaml
# config
eval:
  eval_freq: 5  # epochs
  eval_metrics: ["success_rate", "path_length", "collision_rate"]
```

### Post-Training Evaluation

The training script includes built-in evaluation functionality. Evaluation happens automatically during training, but you can also evaluate separately:

```bash
# Evaluation is built into the training process
python train.py -c config/my_config.yaml --eval_only

# Or use the evaluation functions directly in Python:
python -c "
from vint_train.training.train_utils import evaluate
# Load your model and dataloader, then call evaluate()
"

# View evaluation results from training logs
ls logs/my_run/eval/
cat logs/my_run/train.log | grep -i "eval"
```

### Metrics

Common evaluation metrics:
- **Success Rate**: Percentage of successful navigations
- **Path Length**: Average trajectory length
- **Collision Rate**: Frequency of collisions
- **Goal Distance**: Final distance to goal
- **Inference Time**: Model prediction speed

---

## Advanced Training Topics

### Multi-GPU Training

```bash
# DataParallel (single node)
python train.py -c config/my_config.yaml --multi_gpu

# DistributedDataParallel (multiple nodes)
torchrun --nproc_per_node=4 train.py -c config/my_config.yaml --distributed
```

### Mixed Precision Training

```yaml
# config
training:
  mixed_precision: true  # Faster training with FP16
  gradient_clipping: 1.0
```

### Curriculum Learning

```yaml
# config
curriculum:
  enabled: true
  start_difficulty: 0.3
  end_difficulty: 1.0
  progression: "linear"  # or "exponential"
```

### Domain Adaptation

```yaml
# config for adapting to new environments
domain_adaptation:
  source_datasets: ["dataset1", "dataset2"]
  target_dataset: "new_environment"
  adaptation_method: "coral"  # or "dann", "adv"
```

---

## Troubleshooting Training

### Common Issues

**Out of Memory (OOM):**
```bash
# Reduce batch size
batch_size: 16  # or 8

# Enable gradient checkpointing
model.gradient_checkpointing: true

# Use mixed precision
training.mixed_precision: true
```

**Slow Convergence:**
```bash
# Adjust learning rate
learning_rate: 1e-3  # try higher

# Check data quality
python analysis/data_analysis.py --data_dir /path/to/data

# Add data augmentation
data_aug.enabled: true
```

**Poor Generalization:**
```bash
# Add regularization
weight_decay: 1e-3
dropout: 0.1

# More diverse training data
# Reduce model complexity
```

**Training Crashes:**
```bash
# Check GPU memory
nvidia-smi

# Verify data integrity
# Verify data integrity manually:
python -c "
import os, pickle
data_dir = '/path/to/data'
for traj in os.listdir(data_dir):
    pkl_path = os.path.join(data_dir, traj, 'traj_data.pkl')
    if os.path.exists(pkl_path):
        with open(pkl_path, 'rb') as f:
            data = pickle.load(f)
            print(f'{traj}: {len(data[\"position\"])} waypoints')
"

# Check CUDA compatibility
python -c "import torch; print(torch.cuda.is_available())"
```

---

## Model Export and Deployment

### Export Trained Model

```bash
# Export for deployment
python export_model.py \
  --model_path logs/my_run/latest.pth \
  --config_path config/my_config.yaml \
  --output_dir deployment/model_weights/ \
  --format pytorch  # or onnx, tensorrt
```

### Test Exported Model

```bash
# Test model inference
python test_model.py \
  --model_path deployment/model_weights/my_model.pth \
  --test_images /path/to/test_images
```

### Deploy on Robot

Copy the trained model to your robot:

```bash
# Copy model files
scp deployment/model_weights/my_model.pth robot@robot_ip:/path/to/models/

# Update model config
# Edit deployment/config/models.yaml
```

---

## Next Steps

After successful training:

1. **🧪 [Test your model](TESTING.md)** - Validate performance
2. **🚀 [Deploy on robot](DEPLOYMENT.md)** - Real-world testing
3. **📊 [Optimize performance](PERFORMANCE.md)** - Speed up inference
4. **🔧 [Fine-tune](TRAINING.md#fine-tuning)** - Adapt to new environments

---

## Additional Resources

- **Paper References**: Links to GNM, ViNT, NoMaD papers
- **Model Zoo**: Pre-trained model collection
- **Training Tips**: Community best practices
- **Hardware Recommendations**: Optimal training setups
