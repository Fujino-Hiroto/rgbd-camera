import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory  

def generate_launch_description():
    use_viz = LaunchConfiguration('viz')

    pkg_share = get_package_share_directory('my_slam_bringup')
    params_dir = os.path.join(pkg_share, 'params')

    return LaunchDescription([
        DeclareLaunchArgument('viz', default_value='false'),

        # === RealSense settings（最小構成） ===============================
        Node(
            package='realsense2_camera',
            executable='realsense2_camera_node',
            name='rs_camera',
            output='screen',
            parameters=[{
                'camera_name': 'rs_camera',

                'enable_color': True,
                'enable_depth': True,
                'enable_sync': True,
                'enable_rgbd': True,
                'align_depth.enable': True,
                'enable_tf': True,


                'depth_module.depth_profile': '640x480x30',
                'rgb_camera.color_profile': '640x480x30',
                'enable_infra1': False,
                'enable_infra2': False,

            }]
        ),

        # === RTAB-Map stack（最小構成） ============================
        GroupAction(actions=[

            # --- RGBD同期ノード ---
            Node(
                package='rtabmap_sync',
                executable='rgbd_sync',
                name='rgbd_sync',
                output='screen',
                namespace='rtabmap',
                remappings=[
                    ('rgb/image', '/camera/rs_camera/color/image_raw'),
                    ('depth/image', '/camera/rs_camera/aligned_depth_to_color/image_raw'),
                    ('rgb/camera_info', '/camera/rs_camera/color/camera_info'),
                ],
                parameters=[os.path.join(params_dir, 'sync_params.yaml')],
            ),

            # --- Odometry ---
            Node(
                package='rtabmap_odom',
                executable='rgbd_odometry',
                name='rgbd_odometry',
                output='screen',
                namespace='rtabmap',
                parameters=[os.path.join(params_dir, 'odom_params.yaml')],
            ),

            # --- SLAM core ---
            Node(
                package='rtabmap_slam',
                executable='rtabmap',
                name='rtabmap',
                output='screen',
                namespace='rtabmap',
                parameters=[
                    os.path.join(params_dir, 'rtabmap_params.yaml'),
                    {'subscribe_rgbd': True},
                ],
            ),

            # --- Static TF ---
            Node(
                package='tf2_ros',
                executable='static_transform_publisher',
                name='static_tf_pub_base_to_cam',
                output='screen',
                arguments=[
                    '0', '0', '0',  # xyz
                    '0', '0', '0',  # rpy
                    'base_link', 'rs_camera_link'
                ],
            ),
        ]),
    ])
