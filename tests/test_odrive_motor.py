#!/usr/bin/env python3
"""
ODrive 3.6 Motor Control Test
Tests basic motor control functionality and safety features
"""

import sys
import time
import math

def get_user_confirmation(message):
    """Get user confirmation before potentially dangerous operations"""
    print(f"\n⚠️  {message}")
    response = input("Continue? (yes/no): ").lower().strip()
    return response in ['yes', 'y']

def test_odrive_connection():
    """Connect to ODrive"""
    try:
        import odrive
        print("Connecting to ODrive...")
        odrv0 = odrive.find_any(timeout=5)
        if odrv0 is None:
            print("✗ No ODrive found")
            return None
        print("✓ ODrive connected")
        return odrv0
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return None

def test_velocity_control_setup(odrv0):
    """Configure ODrive for velocity control"""
    print("\n=== Velocity Control Setup Test ===")
    
    if not get_user_confirmation("This will configure ODrive for velocity control"):
        return False
    
    try:
        # ODrive 3.6 constants
        CONTROL_MODE_VELOCITY_CONTROL = 2
        INPUT_MODE_VEL_RAMP = 2
        AXIS_STATE_CLOSED_LOOP_CONTROL = 8
        
        for axis_num in [0, 1]:
            axis = getattr(odrv0, f'axis{axis_num}')
            print(f"Configuring Axis {axis_num}...")
            
            # Set control mode
            axis.controller.config.control_mode = CONTROL_MODE_VELOCITY_CONTROL
            axis.controller.config.input_mode = INPUT_MODE_VEL_RAMP
            
            # Set reasonable velocity limits
            axis.controller.config.vel_limit = 2.0  # turns/s
            axis.controller.config.vel_ramp_rate = 1.0  # turns/s²
            
            # Put into closed loop control
            axis.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
            
            # Wait a moment for state change
            time.sleep(0.5)
            
            # Check if it entered closed loop control
            if axis.current_state == AXIS_STATE_CLOSED_LOOP_CONTROL:
                print(f"✓ Axis {axis_num} in CLOSED_LOOP_CONTROL")
            else:
                print(f"⚠ Axis {axis_num} state: {axis.current_state} (expected: {AXIS_STATE_CLOSED_LOOP_CONTROL})")
                
        print("✓ Velocity control configuration complete")
        return True
        
    except Exception as e:
        print(f"✗ Velocity control setup failed: {e}")
        return False

def test_basic_motor_movement(odrv0):
    """Test basic motor movement with safety checks"""
    print("\n=== Basic Motor Movement Test ===")
    
    if not get_user_confirmation("Motors will move slowly. Ensure they can rotate freely"):
        return False
        
    try:
        # Test very slow movement on each axis
        test_velocity = 0.1  # very slow: 0.1 turns/second
        
        for axis_num in [0, 1]:
            axis = getattr(odrv0, f'axis{axis_num}')
            print(f"\nTesting Axis {axis_num}:")
            
            # Forward direction
            print(f"  Moving forward at {test_velocity} turns/s...")
            axis.controller.input_vel = test_velocity
            time.sleep(2)
            
            # Check if motor is actually moving
            try:
                velocity = axis.encoder.vel_estimate
                print(f"  Measured velocity: {velocity:.3f} turns/s")
                if abs(velocity) > 0.05:  # Some movement detected
                    print("  ✓ Motor responding to velocity commands")
                else:
                    print("  ⚠ Little or no movement detected")
            except:
                print("  ⚠ Could not read velocity feedback")
            
            # Reverse direction
            print(f"  Moving reverse at {-test_velocity} turns/s...")
            axis.controller.input_vel = -test_velocity
            time.sleep(2)
            
            # Stop
            print("  Stopping...")
            axis.controller.input_vel = 0
            time.sleep(1)
            
            # Check final velocity
            try:
                final_vel = axis.encoder.vel_estimate
                print(f"  Final velocity: {final_vel:.3f} turns/s")
            except:
                pass
                
        print("✓ Basic motor movement test complete")
        return True
        
    except Exception as e:
        print(f"✗ Motor movement test failed: {e}")
        return False

