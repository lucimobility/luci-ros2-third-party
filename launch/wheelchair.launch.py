# Copyright 2025 LUCI Mobility, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from launch import LaunchDescription
from launch.actions import ExecuteProcess, DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    ip = LaunchConfiguration('ip')
    ip_launch_arg = DeclareLaunchArgument('ip', description='LUCI Chair IP address')

    # Off by default so the node does not publish the odom to base_link transform when something
    # else (for example a navigation stack with its own odometry) already does.
    publish_odom_tf = LaunchConfiguration('publish_odom_tf')
    publish_odom_tf_launch_arg = DeclareLaunchArgument(
        'publish_odom_tf', default_value='false',
        description="Broadcast the odom to base_link transform on /tf ('true' or 'false')")

    return LaunchDescription([
        ip_launch_arg,
        publish_odom_tf_launch_arg,

        # One process starts the node with the --publish-odom-tf switch and the other starts it
        # without, and the condition picks which one runs.
        ExecuteProcess(
            cmd=['ros2', 'run', 'luci_grpc_interface', 'grpc_interface_node', '-a', ip,
                 '--publish-odom-tf'],
            output='screen',
            name='grpc_node',
            condition=IfCondition(publish_odom_tf)
        ),

        ExecuteProcess(
            cmd=['ros2', 'run', 'luci_grpc_interface', 'grpc_interface_node', '-a', ip],
            output='screen',
            name='grpc_node',
            condition=UnlessCondition(publish_odom_tf)
        ),

        Node(
            package='luci_transforms',
            executable='luci_dev_kit_tf_node',
            name='luci_dev_kit_tf_node'
        ),

        
    ])  