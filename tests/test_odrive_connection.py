#!/usr/bin/env python3
"""
ODrive 3.6 Connection Test
Tests basic connectivity and information retrieval from ODrive 3.6
"""

import sys
import time

def test_odrive_import():
    """Test if ODrive library can be imported"""
    print("=== ODrive Import Test ===")
    try:
        import odrive
        print("✓ ODrive library imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Failed to import ODrive library: {e}")
        print("  Install with: pip install --upgrade odrive")
        return False

def test_odrive_connection():
    """Test connection to ODrive 3.6"""
    print("\n=== ODrive Connection Test ===")
    try:
        import odrive
        print("Searching for ODrive...")
        
        # Try to find any ODrive
        odrv0 = odrive.find_any(timeout=10)
        
        if odrv0 is None:
            print("✗ No ODrive found")
            print("  Check: USB cable, power supply, permissions")
            return False, None
            
        print("✓ ODrive connected successfully")
        return True, odrv0
        
    except Exception as e:
        print(f"✗ ODrive connection failed: {e}")
        return False, None

def test_odrive_info(odrv0):
    """Get ODrive information and status"""
    print("\n=== ODrive Information Test ===")
    try:
        # Basic information
        print(f"Serial Number: {odrv0.serial_number}")
        print(f"Bus Voltage: {odrv0.vbus_voltage:.2f}V")
        
        # Try to get hardware version (may not work on ODrive 3.6)
        try:
            hw_major = odrv0.hw_version_major
            hw_minor = odrv0.hw_version_minor
            print(f"Hardware Version: v{hw_major}.{hw_minor}")
        except:
            print("Hardware Version: Not available (normal for ODrive 3.6)")
            
        # Try to get firmware version
        try:
            fw_major = odrv0.fw_version_major
            fw_minor = odrv0.fw_version_minor
            fw_revision = odrv0.fw_version_revision
            print(f"Firmware Version: v{fw_major}.{fw_minor}.{fw_revision}")
        except:
            print("Firmware Version: Not available")
            
        # Axis states
        print(f"Axis 0 State: {odrv0.axis0.current_state}")
        print(f"Axis 1 State: {odrv0.axis1.current_state}")
        
        # State meanings
        states = {
            0: "UNDEFINED",
            1: "IDLE", 
            2: "STARTUP_SEQUENCE",
            3: "FULL_CALIBRATION_SEQUENCE",
            4: "MOTOR_CALIBRATION",
            5: "SENSORLESS_CONTROL",
            6: "ENCODER_INDEX_SEARCH",
            7: "ENCODER_OFFSET_CALIBRATION",
            8: "CLOSED_LOOP_CONTROL",
            9: "LOCKIN_SPIN",
            10: "ENCODER_DIR_FIND",
            11: "HOMING"
        }
        
        state0 = states.get(odrv0.axis0.current_state, "UNKNOWN")
        state1 = states.get(odrv0.axis1.current_state, "UNKNOWN")
        print(f"Axis 0: {state0}")
        print(f"Axis 1: {state1}")
        
        # Check for errors
        try:
            if odrv0.axis0.error != 0:
                print(f"⚠ Axis 0 Error: {hex(odrv0.axis0.error)}")
            if odrv0.axis1.error != 0:
                print(f"⚠ Axis 1 Error: {hex(odrv0.axis1.error)}")
        except:
            print("Error status: Not available")
            
        print("✓ ODrive information retrieved")
        return True
        
    except Exception as e:
        print(f"✗ Failed to get ODrive info: {e}")
        return False

def test_basic_configuration_access(odrv0):
    """Test access to basic configuration parameters"""
    print("\n=== Configuration Access Test ===")
    try:
        # Try to access control mode settings
        mode0 = odrv0.axis0.controller.config.control_mode
        mode1 = odrv0.axis1.controller.config.control_mode
        
        control_modes = {
            0: "VOLTAGE_CONTROL",
            1: "TORQUE_CONTROL", 
            2: "VELOCITY_CONTROL",
            3: "POSITION_CONTROL"
        }
        
        print(f"Axis 0 Control Mode: {control_modes.get(mode0, f'UNKNOWN({mode0})')}")
        print(f"Axis 1 Control Mode: {control_modes.get(mode1, f'UNKNOWN({mode1})')}")
        
        # Try to access velocity limits
        try:
            vel_limit0 = odrv0.axis0.controller.config.vel_limit
            vel_limit1 = odrv0.axis1.controller.config.vel_limit
            print(f"Axis 0 Velocity Limit: {vel_limit0} turns/s")
            print(f"Axis 1 Velocity Limit: {vel_limit1} turns/s")
        except:
            print("Velocity limits: Not accessible")
            
        print("✓ Configuration access working")
        return True
        
    except Exception as e:
        print(f"✗ Configuration access failed: {e}")
        return False

def main():
    """Run all ODrive connection tests"""
    print("ODrive 3.6 Connection Test Suite")
    print("=" * 40)
    
    # Test 1: Import
    if not test_odrive_import():
        sys.exit(1)
    
    # Test 2: Connection
    connected, odrv0 = test_odrive_connection()
    if not connected:
        print("\n❌ ODrive connection tests FAILED")
        print("Troubleshooting:")
        print("1. Check USB cable connection")
        print("2. Ensure ODrive is powered on")
        print("3. Check USB permissions: sudo chmod 666 /dev/ttyACM*")
        print("4. Try: lsusb | grep STM")
        sys.exit(1)
    
    # Test 3: Information
    if not test_odrive_info(odrv0):
        print("\n⚠ ODrive info retrieval failed (may still work)")
    
    # Test 4: Configuration
    if not test_basic_configuration_access(odrv0):
        print("\n⚠ Configuration access failed (may still work)")
    
    print("\n✅ ODrive connection tests PASSED")
    print("\nNext steps:")
    print("1. Run: python tests/test_odrive_motor.py")
    print("2. Run: python tests/test_ros2_twist.py")

if __name__ == "__main__":
    main()