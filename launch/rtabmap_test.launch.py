import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory  

def generate_launch_description():
    use_viz = LaunchConfiguration('viz')
    delete_db = LaunchConfiguration('delete_db_on_start')

    pkg_share = get_package_share_directory('my_slam_bringup')
    params_dir = os.path.join(pkg_share, 'params')

    return LaunchDescription([
        DeclareLaunchArgument('viz', default_value='false'),
        DeclareLaunchArgument('delete_db_on_start', default_value='true'),

        # === RealSense (topics => /camera/...) ===============================
        Node(
            package='realsense2_camera',
            executable='realsense2_camera_node',
            name='camera',
            namespace='',
            output='screen',
            parameters=[{
                'camera_name': 'camera',
                'serial_no': '936322071068',
                'enable_sync': True,
                'enable_color': True,
                'enable_depth': True,
                'enable_infra1': False,
                'enable_infra2': False,
                'align_depth.enable': True,
                'depth_module.depth_profile': '640x480x15',
                'depth_module.clip_distance': 1.5,
                'rgb_camera.color_profile': '640x480x15',
                'color_qos': 'SENSOR_DATA',
                'depth_qos': 'SENSOR_DATA',
                'camera_info_qos': 'SENSOR_DATA',
            }]
        ),

        # === RTAB-Map stack（/rtabmap 名前空間） ============================
        GroupAction(actions=[
            # --- RGBD同期ノード ---
            Node(
                package='rtabmap_sync',
                executable='rgbd_sync',
                name='rgbd_sync',
                output='screen',
                namespace='rtabmap',
                remappings=[
                    ('rgb/image', '/camera/color/image_raw'),
                    ('depth/image', '/camera/aligned_depth_to_color/image_raw'),
                    ('rgb/camera_info', '/camera/color/camera_info'),
                ],
                parameters=[os.path.join(params_dir, 'sync_params.yaml')],
            ),

            # --- オドメトリ推定ノード ---
            Node(
                package='rtabmap_odom',
                executable='rgbd_odometry',
                name='rgbd_odometry',
                output='screen',
                namespace='rtabmap',
                parameters=[os.path.join(params_dir, 'odom_params.yaml')],
            ),

            # --- SLAM本体 ---
            Node(
                package='rtabmap_slam',
                executable='rtabmap',
                name='rtabmap',
                namespace='rtabmap',
                output='screen',
                parameters=[
                    os.path.join(params_dir, 'rtabmap_params.yaml'),
                    {'subscribe_rgbd': True},
                ],
            ),

            # --- 可視化ノード（必要時のみ） ---
            Node(
                condition=IfCondition(use_viz),
                package='rtabmap_viz',
                executable='rtabmap_viz',
                name='rtabmap_viz',
                output='screen',
                namespace='rtabmap',
                parameters=[{'use_sim_time': False, 'subscribe_rgbd': True}],
                remappings=[
                    ('rgb/image', '/camera/color/image_raw'),
                    ('depth/image', '/camera/aligned_depth_to_color/image_raw'),
                    ('rgb/camera_info', '/camera/color/camera_info'),
                    ('rgbd_image', 'rgbd_image'),
                    ('odom', 'odom'),
                ],
            ),

            # --- 可視化ノードを削除し、RViz2を使う例 ---
            Node(
                package='rviz2',
                executable='rviz2',
                name='rviz2',
                output='screen',
                arguments=['-d', os.path.join(pkg_share, 'config', 'rtabmap_slam.rviz')],
            ),


            # --- base_link→camera_link の静的TF ---
            Node(
                package='tf2_ros',
                executable='static_transform_publisher',
                name='static_tf_pub_base_to_cam',
                output='screen',
                arguments=[
                    '--frame-id', 'base_link',
                    '--child-frame-id', 'camera_link',
                    '--x', '0', '--y', '0', '--z', '0',
                    '--yaw', '0', '--pitch', '0', '--roll', '0',
                    # '--ros-args', '--log-level', 'debug'  # ← デバッグ用にコメントで残す
                ],
            ),
        ]),
    ])
