cmake_minimum_required(VERSION 3.10)

# Define project name and version
project(HelloCMake VERSION 1.0)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED True)

# Add executable target
add_executable(hello_cmake src/main.cpp)