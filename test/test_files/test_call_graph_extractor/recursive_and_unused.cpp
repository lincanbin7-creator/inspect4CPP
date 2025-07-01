// recursive_and_unused.cpp
void recurse() {
    recurse();
}

void unused() {}

int main() {
    recurse();
    return 0;
}