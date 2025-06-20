/**
 * @file example_3.cpp
 * @brief This file contains example C++ code for Doxygen XML parsing tests.
 */

/**
 * @brief Adds two integers.
 * @param a First integer
 * @param b Second integer
 * @return Sum of a and b
 */
int add(int a, int b) {
    return a + b;
}

/**
 * @brief Multiplies two floating point numbers.
 * @param x First number
 * @param y Second number
 * @return Product of x and y
 */
float multiply(float x, float y) {
    return x * y;
}

/**
 * @class Calculator
 * @brief A simple calculator class for demonstration.
 */
class Calculator {
public:
    /**
     * @brief Subtract two integers.
     * @param x Minuend
     * @param y Subtrahend
     * @return Difference x - y
     */
    int subtract(int x, int y);

    /**
     * @brief Divide two integers.
     * @param numerator Numerator
     * @param denominator Denominator
     * @return Result of division
     * @throws std::runtime_error if denominator is zero
     */
    double divide(int numerator, int denominator);
};

int Calculator::subtract(int x, int y) {
    return x - y;
}

double Calculator::divide(int numerator, int denominator) {
    if (denominator == 0) {
        throw std::runtime_error("Division by zero");
    }
    return static_cast<double>(numerator) / denominator;
}