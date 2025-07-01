cmake_minimum_required(VERSION 3.10)
project(MyLib)

add_library(MyLib STATIC lib.cpp lib.h)

find_package(Boost REQUIRED)
target_link_libraries(MyLib Boost::boost)