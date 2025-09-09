# Test Suite for ODrive 3.6 Integration

This directory contains test files to verify ODrive 3.6 compatibility and ROS2 integration with your visual navigation system.

## Test Files

### 1. `test_odrive_connection.py`
**Purpose**: Verify ODrive 3.6 hardware connection and basic functionality
**Tests**:
- ODrive Python library import
- USB connection to ODrive 3.6
- Hardware/firmware version detection
- Basic configuration access
- Error status checking

**Run**: 
```bash
python tests/test_odrive_connection.py
```

**Expected Output**: Connection details, voltage readings, axis states

---

### 2. `test_odrive_motor.py` ⚠️ 
**Purpose**: Test motor control functionality (MOTORS WILL MOVE!)
**Tests**:
- Velocity control mode configuration
- Basic motor movement commands
- Differential drive kinematics math
- Safety features and emergency stops

**⚠️ WARNING**: Motors will move during this test. Ensure they can rotate freely.

**Run**:
```bash
python tests/test_odrive_motor.py
```

**Safety**: User confirmation required before each motor test

---

### 3. `test_ros2_twist.py`
**Purpose**: Verify ROS2 functionality independent of ODrive
**Tests**:
- ROS2 library imports (rclpy, geometry_msgs)
- Twist message creation and manipulation
- ROS2 node creation
- Publisher/subscriber functionality
- Interactive message testing

**Run**:
```bash
source /opt/ros/humble/setup.bash  # Ensure ROS2 is sourced
python tests/test_ros2_twist.py
```

**Interactive**: Includes optional publisher/subscriber tests

---

### 4. `test_integration.py` ⚠️⚠️
**Purpose**: Complete integration test of ROS2 → ODrive pipeline (MOTORS WILL MOVE!)
**Tests**:
- All library imports together
- ODrive + ROS2 simultaneous operation
- Twist message → differential drive conversion
- Complete control loop verification
- Real motor response validation

**⚠️ WARNING**: This is the most comprehensive test with actual motor movement.

**Run**:
```bash
source /opt/ros/humble/setup.bash
python tests/test_integration.py
```

---

## Testing Workflow

### Step 1: Basic Connectivity
```bash
# Test ODrive hardware connection
python tests/test_odrive_connection.py
```
**Expected**: ✅ ODrive found, voltage readings, serial number

### Step 2: ROS2 Verification  
```bash
# Test ROS2 setup (no motors involved)
source /opt/ros/humble/setup.bash
python tests/test_ros2_twist.py
```
**Expected**: ✅ All ROS2 imports successful, Twist messages working

### Step 3: Motor Control (Optional)
```bash
# Test motor control (CAREFUL - motors will move!)
python tests/test_odrive_motor.py
```
**Expected**: ✅ Motors respond to velocity commands

### Step 4: Complete Integration (Optional)
```bash
# Test everything together (CAREFUL - motors will move!)
python tests/test_integration.py
```
**Expected**: ✅ Complete ROS2 → ODrive control chain working

## Troubleshooting Guide

### ODrive Not Found
```
✗ No ODrive found
```
**Solutions**:
- Check USB cable connection
- Verify ODrive power supply
- Check permissions: `sudo chmod 666 /dev/ttyACM*`
- List USB devices: `lsusb | grep STM`

### ROS2 Import Errors
```
✗ Failed to import rclpy
```
**Solutions**:
- Source ROS2: `source /opt/ros/humble/setup.bash`
- Install geometry_msgs: `sudo apt install ros-humble-geometry-msgs`
- Verify ROS2 installation: `ros2 --help`

### ODrive Library Missing
```
✗ Failed to import ODrive library
```
**Solutions**:
- Install ODrive: `pip install --upgrade odrive`
- Check Python path: `python3 -c "import sys; print(sys.path)"`

### Motors Not Moving
```
⚠ Little or no movement detected
```
**Solutions**:
- Check motor connections (M0, M1)
- Verify motor calibration completed
- Check current limits in ODrive configuration
- Ensure motors are not mechanically blocked

### Permission Denied
```
Permission denied: '/dev/ttyACM0'
```
**Solutions**:
- Add user to dialout group: `sudo usermod -a -G dialout $USER`
- Set permissions: `sudo chmod 666 /dev/ttyACM*`
- Or run with sudo (not recommended)

## Safety Notes

⚠️ **IMPORTANT SAFETY GUIDELINES**:

1. **Before Motor Tests**: Ensure motors/wheels can rotate freely
2. **Emergency Stop**: Press Ctrl+C to stop any test immediately
3. **Low Velocities**: Tests use very low speeds (0.1 turns/s)
4. **Confirmation Required**: Motor tests require user confirmation
5. **Immediate Stop**: All tests stop motors before exiting

## Test Results Interpretation

### ✅ PASS
Test completed successfully, feature working correctly

### ❌ FAIL  
Test failed, issue needs to be resolved before proceeding

### ⚠️ WARNING
Test completed but with warnings, may still work

### ⏭️ SKIP
Test was skipped (user choice or dependency missing)

## Integration with Main System

Once all tests pass, you can run the complete system:

```bash
# Terminal 1: Navigation
python src/visualnav_transformer/deployment/src/navigate.py --goal-node 5

# Terminal 2: Velocity converter
python scripts/publish_cmd.py

# Terminal 3: ODrive bridge
python scripts/odrive_bridge.py
```

The tests verify each component works individually before running the integrated system.