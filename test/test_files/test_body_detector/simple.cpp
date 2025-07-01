#include "header.h"
#include <string>

// A free function with no parameters
int foo() {
    return 42;
}

// A free function taking parameters and returning std::string
std::string bar(int a, double b) {
    return std::to_string(a + static_cast<int>(b));
}

// A static helper function in the same translation unit; should also be detected
static void helper() {
    // intentionally empty
}

// main should be excluded by the feature extractor
int main() {
    foo();
    return 0;
}