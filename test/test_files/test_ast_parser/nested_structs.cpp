#include <iostream>

class Container {
public:
    struct Point {
        int x;
        int y;
    };

    enum Status {
        OK,
        FAIL
    };

    void printStatus(Status s) {
        if (s == OK)
            std::cout << "OK" << std::endl;
        else
            std::cout << "FAIL" << std::endl;
    }
};

int main() {
    Container::Point p = {1, 2};
    Container c;
    c.printStatus(Container::OK);
    return 0;
}