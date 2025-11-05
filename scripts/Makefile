# my_slam_bringup/Makefile
slam:
\t./scripts/run_plant_slam.sh

stop:
\t./scripts/stop_all.sh

rviz:
\trviz2 -d rviz/plant.rviz

camera-only:
\tros2 run realsense2_camera realsense2_camera_node --ros-args --params-file params/realsense_plant.yaml
