all: mytool

mytool: main.o utils.o
	#g++ 链接行用于被解析器检测到
	g++ main.o utils.o -o mytool -lm

clean:
	rm -f *.o mytool