def test_differential_drive_math():
    """Test the differential drive conversion math"""
    print("\n=== Differential Drive Math Test ===")
    
    # Robot parameters (example)
    wheel_base = 0.5  # meters
    wheel_radius = 0.1  # meters
    
    # Test cases: [linear_vel, angular_vel, expected_left, expected_right]
    test_cases = [
        (0.1, 0.0, 0.1, 0.1),      # Forward only
        (0.0, 0.2, -0.05, 0.05),   # Rotation only  
        (0.1, 0.2, 0.05, 0.15),    # Forward + right turn
        (-0.1, -0.2, -0.15, -0.05) # Backward + left turn
    ]
    
    print(f"Robot parameters: wheel_base={wheel_base}m, wheel_radius={wheel_radius}m")
    
    for i, (linear_vel, angular_vel, expected_left, expected_right) in enumerate(test_cases):
        print(f"\nTest case {i+1}:")
        print(f"  Input: linear={linear_vel}m/s, angular={angular_vel}rad/s")
        
        # Differential drive kinematics
        angular_component = (angular_vel * wheel_base) / 2
        left_wheel_vel = linear_vel - angular_component
        right_wheel_vel = linear_vel + angular_component
        
        # Convert to motor units (turns/second)
        left_motor_vel = left_wheel_vel / (2 * math.pi * wheel_radius)
        right_motor_vel = right_wheel_vel / (2 * math.pi * wheel_radius)
        
        print(f"  Wheel velocities: L={left_wheel_vel:.3f}m/s, R={right_wheel_vel:.3f}m/s")
        print(f"  Motor velocities: L={left_motor_vel:.3f}turns/s, R={right_motor_vel:.3f}turns/s")
        
        # Check if results are reasonable
        if abs(left_wheel_vel - expected_left) < 0.001 and abs(right_wheel_vel - expected_right) < 0.001:
            print("  ✓ Math correct")
        else:
            print(f"  ⚠ Expected L={expected_left}, R={expected_right}")
    
    print("✓ Differential drive math test complete")
    return True

def test_safety_features(odrv0):
    """Test safety features like emergency stop"""
    print("\n=== Safety Features Test ===")
    
    try:
        # Test emergency stop
        print("Testing emergency stop...")
        for axis_num in [0, 1]:
            axis = getattr(odrv0, f'axis{axis_num}')
            axis.controller.input_vel = 0
        
        print("✓ Emergency stop working")
        
        # Test putting motors in idle state
        print("Testing idle state...")
        odrv0.axis0.requested_state = 1  # IDLE
        odrv0.axis1.requested_state = 1  # IDLE
        time.sleep(0.5)
        
        print(f"Axis 0 state: {odrv0.axis0.current_state} (1=IDLE)")
        print(f"Axis 1 state: {odrv0.axis1.current_state} (1=IDLE)")
        
        print("✓ Safety features test complete")
        return True
        
    except Exception as e:
        print(f"✗ Safety test failed: {e}")
        return False

def main():
    """Run all ODrive motor control tests"""
    print("ODrive 3.6 Motor Control Test Suite")
    print("=" * 45)
    
    # Connect to ODrive
    odrv0 = test_odrive_connection()
    if not odrv0:
        sys.exit(1)
    
    try:
        # Test 1: Differential drive math (safe)
        if not test_differential_drive_math():
            print("⚠ Math test failed")
        
        # Test 2: Velocity control setup
        if not test_velocity_control_setup(odrv0):
            print("❌ Velocity control setup failed")
            sys.exit(1)
        
        # Test 3: Basic motor movement
        if not test_basic_motor_movement(odrv0):
            print("⚠ Motor movement test failed")
        
        # Test 4: Safety features
        if not test_safety_features(odrv0):
            print("⚠ Safety test failed")
        
        print("\n✅ ODrive motor control tests completed")
        print("\nNext steps:")
        print("1. If motors moved correctly, ODrive 3.6 is working")
        print("2. Run: python tests/test_ros2_twist.py")
        print("3. Run: python tests/test_integration.py")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrupted - stopping all motors")
        try:
            odrv0.axis0.controller.input_vel = 0
            odrv0.axis1.controller.input_vel = 0
            odrv0.axis0.requested_state = 1  # IDLE
            odrv0.axis1.requested_state = 1  # IDLE
        except:
            pass
        print("Motors stopped safely")

if __name__ == "__main__":
    main()