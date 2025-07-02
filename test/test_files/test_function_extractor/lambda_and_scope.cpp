// lambda_and_scope.cpp

void lambda_test() {
    auto square = [](int x) { return x * x; };
    int val = square(5);
}