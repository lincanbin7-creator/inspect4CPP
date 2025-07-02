/**
 * A basic calculator.
 */
class Calculator {
public:
    int add(int a, int b); ///< Adds two numbers

protected:
    int memory;

private:
    int multiply(int x, int y);
};

int Calculator::add(int a, int b) {
    return a + b;
}