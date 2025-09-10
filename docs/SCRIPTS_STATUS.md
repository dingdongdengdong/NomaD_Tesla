# 📋 Scripts Implementation Status

This document tracks the status of all scripts referenced in the documentation vs what actually exists in the codebase.

## ✅ **Existing Scripts**

### `scripts/` Directory

| Script | Status | Purpose | Usage |
|--------|---------|---------|-------|
| **`publish_cmd.py`** | ✅ Implemented | Robot control interface | `python scripts/publish_cmd.py` |
| **`visualize.py`** | ✅ Implemented | Real-time visualization | `python scripts/visualize.py` |
| **`odrive_bridge.py`** | ✅ Implemented | ODrive motor control | `python scripts/odrive_bridge.py` |
| **`publish_image.py`** | ✅ Implemented | Image publishing for testing | `python scripts/publish_image.py` |

### `src/visualnav_transformer/deployment/src/` Directory

| Script | Status | Purpose | Usage |
|--------|---------|---------|-------|
| **`navigate.py`** | ✅ Implemented | Navigation with models | `python navigate.py --model vint --dir map` |
| **`explore.py`** | ✅ Implemented | Exploration with NoMaD | `python explore.py --model nomad` |
| **`create_topomap.py`** | ✅ Implemented | Create topological maps | `python create_topomap.py --dt 1 --dir map` |
| **`joy_teleop.py`** | ✅ Implemented | Joystick teleoperation (ROS2 node) | `python joy_teleop.py` |
| **`pd_controller.py`** | ✅ Implemented | PD controller (ROS2 node) | `python pd_controller.py` |
| **`utils.py`** | ✅ Implemented | Utility functions | Import module |
| **`ros_data.py`** | ✅ Implemented | ROS data handling class | Import module |
| **`record_bag.sh`** | ✅ Implemented (Updated to ROS2) | Record training data | `./record_bag.sh <bag_name>` |

### `src/visualnav_transformer/train/` Directory

| Script | Status | Purpose | Usage |
|--------|---------|---------|-------|
| **`train.py`** | ✅ Implemented | Model training with evaluation | `python train.py -c config/vint.yaml` |
| **`process_bags.py`** | ✅ Implemented | Process ROS2 bags | `python process_bags.py --data_dir /path/to/bags` |
| **`process_recon.py`** | ✅ Implemented | Process RECON dataset | `python process_recon.py --data_dir /path/to/recon` |
| **`process_bag_diff.py`** | ✅ Implemented | Differential bag processing | `python process_bag_diff.py` |
| **`data_split.py`** | ✅ Implemented | Create train/test splits | `python data_split.py --data_dir /path/to/data` |

### `tests/` Directory

| Script | Status | Purpose | Usage |
|--------|---------|---------|-------|
| **`test_integration.py`** | ✅ Implemented | Integration testing | `python tests/test_integration.py` |
| **`test_odrive_connection.py`** | ✅ Implemented | ODrive connection test | `python tests/test_odrive_connection.py` |
| **`test_odrive_motor.py`** | ✅ Implemented | ODrive motor test | `python tests/test_odrive_motor.py` |
| **`test_ros2_twist.py`** | ✅ Implemented | ROS2 twist test | `python tests/test_ros2_twist.py` |

---

## ❌ **Missing Scripts (Referenced in Documentation)**

### Utility Scripts

| Script | Status | Purpose | Documentation Reference |
|--------|---------|---------|----------------------|
| **`scripts/monitor_dashboard.py`** | ❌ Missing | System monitoring dashboard | DEPLOYMENT.md |
| **`scripts/benchmark_inference.py`** | ❌ Missing | Inference speed benchmarking | TESTING.md, TROUBLESHOOTING.md |
| **`scripts/benchmark_model.py`** | ❌ Missing | Model performance benchmark | DEPLOYMENT.md, TROUBLESHOOTING.md |
| **`scripts/benchmark_system.py`** | ❌ Missing | System performance benchmark | TESTING.md |
| **`scripts/benchmark_communication.py`** | ❌ Missing | ROS2 communication benchmark | TESTING.md |
| **`scripts/optimize_model.py`** | ❌ Missing | Model optimization (TensorRT, etc.) | DEPLOYMENT.md, TROUBLESHOOTING.md |
| **`scripts/verify_data.py`** | ❌ Missing | Data integrity verification | TRAINING.md |
| **`scripts/calibrate_odrive.py`** | ❌ Missing | ODrive calibration | TROUBLESHOOTING.md |
| **`scripts/analyze_trajectory.py`** | ❌ Missing | Trajectory analysis | TROUBLESHOOTING.md |
| **`scripts/visualize_map.py`** | ❌ Missing | Topological map visualization | TROUBLESHOOTING.md |
| **`scripts/calibrate_all.py`** | ❌ Missing | Complete system calibration | TROUBLESHOOTING.md |
| **`scripts/performance_monitor.py`** | ❌ Missing | Performance monitoring | TROUBLESHOOTING.md |
| **`scripts/verify_calibration.py`** | ❌ Missing | Camera calibration verification | DEPLOYMENT.md |

