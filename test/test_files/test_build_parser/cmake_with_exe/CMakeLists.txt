cmake_minimum_required(VERSION 3.10)
project(MyApp)

add_executable(MyApp main.cpp utils.cpp)

find_package(OpenCV REQUIRED)
target_link_libraries(MyApp OpenCV::Core)