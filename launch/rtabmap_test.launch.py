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

        # === RealSense settings ===============================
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

                # 'depth_module.emitter_enabled': 1,
                # 'depth_module.exposure': 8500,
                # 'depth_module.gain': 16,
                # 'rgb_camera.auto_exposure_priority': 0,

                'depth_module.depth_profile': '640x480x30',
                'rgb_camera.color_profile': '640x480x30',
                'enable_infra1': False,
                'enable_infra2': False,
            }]
        ),

        # === Static TF (RealSense → base_link) =================
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_base_to_cam',
            output='screen',
            arguments=[
                '0', '0', '0',   # xyz
                '0', '0', '0',   # rpy
                'base_link', 'rs_camera_link'
            ],
        ),

        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_odom_to_base',
            arguments=['0', '0', '0', '0', '0', '0', 'odom', 'base_link']
        ),


        # === RTAB-Map stack ====================================
        GroupAction(actions=[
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

            Node(
                package='rtabmap_odom',
                executable='rgbd_odometry',
                name='rgbd_odometry',
                output='screen',
                namespace='rtabmap',
                parameters=[os.path.join(params_dir, 'odom_params.yaml')],
            ),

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
        ]),

        # === RTAB-Map Visualization ============================
        Node(
            package='rtabmap_viz',
            executable='rtabmap_viz',
            name='rtabmap_viz',
            output='screen',
            parameters=[
                {'subscribe_rgbd': True},
                {'queue_size': 10},
            ],
            remappings=[
                ('rgbd_image', '/rtabmap/rgbd_image'),
                ('odom', '/rtabmap/odom'),
            ],
            condition=IfCondition(use_viz),
        ),
    ])
