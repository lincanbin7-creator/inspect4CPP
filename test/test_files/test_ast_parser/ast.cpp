#include <iostream>

enum Color {
    RED, GREEN, BLUE
};

struct Point {
    int x;
    int y;
};

class Shape {
public:
    Shape() {}
    virtual void draw() const {
        std::cout << "Drawing Shape" << std::endl;
    }
};

class Circle : public Shape {
private:
    double radius;

public:
    Circle(double r) : radius(r) {}

    void draw() const override {
        std::cout << "Drawing Circle" << std::endl;
    }

    double area() const {
        return 3.14 * radius * radius;
    }
};

int add(int a, int b) {
    return a + b;
}

int main() {
    Circle c(5.0);
    c.draw();
    std::cout << "Area: " << c.area() << std::endl;
    return 0;
}