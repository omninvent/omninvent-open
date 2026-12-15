#include <unity.h>
#include "core.h"

void setUp() {}
void tearDown() {}

void test_next_from_0() { TEST_ASSERT_EQUAL(1, next_level(0)); }
void test_next_wraps_to_dimmest() { TEST_ASSERT_EQUAL(0, next_level(3)); }
void test_brightness_dimmest() { TEST_ASSERT_EQUAL(45, brightness(0)); }
void test_brightness_brightest() { TEST_ASSERT_EQUAL(180, brightness(3)); }
void test_next_from_1() { TEST_ASSERT_EQUAL(2, next_level(1)); }
void test_next_from_2() { TEST_ASSERT_EQUAL(3, next_level(2)); }
void test_brightness_level_1() { TEST_ASSERT_EQUAL(90, brightness(1)); }
void test_brightness_level_2() { TEST_ASSERT_EQUAL(135, brightness(2)); }
void test_brightness_never_off() { for (int i = 0; i < 4; i++) TEST_ASSERT_TRUE(brightness(i) > 0); }
void test_brightness_fits_a_byte() { for (int i = 0; i < 4; i++) TEST_ASSERT_TRUE(brightness(i) <= 255); }
void test_brightness_rises_with_level() { for (int i = 0; i < 3; i++) TEST_ASSERT_TRUE(brightness(i + 1) > brightness(i)); }
void test_four_presses_come_back() { TEST_ASSERT_EQUAL(2, next_level(next_level(next_level(next_level(2))))); }

int main() { UNITY_BEGIN(); RUN_TEST(test_next_from_0); RUN_TEST(test_next_wraps_to_dimmest); RUN_TEST(test_brightness_dimmest); RUN_TEST(test_brightness_brightest); RUN_TEST(test_next_from_1); RUN_TEST(test_next_from_2); RUN_TEST(test_brightness_level_1); RUN_TEST(test_brightness_level_2); RUN_TEST(test_brightness_never_off); RUN_TEST(test_brightness_fits_a_byte); RUN_TEST(test_brightness_rises_with_level); RUN_TEST(test_four_presses_come_back); return UNITY_END(); }