### Training and Evaluation Scripts

| Script | Status | Purpose | Documentation Reference |
|--------|---------|---------|----------------------|
| **`train.py`** | ✅ **Built-in evaluation** | Training with evaluation | `python train.py -c config/vint.yaml` |
| **`train_utils.py:evaluate()`** | ✅ **Function exists** | Model evaluation function | Called during training |
| **`train_utils.py:evaluate_nomad()`** | ✅ **Function exists** | NoMaD evaluation function | Called during training |
| **`export_model.py`** | ❌ Missing | Model export for deployment | TRAINING.md |
| **`test_model.py`** | ❌ Missing | Test exported models | TRAINING.md |

### ROS2 Launch Files

| File | Status | Purpose | Documentation Reference |
|------|---------|---------|----------------------|
| **`robot_launch.py`** | ❌ Missing | Complete robot launch | TESTING.md |

---

## 🔄 **Alternatives for Missing Scripts**

### Use Existing Functionality Instead:

#### Monitoring and Benchmarking
```bash
# Visual monitoring (exists!)
python scripts/visualize.py

# Built-in evaluation (exists!)
python src/visualnav_transformer/train/train.py -c config/vint.yaml

# Navigation scripts (exist!)
python src/visualnav_transformer/deployment/src/navigate.py --help
python src/visualnav_transformer/deployment/src/explore.py --help
python src/visualnav_transformer/deployment/src/create_topomap.py --help

# ROS2 monitoring tools
rqt_graph                    # Node monitoring
rqt_plot                     # Real-time plotting
ros2 topic hz /topic_name    # Topic frequency
ros2 topic bw /topic_name    # Bandwidth monitoring
nvidia-smi                   # GPU monitoring
htop                         # CPU/Memory monitoring
```

#### Model Optimization
```bash
# Instead of optimize_model.py
# Use standard PyTorch optimization techniques
# Implement TensorRT conversion manually if needed
```

#### Calibration and Verification
```bash
# Instead of calibrate_odrive.py
# Use odrivetool directly or manual calibration

# Instead of verify_calibration.py
ros2 run image_proc image_proc --ros-args --remap image_raw:=/camera/image_raw
```

#### Data Analysis
```bash
# Instead of analysis scripts
# Use Python notebooks or manual analysis:
python -c "
import pandas as pd
import matplotlib.pyplot as plt
# Custom analysis code
"
```

---

## 📝 **Documentation Updates Made**

1. **DEPLOYMENT.md**: Updated monitoring section to use existing `visualize.py` instead of non-existent `monitor_dashboard.py`
2. **DEPLOYMENT.md**: Replaced missing benchmark/optimization scripts with manual alternatives
3. **Scripts Status**: This document created to track implementation status

## 🎯 **Priority Scripts to Implement**

If implementing missing scripts, prioritize:

1. **`scripts/benchmark_inference.py`** - Critical for performance monitoring
2. **`scripts/monitor_dashboard.py`** - Useful for real-time system monitoring  
3. **`scripts/calibrate_odrive.py`** - Important for robot setup
4. **`evaluate.py`** - Essential for model validation
5. **`export_model.py`** - Needed for deployment optimization

## 🛠️ **Implementation Templates**

### Basic Script Template
```python
#!/usr/bin/env python3
"""
Script description here
"""
import rclpy
import argparse

def main():
    parser = argparse.ArgumentParser(description="Script description")
    parser.add_argument("--param", help="Parameter description")
    args = parser.parse_args()
    
    rclpy.init()
    # Implementation here
    rclpy.shutdown()

if __name__ == "__main__":
    main()
```

### Benchmark Script Template
```python
#!/usr/bin/env python3
"""
Benchmark script template
"""
import time
import numpy as np
import psutil
import torch

def benchmark_inference():
    # Timing and performance measurement
    pass

def benchmark_system():
    # System resource monitoring
    pass

if __name__ == "__main__":
    benchmark_inference()
    benchmark_system()
```

---

## 🔍 **How to Verify Script Existence**

Before referencing any script in documentation:

```bash
# Check if script exists
ls -la scripts/script_name.py

# Search for script references
grep -r "script_name" docs/

# Test script functionality
python scripts/script_name.py --help
```

This ensures documentation accuracy and prevents user confusion.
