#!/bin/bash

# ROS2 Exploration Script for NoMaD
# Usage: ./explore.sh "--model nomad"

# Create a new tmux session
session_name="ros2_explore_$(date +%s)"
tmux new-session -d -s $session_name

# Split the window into four panes
tmux selectp -t 0    # select the first (0) pane
tmux splitw -h -p 50 # split it into two halves
tmux selectp -t 0    # select the first (0) pane
tmux splitw -v -p 50 # split it into two halves

tmux selectp -t 2    # select the new, second (2) pane
tmux splitw -v -p 50 # split it into two halves
tmux selectp -t 0    # go back to the first pane

# Run the USB camera in the first pane
tmux select-pane -t 0
tmux send-keys "source /opt/ros/humble/setup.bash" Enter
tmux send-keys "ros2 run usb_cam usb_cam_node_exe --ros-args -p video_device:=/dev/video0 -p image_width:=640 -p image_height:=480 -p pixel_format:=yuyv -p camera_frame_id:=usb_cam" Enter

# Run the explore.py script with command line args in the second pane
tmux select-pane -t 1
tmux send-keys "source /opt/ros/humble/setup.bash" Enter
tmux send-keys "sleep 3" Enter  # Wait for camera
tmux send-keys "python explore.py $@" Enter

# Run the teleop.py script in the third pane
tmux select-pane -t 2
tmux send-keys "source /opt/ros/humble/setup.bash" Enter
tmux send-keys "python joy_teleop.py" Enter

# Run the pd_controller.py script in the fourth pane
tmux select-pane -t 3
tmux send-keys "source /opt/ros/humble/setup.bash" Enter
tmux send-keys "python pd_controller.py" Enter

echo "ROS2 NoMaD Exploration started!"
echo "Use 'tmux kill-session -t $session_name' to close all panes"

# Attach to the tmux session
tmux -2 attach-session -t $session_name
