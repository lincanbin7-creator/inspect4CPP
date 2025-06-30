#include <string>
#include <iostream>

class Animal {
public:
    void speak() const {
        std::cout << "Animal sound" << std::endl;
    }
};

class Dog {
public:
    void speak() const {
        std::cout << "Woof!" << std::endl;
    }

    void fetch() const {
        std::cout << "Fetching..." << std::endl;
    }
};

class Cat {
public:
    void speak() const {
        std::cout << "Meow!" << std::endl;
    }
};

void printAnimalName(const std::string& name) {
    std::cout << "Animal name: " << name << std::endl;
}

int main() {
    Dog d;
    d.speak();
    d.fetch();

    Cat c;
    c.speak();

    printAnimalName("Buddy");

    return 0;
}