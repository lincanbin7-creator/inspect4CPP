// This is a sample enum
enum Color {
    RED,
    GREEN = 2,
    BLUE
};

// Global variable
int global_counter = 0;

// Function with parameters
void say_hello(const char* name) {
    // Do something
}

// Function with documentation
/// Adds two integers
int add(int a, int b) {
    return a + b;
}

// Struct with members and doc
/// Represents a 2D point
struct Point {
    float x;
    float y;
};

// Class with methods and fields
/// Simple counter class
class Counter {
private:
    int count;

public:
    /// Constructor
    Counter() : count(0) {}

    /// Increments the counter
    void increment() {
        count++;
    }

    /// Returns the current count
    int get() const {
        return count;
    }
};