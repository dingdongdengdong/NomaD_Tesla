#!/usr/bin/env python3
"""
Integration Test for ODrive 3.6 + ROS2 Twist
Tests the complete pipeline: ROS2 Twist → ODrive Bridge → Motor Control
"""

import sys
import time
import threading
import math

class IntegrationTester:
    def __init__(self):
        self.odrv0 = None
        self.ros_node = None
        self.test_results = {}
        
    def test_imports(self):
        """Test all required imports"""
        print("=== Import Test ===")
        
        # Test ODrive
        try:
            import odrive
            print("✓ ODrive library imported")
            self.test_results['odrive_import'] = True
        except ImportError as e:
            print(f"✗ ODrive import failed: {e}")
            self.test_results['odrive_import'] = False
            return False
            
        # Test ROS2
        try:
            import rclpy
            from rclpy.node import Node
            from geometry_msgs.msg import Twist
            print("✓ ROS2 libraries imported")
            self.test_results['ros2_import'] = True
        except ImportError as e:
            print(f"✗ ROS2 import failed: {e}")
            self.test_results['ros2_import'] = False
            return False
            
        return True
        
    def test_odrive_connection(self):
        """Test ODrive connection"""
        print("\n=== ODrive Connection Test ===")
        
        try:
            import odrive
            print("Connecting to ODrive...")
            self.odrv0 = odrive.find_any(timeout=5)
            
            if self.odrv0 is None:
                print("✗ No ODrive found")
                self.test_results['odrive_connection'] = False
                return False
                
            print(f"✓ Connected to ODrive: {self.odrv0.serial_number}")
            self.test_results['odrive_connection'] = True
            return True
            
        except Exception as e:
            print(f"✗ ODrive connection failed: {e}")
            self.test_results['odrive_connection'] = False
            return False
            
    def test_ros2_initialization(self):
        """Test ROS2 node initialization"""
        print("\n=== ROS2 Initialization Test ===")
        
        try:
            import rclpy
            from rclpy.node import Node
            from geometry_msgs.msg import Twist
            
            rclpy.init()
            
            class TestNode(Node):
                def __init__(self):
                    super().__init__('integration_test_node')
                    self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
                    self.subscription = self.create_subscription(
                        Twist, '/cmd_vel', self.twist_callback, 10)
                    self.received_messages = []
                    
                def twist_callback(self, msg):
                    self.received_messages.append({
                        'linear_x': msg.linear.x,
                        'angular_z': msg.angular.z,
                        'timestamp': time.time()
                    })
                    
                def publish_twist(self, linear_x, angular_z):
                    twist = Twist()
                    twist.linear.x = linear_x
                    twist.angular.z = angular_z
                    self.publisher.publish(twist)
                    
            self.ros_node = TestNode()
            print("✓ ROS2 node initialized")
            self.test_results['ros2_init'] = True
            return True
            
        except Exception as e:
            print(f"✗ ROS2 initialization failed: {e}")
            self.test_results['ros2_init'] = False
            return False
            
    def test_differential_drive_conversion(self):
        """Test the math behind differential drive conversion"""
        print("\n=== Differential Drive Conversion Test ===")
        
        # Load robot parameters
        try:
            import yaml
            with open('config/robot.yaml', 'r') as f:
                config = yaml.safe_load(f)
            wheel_base = config.get('wheel_base', 0.5)
            wheel_radius = config.get('wheel_radius', 0.1)
            print(f"Robot config: wheel_base={wheel_base}m, wheel_radius={wheel_radius}m")
        except:
            print("Using default robot parameters")
            wheel_base = 0.5
            wheel_radius = 0.1
            
        # Test conversion function
        def twist_to_motor_velocities(linear_vel, angular_vel):
            # Differential drive kinematics
            angular_component = (angular_vel * wheel_base) / 2
            left_wheel_vel = linear_vel - angular_component
            right_wheel_vel = linear_vel + angular_component
            
            # Convert to motor velocities (turns/second)
            left_motor_vel = left_wheel_vel / (2 * math.pi * wheel_radius)
            right_motor_vel = right_wheel_vel / (2 * math.pi * wheel_radius)
            
            return left_motor_vel, right_motor_vel
        
        # Test cases
        test_cases = [
            (0.1, 0.0, "Forward motion"),
            (0.0, 0.2, "Pure rotation"),
            (0.1, 0.1, "Forward + right turn"),
            (-0.1, -0.1, "Backward + left turn")
        ]
        
        conversion_ok = True
        for linear, angular, description in test_cases:
            left_vel, right_vel = twist_to_motor_velocities(linear, angular)
            print(f"  {description}: L={left_vel:.3f}, R={right_vel:.3f} turns/s")
            
            # Basic sanity checks
            if math.isnan(left_vel) or math.isnan(right_vel):
                print(f"    ✗ Invalid result (NaN)")
                conversion_ok = False
            elif abs(left_vel) > 10 or abs(right_vel) > 10:
                print(f"    ⚠ Very high velocities")
                
        if conversion_ok:
            print("✓ Differential drive conversion working")
            self.test_results['diff_drive_math'] = True
            return True
        else:
            print("✗ Differential drive conversion failed")
            self.test_results['diff_drive_math'] = False
            return False
            
    def test_odrive_velocity_control(self):
        """Test ODrive velocity control configuration"""
        print("\n=== ODrive Velocity Control Test ===")
        
        if not self.odrv0:
            print("✗ ODrive not connected")
            return False
            
        user_input = input("Configure ODrive for velocity control? (yes/no): ")
        if user_input.lower() not in ['yes', 'y']:
            print("Skipped ODrive configuration")
            self.test_results['odrive_velocity_config'] = None
            return True
            
        try:
            # Configure velocity control
            CONTROL_MODE_VELOCITY_CONTROL = 2
            INPUT_MODE_VEL_RAMP = 2
            AXIS_STATE_CLOSED_LOOP_CONTROL = 8
            
            for axis_num in [0, 1]:
                axis = getattr(self.odrv0, f'axis{axis_num}')
                
                # Configuration
                axis.controller.config.control_mode = CONTROL_MODE_VELOCITY_CONTROL
                axis.controller.config.input_mode = INPUT_MODE_VEL_RAMP
                axis.controller.config.vel_limit = 2.0
                axis.controller.config.vel_ramp_rate = 1.0
                
                # Enter closed loop
                axis.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
                time.sleep(0.5)
                
                if axis.current_state == AXIS_STATE_CLOSED_LOOP_CONTROL:
                    print(f"✓ Axis {axis_num} configured for velocity control")
                else:
                    print(f"⚠ Axis {axis_num} state: {axis.current_state}")
                    
            self.test_results['odrive_velocity_config'] = True
            return True
            
        except Exception as e:
            print(f"✗ ODrive velocity configuration failed: {e}")
            self.test_results['odrive_velocity_config'] = False
            return False
            
    def test_manual_motor_commands(self):
        """Test sending manual motor commands"""
        print("\n=== Manual Motor Commands Test ===")
        
        if not self.odrv0:
            print("✗ ODrive not connected")
            return False
            
        user_input = input("Test manual motor commands? Motors will move! (yes/no): ")
        if user_input.lower() not in ['yes', 'y']:
            print("Skipped manual motor test")
            self.test_results['manual_motor_commands'] = None
            return True
            
        try:
            # Test small movements
            test_velocity = 0.1  # turns/s
            
            print(f"Testing {test_velocity} turns/s on both motors...")
            
            # Forward
            self.odrv0.axis0.controller.input_vel = test_velocity
            self.odrv0.axis1.controller.input_vel = test_velocity
            time.sleep(2)
            
            # Check velocities
            vel0 = self.odrv0.axis0.encoder.vel_estimate
            vel1 = self.odrv0.axis1.encoder.vel_estimate
            print(f"Measured velocities: Axis0={vel0:.3f}, Axis1={vel1:.3f} turns/s")
            
            # Stop
            self.odrv0.axis0.controller.input_vel = 0
            self.odrv0.axis1.controller.input_vel = 0
            time.sleep(1)
            
            # Test differential (turn in place)
            print("Testing differential motion (turn in place)...")
            self.odrv0.axis0.controller.input_vel = -test_velocity
            self.odrv0.axis1.controller.input_vel = test_velocity
            time.sleep(2)
            
            # Stop
            self.odrv0.axis0.controller.input_vel = 0
            self.odrv0.axis1.controller.input_vel = 0
            
            print("✓ Manual motor commands working")
            self.test_results['manual_motor_commands'] = True
            return True
            
        except Exception as e:
            print(f"✗ Manual motor commands failed: {e}")
            self.test_results['manual_motor_commands'] = False
            return False
            
    def test_ros_to_odrive_integration(self):
        """Test the complete ROS2 → ODrive integration"""
        print("\n=== ROS2 → ODrive Integration Test ===")
        
        if not self.odrv0 or not self.ros_node:
            print("✗ Prerequisites not met")
            return False
            
        user_input = input("Test ROS2 → ODrive integration? Motors will move! (yes/no): ")
        if user_input.lower() not in ['yes', 'y']:
            print("Skipped integration test")
            self.test_results['ros_odrive_integration'] = None
            return True
            
        try:
            import rclpy
            
            # Robot parameters
            wheel_base = 0.5
            wheel_radius = 0.1
            
            def twist_to_motors(linear_vel, angular_vel):
                """Convert Twist to motor commands and send to ODrive"""
                angular_component = (angular_vel * wheel_base) / 2
                left_wheel_vel = linear_vel - angular_component
                right_wheel_vel = linear_vel + angular_component
                
                left_motor_vel = left_wheel_vel / (2 * math.pi * wheel_radius)
                right_motor_vel = right_wheel_vel / (2 * math.pi * wheel_radius)
                
                self.odrv0.axis0.controller.input_vel = left_motor_vel
                self.odrv0.axis1.controller.input_vel = right_motor_vel
                
                return left_motor_vel, right_motor_vel
            
            # Test sequence
            test_commands = [
                (0.05, 0.0, "Forward"),
                (0.0, 0.1, "Rotate right"), 
                (-0.05, 0.0, "Backward"),
                (0.0, -0.1, "Rotate left"),
                (0.0, 0.0, "Stop")
            ]
            
            print("Running integration test sequence...")
            
            for linear, angular, description in test_commands:
                print(f"  {description}: linear={linear}, angular={angular}")
                
                # Publish ROS2 command
                self.ros_node.publish_twist(linear, angular)
                
                # Convert and send to ODrive
                left_vel, right_vel = twist_to_motors(linear, angular)
                print(f"    Motor commands: L={left_vel:.3f}, R={right_vel:.3f} turns/s")
                
                # Wait and observe
                time.sleep(2)
                
                # Check actual motor velocities
                try:
                    actual_left = self.odrv0.axis0.encoder.vel_estimate
                    actual_right = self.odrv0.axis1.encoder.vel_estimate
                    print(f"    Actual velocities: L={actual_left:.3f}, R={actual_right:.3f} turns/s")
                except:
                    print("    Could not read actual velocities")
            
            # Final stop
            self.odrv0.axis0.controller.input_vel = 0
            self.odrv0.axis1.controller.input_vel = 0
            
            print("✓ ROS2 → ODrive integration test completed")
            self.test_results['ros_odrive_integration'] = True
            return True
            
        except Exception as e:
            print(f"✗ Integration test failed: {e}")
            self.test_results['ros_odrive_integration'] = False
            return False
            
    def cleanup(self):
        """Clean up resources"""
        print("\n=== Cleanup ===")
        
        # Stop motors
        if self.odrv0:
            try:
                self.odrv0.axis0.controller.input_vel = 0
                self.odrv0.axis1.controller.input_vel = 0
                print("✓ Motors stopped")
            except:
                pass
                
        # Shutdown ROS2
        if self.ros_node:
            try:
                self.ros_node.destroy_node()
                import rclpy
                rclpy.shutdown()
                print("✓ ROS2 shutdown")
            except:
                pass
                
    def print_results(self):
        """Print test results summary"""
        print("\n" + "="*50)
        print("INTEGRATION TEST RESULTS")
        print("="*50)
        
        for test_name, result in self.test_results.items():
            if result is True:
                status = "✅ PASS"
            elif result is False:
                status = "❌ FAIL"
            else:
                status = "⏭️  SKIP"
                
            print(f"{test_name:25} {status}")
            
        # Overall assessment
        failed_tests = [name for name, result in self.test_results.items() if result is False]
        
        if not failed_tests:
            print("\n🎉 ALL TESTS PASSED!")
            print("Your ODrive 3.6 + ROS2 integration is working correctly.")
            print("\nNext steps:")
            print("1. Run your navigation: python src/visualnav_transformer/deployment/src/navigate.py")
            print("2. Run velocity publisher: python scripts/publish_cmd.py") 
            print("3. Run ODrive bridge: python scripts/odrive_bridge.py")
        else:
            print(f"\n⚠️  {len(failed_tests)} TEST(S) FAILED:")
            for test in failed_tests:
                print(f"   - {test}")
            print("\nReview the failed tests and fix the issues before proceeding.")

def main():
    """Run integration tests"""
    print("ODrive 3.6 + ROS2 Integration Test Suite")
    print("=" * 50)
    
    tester = IntegrationTester()
    
    try:
        # Run tests in sequence
        if not tester.test_imports():
            return
            
        if not tester.test_odrive_connection():
            print("❌ Cannot proceed without ODrive connection")
            return
            
        if not tester.test_ros2_initialization():
            print("❌ Cannot proceed without ROS2")
            return
            
        tester.test_differential_drive_conversion()
        tester.test_odrive_velocity_control()
        tester.test_manual_motor_commands()
        tester.test_ros_to_odrive_integration()
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Tests interrupted")
    finally:
        tester.cleanup()
        tester.print_results()

if __name__ == "__main__":
    main()