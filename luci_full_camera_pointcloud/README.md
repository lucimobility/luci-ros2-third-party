# luci_full_camera_pointcloud

Converts the three depth image streams from a LUCI-equipped wheelchair's left, right, and rear
cameras into a single combined `sensor_msgs/PointCloud2` in the chair's `base_link` frame.

## Architecture

```text
luci/depth_left_camera   ─┐
luci/depth_right_camera  ─┼─► ApproximateTime sync ─► matched (left, right, rear)
luci/depth_rear_camera   ─┘                                       │
                                                                   ▼
                                       per camera: convertDepthToBaseLinkPointCloud()
                                       (back-project depth image -> XYZ points, then
                                        rotate + translate into base_link, in one pass)
                                                                   │
                                                                   ▼
                                                    combinePointClouds()
                                              (concatenate all three into one cloud)
                                                                   │
                                                                   ▼
                                         luci/depth_combined_pointcloud (base_link, all three)
```

## Topics

### Subscribed

| Topic | Type | Description |
| --- | --- | --- |
| `luci/depth_left_camera` | `sensor_msgs/Image` (16UC1) | Left camera raw depth |
| `luci/depth_right_camera` | `sensor_msgs/Image` (16UC1) | Right camera raw depth |
| `luci/depth_rear_camera` | `sensor_msgs/Image` (16UC1) | Rear camera raw depth |
| `luci/left_camera_info` | `luci_messages/LuciCameraInfo` | Left-camera information |
| `luci/right_camera_info` | `luci_messages/LuciCameraInfo` | Right-camera information |
| `luci/rear_camera_info` | `luci_messages/LuciCameraInfo` | Rear-camera information |

### Published

| Topic | Frame | Description |
| --- | --- | --- |
| `luci/depth_combined_pointcloud` | `base_link` | All three cameras, transformed and concatenated |

## Prerequisites

- A ROS 2 workspace (or install) that provides `luci_messages`: the `ros-humble-luci-messages`
  apt package, or the [luci-ros2-msgs](https://github.com/lucimobility/luci-ros2-msgs) repository.
- The LUCI gRPC interface node must be running **with the `-f` flag**. The camera info this node
  needs is published together with the IR frames, which the interface only streams when it is
  started with `-f <rate>` (frames per second per camera). Without `-f` the depth images still
  arrive, but the camera info never does, so the node keeps logging the waiting warning (see
  Behavior) and publishes no cloud. For example, to stream at 5 fps per camera:

  ```bash
  ros2 run luci_grpc_interface grpc_interface_node -a <chair ip address> -f 5
  ```

## Install

The package is published to the LUCI apt repository and is already installed in the LUCI SDK Docker image:

```bash
sudo apt install ros-humble-luci-full-camera-pointcloud
```

To change the package for your own use, build your copy in your own workspace as described under
[Customizing a package](../README.md#customizing-a-package). It takes precedence over the installed one.

## Build from source

From the repository root:

```bash
colcon build --paths luci_full_camera_pointcloud
source install/setup.bash
```

## Run

```bash
ros2 launch luci_full_camera_pointcloud luci_full_camera_pointcloud.launch.py
```

## Behavior

- **Waits for camera info.** Nothing is published until a `LuciCameraInfo` message has arrived for
  all three cameras. While depth frames arrive but camera info has not, the node logs a warning
  every 5 seconds saying which cameras it is still waiting for. If that warning never clears,
  check that the interface node was started with `-f` (see Prerequisites).
- **Camera info is latched.** Only the first valid message per camera is used (intrinsics and the
  camera-to-`base_link` transform). Later messages are ignored, so restart the node after the
  chair's camera calibration changes. A message with too few intrinsics, translation or rotation
  values is rejected with an error and the node keeps waiting.
- **Bad depth frames.** A depth image that is not `16UC1` (or `mono16`), or whose size does not
  match its `step` and `height`, gives an empty cloud for that camera and an error (at most once
  every 5 seconds). The other two cameras are still published.
- **Invalid pixels.** A raw depth of `0` means no measurement. It is published as a NaN point, so
  the cloud has `is_dense = false` and you need to filter NaNs before using it.
- **Output layout.** The combined cloud is unorganized (`height = 1`), with XYZ `float32` fields.
  Its stamp is the newest of the three input image stamps.

## Tuning

These are compile-time constants at the top of `src/luci_full_camera_pointcloud.cpp`. The node has
no ROS parameters, so changing any of them means rebuilding.

| Constant | Value | Meaning |
| --- | --- | --- |
| `COMBINED_FRAME_ID` | `"base_link"` | `frame_id` of the published cloud. |
| `DEPTH_SCALE` | `0.0001` | Meters per raw depth count (i.e. each unit in the 16-bit depth image is 0.1mm). |
| `SYNC_SLOP_SECONDS` | `0.05` | Max allowed `header.stamp` spread between the three depth frames for `ApproximateTime` to consider them a match. |
| `SYNC_QUEUE_SIZE` | `5` | Depth-frame history kept per camera by the `message_filters::Synchronizer` while it searches for a match. |
| `CAMERA_INFO_QUEUE_SIZE` | `1` | Queue depth for the `LuciCameraInfo` subscriptions; only the first valid message per camera is ever used (see `storeCameraInfo`'s latch). |
| `PUBLISHER_QUEUE_SIZE` | `3` | Queue depth for the `luci/depth_combined_pointcloud` publisher. |

## Known limitations

- No overlap handling when concatenating the three cameras into `luci/depth_combined_pointcloud`:
  clouds are appended as-is, so physically overlapping fields of view between adjacent cameras
  will show up as duplicate/overlapping.
