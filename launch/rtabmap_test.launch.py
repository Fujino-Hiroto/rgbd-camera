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
            name='camera',
            output='screen',
            remappings=[
                    ('/camera/camera/color/image_raw', '/camera/color/image_raw'),
                    ('/camera/camera/color/camera_info', '/camera/color/camera_info'),
                    ('/camera/camera/aligned_depth_to_color/image_raw',
                    '/camera/aligned_depth_to_color/image_raw'),
                ],
            parameters=[{
                'enable_color': True,
                'enable_depth': True,

                # 初期は align_depth OFF（後でONにできる）
                'align_depth.enable': True,

                # 安定していた default profile を使用
                'depth_module.depth_profile': '640x480x30',
                'rgb_camera.color_profile': '640x480x30',

                # QoS はデフォルトで良い。まずは全部OFF
                # 'color_qos': 'SENSOR_DATA',
                # 'depth_qos': 'SENSOR_DATA',
                # 'camera_info_qos': 'SENSOR_DATA',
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
                    ('rgb/image', '/camera/color/image_raw'),
                    ('depth/image', '/camera/aligned_depth_to_color/image_raw'),
                    ('rgb/camera_info', '/camera/color/camera_info'),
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

            # --- rtabmap_viz（後でON） ---
            # Node(
            #     condition=IfCondition(use_viz),
            #     package='rtabmap_viz',
            #     executable='rtabmap_viz',
            #     name='rtabmap_viz',
            #     output='screen',
            #     namespace='rtabmap',
            #     parameters=[{'subscribe_rgbd': True}],
            # ),

            # --- RViz（初期化時はOFF） ---
            # Node(
            #     package='rviz2',
            #     executable='rviz2',
            #     name='rviz2',
            #     output='screen',
            #     arguments=['-d', os.path.join(pkg_share, 'config', 'rtabmap_slam.rviz')],
            # ),

            # --- Static TF ---
            Node(
                package='tf2_ros',
                executable='static_transform_publisher',
                name='static_tf_pub_base_to_cam',
                output='screen',
                arguments=[
                    '0', '0', '0',  # xyz
                    '0', '0', '0',  # rpy
                    'base_link', 'camera_link'
                ],
            ),
        ]),
    ])
