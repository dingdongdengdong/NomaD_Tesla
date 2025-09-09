# publish_cmd.py Documentation

## Overview

The `publish_cmd.py` script (`/scripts/publish_cmd.py`) is a ROS2 node that serves as the robot control interface for the visual navigation transformer system. It acts as a bridge between high-level waypoint predictions from the navigation models and low-level robot velocity commands.

## Architecture

### Core Components

1. **VelPublisher Node** - Main ROS2 node class
2. **PD Controller** - Control algorithm for converting waypoints to velocities
3. **Configuration System** - Robot-specific parameter loading

## Detailed Analysis

### Configuration and Constants

```python
CONFIG_PATH = "config/robot.yaml"
```

The script loads robot-specific parameters from the configuration file:

- `MAX_V` (0.2 m/s) - Maximum linear velocity
- `MAX_W` (0.1 rad/s) - Maximum angular velocity  
- `VEL_TOPIC` (`/cmd_vel_mux/input/navi`) - Navigation velocity topic
- `DT` (1/6 ≈ 0.167s) - Control timestep based on frame rate
- `RATE = 9` - Control loop rate (Hz)
- `EPS = 1e-8` - Numerical epsilon for zero-checking
- `WAYPOINT_TIMEOUT = 1` - Waypoint timeout in seconds
- `FLIP_ANG_VEL = π/4` - Angular velocity threshold for direction flipping
- `LINEAR_VEL = 1e-2` - Base linear velocity scaling factor

### PD Controller Function

**Location**: `scripts/publish_cmd.py:28`

```python
def pd_controller(waypoint: np.ndarray) -> Tuple[float]:
```

**Input Contract**:
- `waypoint`: NumPy array of length 2 or 4
  - 2D format: `[dx, dy]` - displacement in x,y directions
  - 4D format: `[dx, dy, hx, hy]` - displacement + heading vector

**Output Contract**:
- Returns tuple `(v, w)` where:
  - `v`: Linear velocity in m/s (clipped to [-MAX_V, MAX_V])
  - `w`: Angular velocity in rad/s (clipped to [-MAX_W, MAX_W])

**Control Logic**:

1. **4D Waypoint with Near-Zero Displacement** (`len(waypoint) == 4` and `|dx|, |dy| < EPS`):
   - Pure rotation mode
   - `v = 0`
   - `w = clip_angle(atan2(hy, hx)) / DT`
   - Uses heading vector to determine target orientation

2. **Zero X-Displacement** (`|dx| < EPS`):
   - Pure rotation based on y-displacement direction
   - `v = 0` 
   - `w = sign(dy) * π / (2 * DT)`
   - Rotates 90° in direction of y-displacement

3. **General Case**:
   - Combined linear and angular motion
   - `v = LINEAR_VEL * dx / |dy|`
   - `w = atan(dy / dx)`
   - Velocity proportional to x-displacement, scaled by y-displacement magnitude

**Safety Features**:
- All outputs are clipped to robot velocity limits
- Uses numerical epsilon to handle floating-point precision issues

### VelPublisher Node Class

**Location**: `scripts/publish_cmd.py:52`

#### Initialization

```python
def __init__(self):
    super().__init__("cmd_vel_publisher")
```

**Subscriptions**:
- Topic: `/waypoint` (from `WAYPOINT_TOPIC` in `topic_names.py`)
- Message Type: `Float32MultiArray`
- Callback: `waypoint_callback`
- Queue Size: 10

**Publishers**:
- Topic: `/cmd_vel`
- Message Type: `geometry_msgs/Twist`
- Queue Size: 10

#### Waypoint Callback

**Location**: `scripts/publish_cmd.py:67`

```python
def waypoint_callback(self, msg):
```

**Processing Flow**:
1. Extract waypoint data from `Float32MultiArray.data`
2. Pass waypoint to PD controller
3. Create `Twist` message with:
   - `linear.x = v` (forward velocity)
   - `angular.z = w` (yaw rate)
4. Publish to `/cmd_vel` topic

## ROS2 Integration Contracts

