// A base class with a pure virtual method, and a derived class that implements it.

class Base {
public:
    virtual void run() const = 0; // pure virtual
    virtual ~Base();              // virtual destructor
};

class Derived : public Base {
public:
    Derived();
    ~Derived() override;

    void run() const override;    // override of pure virtual
    static void reset();          // static method
};