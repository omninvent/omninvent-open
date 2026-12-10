#include <unity.h>
#include <cstring>

#include "clock_core.h"

using namespace core;

void setUp() {}
void tearDown() {}

void test_max_rain_chance_ignores_bad_values() {
  int v[] = {10, -1, 45, 120, 30};
  TEST_ASSERT_EQUAL_INT(45, maxRainChance(v, 5));
  int bad[] = {-5, 101};
  TEST_ASSERT_EQUAL_INT(-1, maxRainChance(bad, 2));
  TEST_ASSERT_EQUAL_INT(-1, maxRainChance(nullptr, 0));
}

void test_rain_glow_turns_on_and_off_with_gap() {
  RainGlow g;
  TEST_ASSERT_FALSE(g.update(40));  // below 50: stays off
  TEST_ASSERT_TRUE(g.update(55));   // reaches 50: on
  TEST_ASSERT_TRUE(g.update(35));   // between 30 and 50: stays on, no flicker
  TEST_ASSERT_TRUE(g.update(-1));   // no data: keeps state
  TEST_ASSERT_FALSE(g.update(20));  // below 30: off
  TEST_ASSERT_FALSE(g.update(45));  // between: stays off
}

void test_ring_never_exceeds_power_cap() {
  for (int p = -10; p <= 110; ++p) {
    Rgb c = rainColor(p);
    TEST_ASSERT_TRUE(c.r <= RING_CAP && c.g <= RING_CAP && c.b <= RING_CAP);
    TEST_ASSERT_EQUAL_UINT8(0, c.r);
    TEST_ASSERT_EQUAL_UINT8(0, c.g);
    // Step 4 budget for the ring is 72 mA.
    TEST_ASSERT_TRUE(ringCurrentMa(c) <= 72);
  }
  Rgb full = capColor({255, 255, 255});
  TEST_ASSERT_EQUAL_UINT8(RING_CAP, full.r);
  TEST_ASSERT_EQUAL_UINT8(RING_CAP, full.b);
}

void test_rain_color_gets_brighter_with_chance() {
  TEST_ASSERT_TRUE(rainColor(90).b > rainColor(50).b);
  TEST_ASSERT_EQUAL_UINT8(RING_CAP, rainColor(100).b);
}

void test_time_format_us_style() {
  char buf[12];
  TEST_ASSERT_TRUE(formatTime12(0, 5, buf, sizeof buf));
  TEST_ASSERT_EQUAL_STRING("12:05 AM", buf);
  TEST_ASSERT_TRUE(formatTime12(12, 0, buf, sizeof buf));
  TEST_ASSERT_EQUAL_STRING("12:00 PM", buf);
  TEST_ASSERT_TRUE(formatTime12(19, 7, buf, sizeof buf));
  TEST_ASSERT_EQUAL_STRING("7:07 PM", buf);
  TEST_ASSERT_FALSE(formatTime12(24, 0, buf, sizeof buf));
  TEST_ASSERT_EQUAL_STRING("--:--", buf);
}

void test_weather_icons() {
  TEST_ASSERT_TRUE(iconForWmo(0) == Icon::Clear);
  TEST_ASSERT_TRUE(iconForWmo(63) == Icon::Rain);
  TEST_ASSERT_TRUE(iconForWmo(81) == Icon::Rain);
  TEST_ASSERT_TRUE(iconForWmo(73) == Icon::Snow);
  TEST_ASSERT_TRUE(iconForWmo(95) == Icon::Storm);
  TEST_ASSERT_TRUE(iconForWmo(42) == Icon::Unknown);
}

void test_rain_pulse_breathes_every_4_seconds() {
  // Dimmest at the start of a breath, brightest at 2 s, back to dim at 4 s.
  const uint8_t dim = PULSE_MIN_PCT * 255 / 100;
  TEST_ASSERT_UINT8_WITHIN(1, dim, pulseLevel(0));
  TEST_ASSERT_EQUAL_UINT8(255, pulseLevel(2000));
  TEST_ASSERT_UINT8_WITHIN(1, dim, pulseLevel(4000));
  // Repeats: same level one period later, even far into the day.
  TEST_ASSERT_EQUAL_UINT8(pulseLevel(1234), pulseLevel(1234 + 4000u * 1000u));
  // Rises smoothly in the first half, falls in the second.
  for (uint32_t t = 0; t < 2000; t += 50) TEST_ASSERT_TRUE(pulseLevel(t + 50) >= pulseLevel(t));
  for (uint32_t t = 2000; t < 4000; t += 50) TEST_ASSERT_TRUE(pulseLevel(t + 50) <= pulseLevel(t));
}

void test_rain_pulse_stays_blue_lit_and_under_cap() {
  for (int p = 0; p <= 100; p += 10)
    for (uint32_t t = 0; t < RAIN_PULSE_MS; t += 25) {
      Rgb c = rainPulse(p, t);
      TEST_ASSERT_EQUAL_UINT8(0, c.r);
      TEST_ASSERT_EQUAL_UINT8(0, c.g);
      TEST_ASSERT_TRUE(c.b <= rainColor(p).b);  // never brighter than the steady glow
      TEST_ASSERT_TRUE(c.b > 0);                // never fully dark while raining
      TEST_ASSERT_TRUE(ringCurrentMa(c) <= 72);
    }
  TEST_ASSERT_EQUAL_UINT8(RING_CAP, rainPulse(100, 2000).b);
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_max_rain_chance_ignores_bad_values);
  RUN_TEST(test_rain_glow_turns_on_and_off_with_gap);
  RUN_TEST(test_ring_never_exceeds_power_cap);
  RUN_TEST(test_rain_color_gets_brighter_with_chance);
  RUN_TEST(test_time_format_us_style);
  RUN_TEST(test_weather_icons);
  RUN_TEST(test_rain_pulse_breathes_every_4_seconds);
  RUN_TEST(test_rain_pulse_stays_blue_lit_and_under_cap);
  return UNITY_END();
}