### Input Contract

**Topic**: `/waypoint`
**Message Type**: `std_msgs/Float32MultiArray`
**Expected Data Format**:
- Array length: 2 or 4 elements
- 2D: `[dx, dy]` - relative displacement to target
- 4D: `[dx, dy, hx, hy]` - displacement + normalized heading vector

**Data Semantics**:
- `dx, dy`: Relative position in robot's local coordinate frame (meters)
- `hx, hy`: Unit vector indicating desired heading direction
- Coordinate system: +x forward, +y left, standard robot convention

### Output Contract

**Topic**: `/cmd_vel`
**Message Type**: `geometry_msgs/Twist`
**Data Format**:
```
geometry_msgs/Twist:
  linear:
    x: float64  # Forward velocity (m/s)
    y: 0.0      # Always zero (no lateral motion)
    z: 0.0      # Always zero (no vertical motion)
  angular:
    x: 0.0      # Always zero (no roll)
    y: 0.0      # Always zero (no pitch) 
    z: float64  # Yaw rate (rad/s)
```

## Dependencies and Imports

### External Dependencies
- `rclpy` - ROS2 Python client library
- `numpy` - Numerical computations
- `yaml` - Configuration file parsing
- `cv_bridge` - ROS/OpenCV bridge (imported but unused)

### ROS2 Message Types
- `geometry_msgs.msg.Twist` - Robot velocity commands
- `std_msgs.msg.Float32MultiArray` - Waypoint data input

### Internal Dependencies
- `visualnav_transformer.deployment.src.topic_names.WAYPOINT_TOPIC` - Topic name constants

## Usage Examples

### Standalone Execution
```bash
python scripts/publish_cmd.py
```

### Integration with Navigation System
The script is typically used alongside navigation nodes:
```bash
# Terminal 1: Run navigation
python src/visualnav_transformer/deployment/src/navigate.py --goal-node 5

# Terminal 2: Run velocity publisher  
python scripts/publish_cmd.py

# Terminal 3: Manual control (optional)
python scripts/publish_cmd.py
```

## Error Handling

### Assertion Errors
- Validates waypoint array length (must be 2 or 4 elements)
- Raises `AssertionError` with descriptive message for invalid inputs

### Numerical Stability
- Uses `EPS = 1e-8` for floating-point comparisons
- Clips all velocity outputs to configured robot limits
- Handles division by zero through epsilon checking

## Performance Characteristics

- **Control Rate**: 9 Hz (RATE constant)
- **Latency**: Minimal - direct waypoint-to-velocity conversion
- **Memory Usage**: Low - stateless controller with minimal data storage
- **CPU Usage**: Very low - simple arithmetic operations only

## Configuration Dependencies

The script requires a valid `config/robot.yaml` file with the following structure:
```yaml
max_v: 0.2          # Maximum linear velocity (m/s)
max_w: 0.1          # Maximum angular velocity (rad/s)
frame_rate: 6       # Observation frame rate (Hz)
vel_navi_topic: /cmd_vel_mux/input/navi  # Navigation velocity topic
```

## Integration Points

### Upstream Dependencies
- Navigation models (GNM, ViNT, NoMaD) publishing to `/waypoint` topic
- Robot configuration in `config/robot.yaml`

### Downstream Dependencies  
- Robot base controller subscribing to `/cmd_vel` topic
- Velocity multiplexer routing navigation commands appropriately

## Limitations and Considerations

1. **No Obstacle Avoidance**: Pure waypoint following without collision checking
2. **No Velocity Smoothing**: Instantaneous velocity changes may cause jerky motion
3. **Simple Control Law**: Basic PD controller may not be optimal for all robot dynamics
4. **No Feedback**: Open-loop control without odometry or localization feedback
5. **Static Configuration**: Robot parameters loaded once at startup

## Future Enhancements

Potential improvements could include:
- Dynamic reconfiguration of control parameters
- Velocity smoothing and acceleration limiting
- Integration with obstacle avoidance systems
- Closed-loop control using odometry feedback
- Adaptive control gains based on robot dynamics