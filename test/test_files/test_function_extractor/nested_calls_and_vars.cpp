// nested_calls_and_vars.cpp
#include <cstdio>

int compute(int x) {
    int y = helper(x);
    return y;
}

int helper(int value) {
    return value * 2;
}

void process() {
    int result = compute(10);
    log(result);
}

void log(int value) {
    printf("Result is %d\n", value);
}