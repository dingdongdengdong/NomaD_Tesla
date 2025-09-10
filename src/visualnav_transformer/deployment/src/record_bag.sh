#!/bin/bash

# ROS2 Data Recording Script for NoMaD Training
# Usage: ./record_bag.sh <bag_name>

if [ $# -eq 0 ]; then
    echo "Usage: $0 <bag_name>"
    echo "Example: $0 nomad_training_data"
    exit 1
fi

# Create bags directory if it doesn't exist
mkdir -p ../topomaps/bags

# Create a new tmux session
session_name="record_bag_$(date +%s)"
tmux new-session -d -s $session_name

# Split the window into four panes
tmux selectp -t 0    # select the first (0) pane
tmux splitw -v -p 75 # split it into 25/75
tmux selectp -t 1    # select bottom pane
tmux splitw -h -p 67 # split into 33/67
tmux selectp -t 2    # select bottom right
tmux splitw -h -p 50 # split into 50/50

# Pane 0: USB Camera
tmux select-pane -t 0
tmux send-keys "source /opt/ros/humble/setup.bash" Enter
tmux send-keys "ros2 run usb_cam usb_cam_node_exe --ros-args -p video_device:=/dev/video0 -p image_width:=640 -p image_height:=480 -p pixel_format:=yuyv -p camera_frame_id:=usb_cam" Enter

# Pane 1: Joy Teleop
tmux select-pane -t 1
tmux send-keys "source /opt/ros/humble/setup.bash" Enter
tmux send-keys "sleep 3" Enter  # Wait for camera to start
tmux send-keys "python joy_teleop.py" Enter

# Pane 2: Robot Base (if available)
tmux select-pane -t 2
tmux send-keys "source /opt/ros/humble/setup.bash" Enter
tmux send-keys "echo 'Connect your robot base and publish /odom topic'" Enter
tmux send-keys "# ros2 run your_robot_driver robot_node" Enter

# Pane 3: ROS2 Bag Recording
tmux select-pane -t 3
tmux send-keys "cd ../topomaps/bags" Enter
tmux send-keys "source /opt/ros/humble/setup.bash" Enter
tmux send-keys "sleep 5" Enter  # Wait for all nodes to start
tmux send-keys "ros2 bag record /image_raw /cmd_vel /odom /joy -o $1" Enter

echo "Recording setup complete!"
echo "Press CTRL+C in the bag recording pane when done"
echo "Use 'tmux kill-session -t $session_name' to close all panes"

# Attach to the tmux session
tmux -2 attach-session -t $session_name
