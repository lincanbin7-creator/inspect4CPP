all: tool1 tool2

tool1: t1.o
	$(CXX) t1.o -o tool1 -lm

tool2: t2.o
	$(CXX) t2.o -o tool2 -lpthread

clean:
	rm -f *.o tool1 tool2
