#!/usr/bin/env python3
"""
ROS2 Twist Message Test
Tests ROS2 functionality and Twist message handling separately from ODrive
"""

import sys
import time
import threading

def test_ros2_imports():
    """Test if ROS2 can be imported"""
    print("=== ROS2 Import Test ===")
    
    try:
        import rclpy
        print("✓ rclpy imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import rclpy: {e}")
        print("  Make sure ROS2 is installed and sourced")
        return False
    
    try:
        from rclpy.node import Node
        print("✓ Node class imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Node: {e}")
        return False
    
    try:
        from geometry_msgs.msg import Twist
        print("✓ Twist message imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Twist: {e}")
        print("  Install: sudo apt install ros-humble-geometry-msgs")
        return False
    
    print("✓ All ROS2 imports successful")
    return True

def test_twist_message_creation():
    """Test creating and manipulating Twist messages"""
    print("\n=== Twist Message Creation Test ===")
    
    try:
        from geometry_msgs.msg import Twist
        
        # Create a Twist message
        twist = Twist()
        print("✓ Empty Twist message created")
        
        # Set linear velocity
        twist.linear.x = 0.5  # m/s forward
        twist.linear.y = 0.0  # m/s lateral (unused for differential drive)
        twist.linear.z = 0.0  # m/s vertical (unused)
        
        # Set angular velocity
        twist.angular.x = 0.0  # rad/s roll (unused)
        twist.angular.y = 0.0  # rad/s pitch (unused) 
        twist.angular.z = 0.2  # rad/s yaw (rotation)
        
        print(f"✓ Twist message configured:")
        print(f"  Linear:  x={twist.linear.x}, y={twist.linear.y}, z={twist.linear.z}")
        print(f"  Angular: x={twist.angular.x}, y={twist.angular.y}, z={twist.angular.z}")
        
        return True
        
    except Exception as e:
        print(f"✗ Twist message creation failed: {e}")
        return False

class TwistTestPublisher:
    """Test publisher for Twist messages"""
    
    def __init__(self):
        import rclpy
        from rclpy.node import Node
        from geometry_msgs.msg import Twist
        
        rclpy.init()
        
        class TestNode(Node):
            def __init__(self):
                super().__init__('twist_test_publisher')
                self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
                self.timer = self.create_timer(0.5, self.publish_test_twist)
                self.counter = 0
                
            def publish_test_twist(self):
                twist = Twist()
                
                # Cycle through different commands
                if self.counter < 4:  # Forward
                    twist.linear.x = 0.1
                    twist.angular.z = 0.0
                    self.get_logger().info(f"Publishing: FORWARD ({self.counter+1}/4)")
                elif self.counter < 8:  # Right turn
                    twist.linear.x = 0.0
                    twist.angular.z = -0.2
                    self.get_logger().info(f"Publishing: RIGHT TURN ({self.counter-3}/4)")
                elif self.counter < 12:  # Backward
                    twist.linear.x = -0.1
                    twist.angular.z = 0.0
                    self.get_logger().info(f"Publishing: BACKWARD ({self.counter-7}/4)")
                elif self.counter < 16:  # Left turn
                    twist.linear.x = 0.0
                    twist.angular.z = 0.2
                    self.get_logger().info(f"Publishing: LEFT TURN ({self.counter-11}/4)")
                else:  # Stop
                    twist.linear.x = 0.0
                    twist.angular.z = 0.0
                    self.get_logger().info("Publishing: STOP")
                    
                self.publisher.publish(twist)
                self.counter += 1
                
                if self.counter >= 17:  # Stop after full cycle
                    self.get_logger().info("Test sequence complete")
                    rclpy.shutdown()
        
        self.node = TestNode()
        
    def spin(self):
        import rclpy
        try:
            rclpy.spin(self.node)
        except:
            pass
        finally:
            if self.node:
                self.node.destroy_node()

class TwistTestSubscriber:
    """Test subscriber for Twist messages"""
    
    def __init__(self):
        import rclpy
        from rclpy.node import Node  
        from geometry_msgs.msg import Twist
        
        rclpy.init()
        
        class TestNode(Node):
            def __init__(self):
                super().__init__('twist_test_subscriber')
                self.subscription = self.create_subscription(
                    Twist, '/cmd_vel', self.twist_callback, 10)
                self.message_count = 0
                
            def twist_callback(self, msg):
                self.message_count += 1
                self.get_logger().info(
                    f"Received Twist #{self.message_count}: "
                    f"linear.x={msg.linear.x:.2f}, angular.z={msg.angular.z:.2f}"
                )
                
        self.node = TestNode()
        
    def spin(self):
        import rclpy
        try:
            rclpy.spin(self.node)
        except:
            pass
        finally:
            if self.node:
                self.node.destroy_node()

