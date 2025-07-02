// class_methods.cpp

class Calculator {
public:
    /// Constructor
    Calculator() {}

    /// Destructor
    ~Calculator() {}

    /// Adds two numbers
    int add(int x, int y) {
        return x + y;
    }

    /// Multiplies two numbers
    static int multiply(int x, int y) {
        return x * y;
    }

    /// Pure virtual method
    virtual int abstract_operation(int x) = 0;
};