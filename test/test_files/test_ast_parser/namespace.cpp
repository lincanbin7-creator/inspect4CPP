#include <string>

namespace math {
    int add(int a, int b) {
        return a + b;
    }

    namespace geometry {
        class Point {
        public:
            int x, y;

            Point(int a, int b) : x(a), y(b) {}

            int area() const {
                return x * y;
            }
        };
    }
}

int main() {
    math::geometry::Point p(3, 4);
    int result = math::add(1, 2);
    return 0;
}