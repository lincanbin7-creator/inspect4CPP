#include "unity.h"

void setUp(void) {}
void tearDown(void) {}

void test_unity_example(void) {
    TEST_ASSERT_EQUAL(1, 1);
}

int main(void) {
    UNITY_BEGIN();
    RUN_TEST(test_unity_example);
    return UNITY_END();
}
