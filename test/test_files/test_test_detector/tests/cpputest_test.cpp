#include "CppUTest/TestHarness.h"

TEST_GROUP(MyGroup) {
};

TEST(MyGroup, FirstTest) {
    CHECK_EQUAL(1, 1);
}