def test_ros2_node_creation():
    """Test creating a basic ROS2 node"""
    print("\n=== ROS2 Node Creation Test ===")
    
    try:
        import rclpy
        from rclpy.node import Node
        
        # Initialize ROS2
        rclpy.init()
        
        class TestNode(Node):
            def __init__(self):
                super().__init__('test_node')
                self.get_logger().info('Test node created successfully')
        
        # Create node
        node = TestNode()
        print("✓ ROS2 node created successfully")
        
        # Clean up
        node.destroy_node()
        rclpy.shutdown()
        
        return True
        
    except Exception as e:
        print(f"✗ ROS2 node creation failed: {e}")
        try:
            import rclpy
            rclpy.shutdown()
        except:
            pass
        return False

def test_twist_publisher():
    """Test publishing Twist messages"""
    print("\n=== Twist Publisher Test ===")
    
    print("This test will publish Twist messages to /cmd_vel for 10 seconds")
    response = input("Continue? (yes/no): ").lower().strip()
    if response not in ['yes', 'y']:
        print("Skipped Twist publisher test")
        return True
        
    try:
        print("Starting Twist publisher...")
        print("In another terminal, run: ros2 topic echo /cmd_vel")
        print("You should see Twist messages being published")
        
        publisher = TwistTestPublisher()
        
        # Run in thread with timeout
        def run_publisher():
            publisher.spin()
            
        pub_thread = threading.Thread(target=run_publisher)
        pub_thread.daemon = True
        pub_thread.start()
        
        # Wait for publisher to complete
        pub_thread.join(timeout=10)
        
        print("✓ Twist publisher test completed")
        return True
        
    except Exception as e:
        print(f"✗ Twist publisher test failed: {e}")
        return False

def test_twist_echo():
    """Test echoing Twist messages"""
    print("\n=== Twist Echo Test ===")
    
    print("This test will listen for Twist messages on /cmd_vel")
    print("In another terminal, run:")
    print("  ros2 topic pub /cmd_vel geometry_msgs/Twist '{linear: {x: 0.5}, angular: {z: 0.1}}'")
    print("Press Ctrl+C to stop listening")
    
    response = input("Start listening? (yes/no): ").lower().strip()
    if response not in ['yes', 'y']:
        print("Skipped Twist echo test")
        return True
    
    try:
        subscriber = TwistTestSubscriber()
        print("Listening for Twist messages...")
        subscriber.spin()
        
        print("✓ Twist echo test completed")
        return True
        
    except KeyboardInterrupt:
        print("\n✓ Twist echo test completed (interrupted)")
        return True
    except Exception as e:
        print(f"✗ Twist echo test failed: {e}")
        return False

def main():
    """Run all ROS2 Twist tests"""
    print("ROS2 Twist Message Test Suite")
    print("=" * 35)
    
    # Test 1: ROS2 imports
    if not test_ros2_imports():
        print("\n❌ ROS2 import tests FAILED")
        print("Make sure ROS2 is installed and sourced:")
        print("  source /opt/ros/humble/setup.bash")
        sys.exit(1)
    
    # Test 2: Twist message creation
    if not test_twist_message_creation():
        print("\n❌ Twist message creation FAILED") 
        sys.exit(1)
    
    # Test 3: Node creation
    if not test_ros2_node_creation():
        print("\n❌ ROS2 node creation FAILED")
        sys.exit(1)
    
    # Test 4: Publisher (optional)
    if not test_twist_publisher():
        print("\n⚠ Twist publisher test failed")
    
    # Test 5: Echo/Subscriber (interactive)
    if not test_twist_echo():
        print("\n⚠ Twist echo test failed")
    
    print("\n✅ ROS2 Twist tests completed")
    print("\nNext steps:")
    print("1. If ROS2 is working, run: python tests/test_integration.py")
    print("2. Or run the full system with: python scripts/odrive_bridge.py")

if __name__ == "__main__":
    main()