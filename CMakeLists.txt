cmake_minimum_required(VERSION 3.8)
project(my_slam_bringup)

find_package(ament_cmake REQUIRED)

# install launch, params, rviz, etc. into share/${PROJECT_NAME}
install(
  DIRECTORY launch params rviz scripts config urdf
  DESTINATION share/${PROJECT_NAME}
  USE_SOURCE_PERMISSIONS
)

ament_package()
