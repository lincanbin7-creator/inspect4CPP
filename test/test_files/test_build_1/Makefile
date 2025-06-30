# Makefile for building a simple C++ project

CXX = g++
CXXFLAGS = -Wall -std=c++17
SRC = main.cpp utils.cpp
OBJ = $(SRC:.cpp=.o)
TARGET = hello_make

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(OBJ)
	$(CXX) $(CXXFLAGS) -o $@ $^

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

clean:
	rm -f $(OBJ) $(TARGET)