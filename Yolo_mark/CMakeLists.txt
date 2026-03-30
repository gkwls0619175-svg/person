cmake_minimum_required(VERSION 3.5) # 버전 상향 권장
project(yolo_mark CXX)

# 1. ROS 2 및 필요한 패키지 찾기
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(OpenCV REQUIRED)

# 기존 설정 유지
set(sources main.cpp)
add_executable(yolo_mark ${sources})
target_compile_options(yolo_mark PUBLIC -std=c++11 -fpermissive -w -Wall)

# 2. ROS 2 의존성 연결
ament_target_dependencies(yolo_mark rclcpp std_msgs OpenCV)
target_link_libraries(yolo_mark -L/usr/lib64 -ldl)

# 3. [핵심] 파이썬 스크립트 설치 설정
# 패키지 안에 'scripts' 폴더를 만들고 그 안에 파이썬 파일을 넣었다고 가정합니다.
install(PROGRAMS
  realsense_yolo.py
  DESTINATION lib/${PROJECT_NAME}
)

# 4. 실행 파일 설치 (C++용)
install(TARGETS
  yolo_mark
  DESTINATION lib/${PROJECT_NAME}
)

# 5. ROS 2 패키지 등록
ament_package()
