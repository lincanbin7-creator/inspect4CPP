// multiple_callers.cpp
void common() {}

void a() {
    common();
}

void b() {
    common();
}

int main() {
    a();
    b();
}