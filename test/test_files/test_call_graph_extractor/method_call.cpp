// method_call.cpp
class Worker {
public:
    void setup() {}
    void execute() {
        setup();
    }
};

int main() {
    Worker w;
    w.execute();
}