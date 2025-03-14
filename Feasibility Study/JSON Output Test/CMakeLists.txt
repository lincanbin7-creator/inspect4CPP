# Set the minimum required CMake version
cmake_minimum_required(VERSION 3.10)

# Define the project name
project(MyCppProject)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED True)

# Find external libraries
find_package(Boost REQUIRED)   # Locate Boost library
find_package(OpenCV REQUIRED)  # Locate OpenCV library

# Include directories
include_directories(${Boost_INCLUDE_DIRS} ${OpenCV_INCLUDE_DIRS})

# Define source files
set(SOURCES
    src/main.cpp
    src/utils.cpp
)

# Create an executable
add_executable(MyApp ${SOURCES})

# Link external libraries
target_link_libraries(MyApp ${Boost_LIBRARIES} ${OpenCV_LIBS})

# Additional CMake configurations
add_library(MyLib STATIC src/mylib.cpp)
target_link_libraries(MyLib MyApp)
