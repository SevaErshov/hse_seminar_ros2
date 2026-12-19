cmake_minimum_required(VERSION 3.10)
project(basic_robot)

# Default to C99
if(NOT CMAKE_C_STANDARD)
  set(CMAKE_C_STANDARD 99)
endif()

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
# uncomment the following section in order to fill in
# further dependencies manually.
# find_package(<dependency> REQUIRED)

find_package(Python3 REQUIRED COMPONENTS Interpreter)
set(mobile_files
  ${CMAKE_CURRENT_BINARY_DIR}/mobile.sdf
  ${CMAKE_CURRENT_BINARY_DIR}/mobile.urdf
  ${CMAKE_CURRENT_BINARY_DIR}/mobile_lab.sdf)
add_custom_command(OUTPUT ${mobile_files}
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/scripts/mobile_model.py
          ${CMAKE_CURRENT_BINARY_DIR}
  DEPENDS scripts/mobile_model.py models/wildthumper/model.sdf worlds/lab.sdf
  VERBATIM)
add_custom_target(mobile_description ALL DEPENDS ${mobile_files})
install(FILES ${mobile_files} DESTINATION share/${PROJECT_NAME}/models)

install(
  DIRECTORY launch meshes models config rviz worlds
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(mobile_model scripts/check_model.py)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # uncomment the line when a copyright and license is not present in all source files
  #set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # uncomment the line when this package is not in a git repo
  #set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
