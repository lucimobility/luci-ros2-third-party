# luci-third-party

## Wheelchair launch file

After correctly sourcing ROS2, run the following to start the node:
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
Run the following command:
```
ros2 launch luci_third_party awl_description.launch.py
```
The launch file starts the joint state publisher and robot state publisher for the urdf as well as showing it in rviz. 