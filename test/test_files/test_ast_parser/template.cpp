#include <iostream>

template <typename T>
T add(T a, T b) {
    return a + b;
}

template <typename T>
class Box {
public:
    T value;
    Box(T v) : value(v) {}

    void print() const {
        std::cout << "Box value: " << value << std::endl;
    }
};

int main() {
    int result = add<int>(3, 4);

    Box<std::string> b("hello");
    b.print();

    return 0;
}