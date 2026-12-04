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

        # The node's argument parser rejects empty arguments, so there is one process with the
        # --publish-odom-tf switch and one without, and the condition picks which one starts.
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
            executable='quickie_500m_tf_node',
            name='quickie_500m_tf_node'
        ),

        
    ])  