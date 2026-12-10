#include <unity.h>
#include "portrait_core.h"

using namespace core;

void setUp() {}
void tearDown() {}

void test_lux_conversion() {
    TEST_ASSERT_FLOAT_WITHIN(0.001f, 0.0f, veml7700Lux(0));
    TEST_ASSERT_FLOAT_WITHIN(0.01f, 57.6f, veml7700Lux(1000));
    TEST_ASSERT_FLOAT_WITHIN(1.0f, 3774.8f, veml7700Lux(65535));
}

void test_dimmer_bright_room_is_full() {
    Dimmer d(defaultDimmer());
    TEST_ASSERT_EQUAL_INT(100, d.update(500.0f));
    TEST_ASSERT_TRUE(d.isOn());
}

void test_dimmer_dark_room_turns_off_and_has_hysteresis() {
    Dimmer d(defaultDimmer());
    TEST_ASSERT_EQUAL_INT(0, d.update(0.5f));   // dark -> off
    TEST_ASSERT_FALSE(d.isOn());
    TEST_ASSERT_EQUAL_INT(0, d.update(2.0f));   // between thresholds -> stays off
    int pct = d.update(5.0f);                   // lamp on -> back on, dim
    TEST_ASSERT_TRUE(d.isOn());
    TEST_ASSERT_TRUE(pct >= 25 && pct < 100);
    TEST_ASSERT_TRUE(d.update(2.0f) > 0);       // between thresholds -> stays on
}

void test_dimmer_gets_brighter_with_more_light() {
    Dimmer d(defaultDimmer());
    int a = d.update(5.0f), b = d.update(50.0f), c = d.update(150.0f);
    TEST_ASSERT_TRUE(a < b);
    TEST_ASSERT_TRUE(b < c);
}

void test_distance_plausible() {
    TEST_ASSERT_TRUE(distancePlausible(300));
    TEST_ASSERT_FALSE(distancePlausible(8190));  // VL53L0X "nothing seen"
    TEST_ASSERT_FALSE(distancePlausible(0));
}

void test_presence_needs_three_close_readings() {
    Presence p(defaultPresence());
    TEST_ASSERT_EQUAL_INT(IDLE, p.update(800, 0));
    TEST_ASSERT_EQUAL_INT(IDLE, p.update(800, 100));
    TEST_ASSERT_EQUAL_INT(IDLE, p.update(8190, 200)); // one far reading resets the run
    TEST_ASSERT_EQUAL_INT(IDLE, p.update(800, 300));
    TEST_ASSERT_EQUAL_INT(IDLE, p.update(800, 400));
    TEST_ASSERT_EQUAL_INT(WAKE, p.update(800, 500));
}

void test_presence_ignores_people_far_away() {
    Presence p(defaultPresence());
    for (uint32_t t = 0; t < 2000; t += 100) p.update(1800, t);
    TEST_ASSERT_EQUAL_INT(IDLE, p.state());
}

void test_presence_returns_to_idle_after_hold() {
    Presence p(defaultPresence());
    p.update(600, 0); p.update(600, 100); p.update(600, 200);
    TEST_ASSERT_EQUAL_INT(WAKE, p.state());
    TEST_ASSERT_EQUAL_INT(WAKE, p.update(8190, 5000));
    TEST_ASSERT_EQUAL_INT(IDLE, p.update(8190, 10300));
}

void test_comm_stats_zero_reads_is_fail() {
    CommStats s; commReset(s);
    TEST_ASSERT_FALSE(commPassed(s));
    for (int i = 0; i < 2000; i++) commRecord(s, true, true);
    TEST_ASSERT_TRUE(commPassed(s));
    commRecord(s, true, false);                  // one bad value out of 2001
    TEST_ASSERT_FALSE(commPassed(s));
    TEST_ASSERT_EQUAL_UINT32(1, s.wrongValue);
}

void test_missing_addresses() {
    const uint8_t expected[] = {0x10, 0x29};
    const uint8_t both[] = {0x10, 0x24, 0x29};
    const uint8_t one[] = {0x24, 0x29};
    TEST_ASSERT_EQUAL_INT(0, missingAddresses(both, 3, expected, 2));
    TEST_ASSERT_EQUAL_INT(1, missingAddresses(one, 2, expected, 2));
    TEST_ASSERT_EQUAL_INT(2, missingAddresses(nullptr, 0, expected, 2));
}

int main(int, char**) {
    UNITY_BEGIN();
    RUN_TEST(test_lux_conversion);
    RUN_TEST(test_dimmer_bright_room_is_full);
    RUN_TEST(test_dimmer_dark_room_turns_off_and_has_hysteresis);
    RUN_TEST(test_dimmer_gets_brighter_with_more_light);
    RUN_TEST(test_distance_plausible);
    RUN_TEST(test_presence_needs_three_close_readings);
    RUN_TEST(test_presence_ignores_people_far_away);
    RUN_TEST(test_presence_returns_to_idle_after_hold);
    RUN_TEST(test_comm_stats_zero_reads_is_fail);
    RUN_TEST(test_missing_addresses);
    return UNITY_END();
}
