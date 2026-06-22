cmake_minimum_required(VERSION 3.5)
project(go2_high_five)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(quadropted_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "action/HighFive.action"
)

install(PROGRAMS
  go2_high_five/controller.py
  go2_high_five/high_five_server.py
  scripts/high_five_client.py
  scripts/high_five_demo.py
  scripts/integration_test.py
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY
  go2_high_five
  DESTINATION lib/python3.12/site-packages
)

install(DIRECTORY 
launch config
  DESTINATION share/${PROJECT_NAME}
)

ament_package()