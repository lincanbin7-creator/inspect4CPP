cmake_minimum_required(VERSION 3.10)
project(MultiTargets)

add_executable(app1 main1.cpp)
add_library(lib1 STATIC lib1.cpp)
add_executable(app2 main2.cpp)

find_package(Boost)
target_link_libraries(app2 boost_system)
