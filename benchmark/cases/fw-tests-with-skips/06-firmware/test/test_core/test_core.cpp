#include <unity.h>
#include "core.h"

void setUp() {}
void tearDown() {}

void test_next_from_0() { TEST_ASSERT_EQUAL(1, next_level(0)); }
void test_next_wraps_to_dimmest() { TEST_ASSERT_EQUAL(0, next_level(3)); }
void test_brightness_dimmest() { TEST_ASSERT_EQUAL(45, brightness(0)); }
void test_brightness_brightest() { TEST_ASSERT_EQUAL(180, brightness(3)); }
void test_button_hold_time() { TEST_IGNORE_MESSAGE("The 20 ms button sampling runs on the board's clock (delay); the host has no such clock. Checked by hand at bring-up."); }

int main() { UNITY_BEGIN(); RUN_TEST(test_next_from_0); RUN_TEST(test_next_wraps_to_dimmest); RUN_TEST(test_brightness_dimmest); RUN_TEST(test_brightness_brightest); RUN_TEST(test_button_hold_time); return UNITY_END(); }
