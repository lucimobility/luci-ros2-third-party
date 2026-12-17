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

import launch
import launch_ros.actions
import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, PathJoinSubstitution, LaunchConfiguration
from launch_ros.substitutions import ExecutableInPackage, FindPackageShare


def generate_launch_description():

    return LaunchDescription([
        DeclareLaunchArgument(
            name='rviz_config_file',
            default_value=[get_package_share_directory('luci_third_party'),
                           '/config/luci_view.rviz'],
            description='Full path to the RVIZ config file to use'),

        Node(package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher'),

        Node(package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[
                    {"robot_description":
                        Command([ExecutableInPackage("xacro", "xacro"), " ",
                                PathJoinSubstitution(
                                [FindPackageShare("luci_third_party"), "urdf/awl_description.xacro"])])}]),

        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d',  LaunchConfiguration('rviz_config_file')],
            output='screen'),

    ])