all: myapp

myapp: main.o utils.o
	$(CXX) -o myapp main.o utils.o -lm -lpthread

main.o: main.cpp
	$(CXX) -c main.cpp

utils.o: utils.cpp
	$(CXX) -c utils.cpp

clean:
	rm -f *.o myapp