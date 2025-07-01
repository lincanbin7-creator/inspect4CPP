cmake_minimum_required(VERSION 3.0)
project(DepProj)

# find a couple of external dependencies
find_package(OpenCV)
find_package(Threads REQUIRED)

# build target
add_executable(DepApp main.cpp no_includes.cpp)
target_link_libraries(DepApp PRIVATE OpenCV Threads)