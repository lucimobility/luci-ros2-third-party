# luci_third_party

This page covers the root `luci_third_party` package and its two launch files, then summarizes the
stand-alone packages in this repo. Each of those has its own README, linked from the
[root README](https://github.com/lucimobility/luci-ros2-third-party/blob/main/README.md).

## Prerequisites

Source ROS 2 before using the launch files below. They start nodes from other packages, which must
be installed:

| Launch file | Packages it needs |
| --- | --- |
| `wheelchair.launch.py` | `luci_grpc_interface` and `luci_transforms` |
| `awl_description.launch.py` | `joint_state_publisher`, `robot_state_publisher`, `rviz2` and `xacro` |

`luci_third_party` does not declare these as dependencies, so installing it does not install them.

## Wheelchair launch file

Run the following to start the nodes:
```
ros2 launch luci_third_party wheelchair.launch.py ip:=<chair ip address>
```

To also broadcast the `odom` to `base_link` transform on `/tf`, so 3D viewers such as Foxglove and
RViz can show the chair moving:

```bash
ros2 launch luci_third_party wheelchair.launch.py ip:=<chair ip address> publish_odom_tf:=true
```

Launches:

- The gRPC interface node (from `luci_grpc_interface`). The required `ip` launch argument is the
  address of the chair to connect to, and is passed to the node with its `-a` flag. The optional
  `publish_odom_tf` launch argument (default `false`) starts the node with its `--publish-odom-tf`
  switch when set to `true`. It is off by default so it cannot clash with another publisher of the
  `odom` to `base_link` transform, such as a navigation stack with its own odometry. It needs a
  `luci_grpc_interface` release that has the `--publish-odom-tf` switch.
- The LUCI transform node (from `luci_transforms`), which publishes the transforms between
  `base_link` and all the sensors. The transforms are for the Quickie 500M wheelchair.

## URDF launch file

```bash
ros2 launch luci_third_party awl_description.launch.py
```

Launches:

- The joint state publisher, which publishes the joints from the xacro file.
- The robot state publisher, which publishes the description of the robot.
- rviz2, using the rviz config to show the robot description topic. The `rviz_config_file` launch
  argument sets the config file, and defaults to the installed `config/luci_view.rviz`.

## Stand-alone packages

This repo also holds two packages that are installed and run separately from `luci_third_party`.
They are published to the LUCI apt repository and are already installed in the LUCI SDK Docker
image. Both need `luci_messages` and the LUCI gRPC interface node running.

```bash
sudo apt install ros-humble-luci-full-camera-pointcloud ros-humble-twist-to-joystick-converter
```

### luci_full_camera_pointcloud

Combines the depth images from the chair's left, right and rear cameras into one point cloud in the
`base_link` frame, published on `luci/depth_combined_pointcloud`. The gRPC interface node must be
started with `-f <rate>`, or the camera information it needs is never published.

```bash
ros2 launch luci_full_camera_pointcloud luci_full_camera_pointcloud.launch.py
```

See the [package README](https://github.com/lucimobility/luci-ros2-third-party/tree/main/luci_full_camera_pointcloud)
for the topics, behaviour and known limitations.

### twist_to_joystick_converter

Converts `cmd_vel` (`geometry_msgs/Twist`) into LUCI joystick commands on `luci/remote_joystick`, so
navigation stacks and teleop tools can drive the chair.

```bash
ros2 launch twist_to_joystick_converter twist_to_joystick.launch.py
```

This node drives a real wheelchair, so read the
[package README](https://github.com/lucimobility/luci-ros2-third-party/tree/main/twist_to_joystick_converter)
before using it:

- The default calibration is for the Quickie Q500M, drive profile 3, speed setting 3. For any other
  chair, profile or speed setting, measure your own and pass it with the `params_file` launch argument.
- The node does not activate remote control. Activate and remove the input source yourself with the
  gRPC interface services, matching the node's `input_source` parameter.
- While autonomous remote control is active the chair's physical joystick is disabled. Remove the
  input source when you are done.

## Customizing a stand-alone package

To change one of the stand-alone packages, build your copy in your own workspace and source it after
the ROS installation. It takes precedence over the installed package of the same name, so you do not
need to uninstall or rename anything:

```bash
colcon build --symlink-install --paths <path to your copy of the package>
source install/setup.bash
```

Source `install/setup.bash` in every new terminal. In Docker, keep your workspace on a mounted
volume, because edits made inside a container are lost when it is removed.
