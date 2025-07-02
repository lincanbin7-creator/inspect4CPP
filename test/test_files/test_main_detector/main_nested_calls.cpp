int setup() {
    return 42;
}

int run(int x) {
    return x + 1;
}

int main(int argc, char* argv[]) {
    int val = run(setup());
    return val;
}