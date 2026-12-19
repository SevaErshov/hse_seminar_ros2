"""Start the mobile manipulator with ROS 2 state and command bridges."""
import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, SetEnvironmentVariable, Shutdown
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = Path(get_package_share_directory('basic_robot'))
    resources = os.pathsep.join(filter(None, [
        str(share / 'models'), os.getenv('GZ_SIM_RESOURCE_PATH')]))
    clock = {'use_sim_time': True}
    topics = [
        '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
        '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
    ] + [f'/arm/j{i}/cmd_pos@std_msgs/msg/Float64]gz.msgs.Double' for i in range(1, 7)]
    world = str(share / 'models/mobile_lab.sdf')
    description = (share / 'models/mobile.urdf').read_text(encoding='utf-8')
    gui = LaunchConfiguration('gui')
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', description='Show Gazebo GUI'),
        DeclareLaunchArgument('rviz', default_value=gui, description='Show RViz2'),
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', resources),
        ExecuteProcess(cmd=['gz', 'sim', '-r', world], condition=IfCondition(gui),
                       output='screen', on_exit=Shutdown()),
        ExecuteProcess(cmd=['gz', 'sim', '-s', '-r', world], condition=UnlessCondition(gui),
                       output='screen', on_exit=Shutdown()),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=topics, parameters=[clock], output='screen'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[clock, {
                 'robot_description': ParameterValue(description, value_type=str),
             }]),
        Node(package='rviz2', executable='rviz2', parameters=[clock],
             arguments=['-d', str(share / 'rviz/wildthumper_config.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
