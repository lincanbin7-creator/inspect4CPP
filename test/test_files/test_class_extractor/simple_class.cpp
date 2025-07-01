// A very simple class with fields and methods
class A {
public:
    A();                          // constructor
    ~A();                         // destructor

    int getValue() const;         // const member function
    void setValue(int v);         // non‐const member function

private:
    int x_;                       // private data member
    static bool helper();         // private static method
};