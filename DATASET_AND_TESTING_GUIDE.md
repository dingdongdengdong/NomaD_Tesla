# Dataset and Testing Guide for ViNT ROS2

This guide explains how to obtain datasets, process them, train models, and test the visual navigation system.

## Dataset Overview

The system supports multiple dataset formats and provides tools to convert ROS bag files into the required format for training.

### Supported Dataset Types

The system supports several dataset formats defined in `src/visualnav_transformer/train/vint_train/data/data_config.yaml`:

- **recon**: Indoor navigation dataset (0.25m waypoint spacing)
- **scand**: Scandinavian outdoor dataset (0.38m waypoint spacing)  
- **tartan_drive**: TartanDrive dataset (0.72m waypoint spacing)
- **go_stanford**: Stanford campus dataset (0.12m waypoint spacing)
- **sacson**: SACSON dataset (0.255m waypoint spacing)

Each dataset has specific waypoint spacing parameters that affect training and navigation behavior.

## Getting Datasets

### Option 1: Use Pre-existing Datasets

Download from the original [visualnav-transformer repository](https://github.com/robodhruv/visualnav-transformer) or associated papers:
- TartanDrive dataset
- SCAND dataset  
- GO Stanford dataset

### Option 2: Create Your Own Dataset from ROS Bags

#### Step 1: Collect ROS Bag Data

Record bag files containing:
- **Image topics**: Camera feed (e.g., `/camera/color/image_raw`, `/usb_cam/image_raw`)
- **Odometry topics**: Robot odometry (e.g., `/odom`, `/odometry/filtered_odom`)

```bash
# Example: Record a bag file
rosbag record /camera/color/image_raw /odom -o my_navigation_data.bag
```

#### Step 2: Configure Bag Processing

Add your dataset configuration to `src/visualnav_transformer/train/vint_train/process_data/process_bags_config.yaml`:

```yaml
my_dataset:
  odomtopics: "/odom"  # Your odometry topic
  imtopics: "/camera/color/image_raw"  # Your image topic  
  ang_offset: 0.0  # Angular offset (usually 0.0 or π/2)
  img_process_func: "process_locobot_img"  # Image processing function
  odom_process_func: "nav_to_xy_yaw"  # Odometry processing function
```

#### Step 3: Process ROS Bags

Convert bag files to the training format:

```bash
# Inside Docker container with Poetry environment activated
cd src/visualnav_transformer/train

# Process bags into dataset format
python process_bags.py \
  --dataset-name my_dataset \
  --input-dir /path/to/bag/files \
  --output-dir /path/to/processed/dataset \
  --sample-rate 4.0

# Create train/test split
python data_split.py \
  --data-dir /path/to/processed/dataset \
  --dataset-name my_dataset \
  --split 0.8
```

This creates:
- `processed_dataset/trajectory_name_0/`: Individual trajectory folders
- Each trajectory contains:
  - `traj_data.pkl`: Position, yaw, and timestamp data
  - `0.jpg, 1.jpg, ...`: Sequential images
- `data_splits/my_dataset/train/traj_names.txt`: Training trajectory names
- `data_splits/my_dataset/test/traj_names.txt`: Test trajectory names

#### Step 4: Add Dataset Configuration

Update `src/visualnav_transformer/train/vint_train/data/data_config.yaml`:

```yaml
my_dataset:
  metric_waypoint_spacing: 0.3  # Average spacing between waypoints in meters
```

## Training Models

### Step 1: Configure Training

Create or modify a config file in `src/visualnav_transformer/train/config/`:

```yaml
# my_config.yaml
project_name: my_navigation_model
run_name: my_experiment

# Training parameters
batch_size: 400
epochs: 30
lr: 5e-4
model_type: gnm  # or 'vint', 'nomad'

# Dataset parameters  
image_size: [85, 64]  # [width, height]
context_size: 5

# Distance parameters
distance:
  min_dist_cat: 0
  max_dist_cat: 20
action:
  min_dist_cat: 2
  max_dist_cat: 10

# Loss weights
alpha: 0.5  # Action vs distance loss
beta: 0.1   # KL divergence weight (for diffusion models)
```

### Step 2: Train the Model

```bash
# Inside Docker container with Poetry environment
cd src/visualnav_transformer/train

# Train a model
python train.py \
  --config my_config \
  --data-folder /path/to/processed/dataset \
  --train-split-folder vint_train/data/data_splits/my_dataset/train \
  --test-split-folder vint_train/data/data_splits/my_dataset/test
```

The training script will:
- Load the dataset and create train/test splits
- Build LMDB caches for fast image loading
- Train the specified model (GNM, ViNT, or NoMaD)
- Log metrics to Weights & Biases (if configured)
- Save checkpoints to `checkpoints/`

### Step 3: Monitor Training

- **Wandb logging**: Set `use_wandb: True` in config for experiment tracking
- **Local logs**: Check console output for loss metrics
- **Checkpoints**: Models saved in `checkpoints/project_name/`

## Testing and Evaluation

### Deployment Testing

#### Step 1: Update Model Configuration

Add your trained model to `config/models.yaml`:

```yaml
my_model:
  config_path: "src/visualnav_transformer/train/config/my_config.yaml"
  ckpt_path: "model_weights/my_model.pth"
```

#### Step 2: Copy Model Weights

```bash
# Copy trained model to deployment directory
cp checkpoints/my_project/model_latest.pth model_weights/my_model.pth
```

#### Step 3: Test Navigation

```bash
# Inside Docker container

# Create a topological map (drive robot manually)
python src/visualnav_transformer/deployment/src/create_topomap.py

# Test exploration mode
python src/visualnav_transformer/deployment/src/explore.py --model my_model

# Test goal-directed navigation  
python src/visualnav_transformer/deployment/src/navigate.py --model my_model --goal-node 10
```

### Evaluation Metrics

The training pipeline includes built-in evaluation:

- **Distance prediction accuracy**: How well the model predicts distances to goals
- **Action prediction error**: L2 error between predicted and actual waypoints
- **Goal reaching success**: Percentage of successful navigation attempts (in simulation)

### Visualization and Debugging

```bash
# Visualize model predictions in real-time
python scripts/visualize.py

# View navigation commands being published
python scripts/publish_cmd.py --debug
```

## Dataset Requirements Summary

For successful training, ensure your dataset has:

1. **Trajectory diversity**: Multiple routes through environments
2. **Sufficient data**: At least 100+ trajectories for small models
3. **Consistent framerate**: Regular temporal spacing between observations
4. **Good image quality**: Clear, well-lit images without motion blur
5. **Accurate odometry**: Reliable position and orientation estimates
6. **Forward motion**: Filter out backwards movement (done automatically)

## Troubleshooting

### Common Issues

1. **LMDB cache errors**: Delete cache files in `data_splits/` and rebuild
2. **Memory issues**: Reduce batch size or image resolution
3. **Topic name mismatches**: Verify topic names in `process_bags_config.yaml`
4. **Model loading errors**: Check paths in `models.yaml` and ensure weights exist

### Performance Tips

1. Use SSD storage for faster data loading
2. Increase `num_workers` in training config for faster data loading
3. Use smaller image sizes for faster training
4. Enable mixed precision training for memory efficiency

## File Structure After Processing

```
processed_dataset/
├── trajectory_1/
│   ├── traj_data.pkl      # Position, yaw, timestamps
│   ├── 0.jpg              # Sequential images
│   ├── 1.jpg
│   └── ...
├── trajectory_2/
│   └── ...
└── ...

data_splits/dataset_name/
├── train/
│   ├── traj_names.txt     # Training trajectories
│   └── dataset_*.lmdb     # Image cache
└── test/
    ├── traj_names.txt     # Test trajectories  
    └── dataset_*.lmdb     # Image cache
```

This structure enables efficient loading during training and provides clear separation between training and evaluation data.