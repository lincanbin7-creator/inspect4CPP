#include <iostream>

void log_message() {
    std::cout << "Logging message" << std::endl;
}

void process_data() {
    log_message();
}

class Worker {
public:
    void do_work() {
        log_message();
        process_data();
    }
};

int main() {
    log_message();
    process_data();

    Worker w;
    w.do_work();

    return 0;
}