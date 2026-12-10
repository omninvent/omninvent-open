#include <string.h>
#include <unity.h>

#include "clock_core.h"

using namespace core;

void setUp() {}
void tearDown() {}

// 按 AHT20 的格式拼 7 个字节，带正确的 CRC
static void make_raw(uint8_t raw[7], float t, float rh) {
  uint32_t h = (uint32_t)(rh / 100.0f * 1048576.0f);
  uint32_t tt = (uint32_t)((t + 50.0f) / 200.0f * 1048576.0f);
  raw[0] = 0x1C;
  raw[1] = h >> 12;
  raw[2] = h >> 4;
  raw[3] = ((h & 0x0F) << 4) | ((tt >> 16) & 0x0F);
  raw[4] = tt >> 8;
  raw[5] = tt;
  raw[6] = aht20_crc8(raw, 6);
}

void test_crc8_known_value() {
  // Sensirion 系 CRC-8（0x31，初值 0xFF）的公开校验值：0xBE 0xEF -> 0x92
  const uint8_t d[] = {0xBE, 0xEF};
  TEST_ASSERT_EQUAL_HEX8(0x92, aht20_crc8(d, 2));
}

void test_aht20_decode_ok() {
  uint8_t raw[7];
  make_raw(raw, 23.5f, 45.0f);
  float t = 0, rh = 0;
  TEST_ASSERT_TRUE(aht20_decode(raw, &t, &rh) == ThResult::Ok);
  TEST_ASSERT_FLOAT_WITHIN(0.01f, 23.5f, t);
  TEST_ASSERT_FLOAT_WITHIN(0.01f, 45.0f, rh);
}

void test_aht20_rejects_bad_data() {
  uint8_t raw[7];
  float t, rh;
  make_raw(raw, 23.5f, 45.0f);
  raw[4] ^= 0x01;  // 线上翻了一位
  TEST_ASSERT_TRUE(aht20_decode(raw, &t, &rh) == ThResult::BadCrc);
  make_raw(raw, 23.5f, 45.0f);
  raw[0] |= 0x80;  // 还在测
  TEST_ASSERT_TRUE(aht20_decode(raw, &t, &rh) == ThResult::Busy);
  uint8_t ff[7];
  memset(ff, 0xFF, 7);  // 总线上没人时读到全 FF
  TEST_ASSERT_FALSE(aht20_decode(ff, &t, &rh) == ThResult::Ok);
  make_raw(raw, 80.0f, 45.0f);  // 桌上不会有 80 度
  TEST_ASSERT_TRUE(aht20_decode(raw, &t, &rh) == ThResult::OutOfRange);
}

void test_stats_zero_samples_fail_and_jump_fail() {
  ThStats s;
  TEST_ASSERT_FALSE(th_pass(s));  // 查了零次算失败
  th_add(s, ThResult::Ok, 23.0f, 40.0f);
  th_add(s, ThResult::Ok, 23.1f, 40.2f);
  TEST_ASSERT_TRUE(th_pass(s));
  th_add(s, ThResult::Ok, 30.0f, 40.2f);  // 一下跳 7 度
  TEST_ASSERT_FALSE(th_pass(s));
  ThStats s2;
  th_add(s2, ThResult::Ok, 23.0f, 40.0f);
  th_add_no_reply(s2);  // 300 次里只要有一次没回也不算过
  TEST_ASSERT_FALSE(th_pass(s2));
}

void test_civil_time_beijing() {
  // 2026-12-09 04:05:00 UTC = 北京时间 12:05，周三
  CivilTime c = civil_from_epoch(1796789100LL, 480);
  TEST_ASSERT_EQUAL(2026, c.year);
  TEST_ASSERT_EQUAL(12, c.month);
  TEST_ASSERT_EQUAL(9, c.day);
  TEST_ASSERT_EQUAL(12, c.hour);
  TEST_ASSERT_EQUAL(5, c.minute);
  TEST_ASSERT_EQUAL(3, c.weekday);
  char b[32];
  format_hhmm(c, b, sizeof b);
  TEST_ASSERT_EQUAL_STRING("12:05", b);
  format_date_zh(c, b, sizeof b);
  TEST_ASSERT_EQUAL_STRING("12月9日 周三", b);
  // 跨年：UTC 2024-12-31 20:00 = 北京 2025-01-01 04:00
  c = civil_from_epoch(1735675200LL, 480);
  TEST_ASSERT_EQUAL(2025, c.year);
  TEST_ASSERT_EQUAL(1, c.month);
  TEST_ASSERT_EQUAL(1, c.day);
  TEST_ASSERT_EQUAL(4, c.hour);
  // 闰日
  c = civil_from_epoch(1709164800LL, 0);  // 2024-02-29 00:00 UTC
  TEST_ASSERT_EQUAL(2, c.month);
  TEST_ASSERT_EQUAL(29, c.day);
  TEST_ASSERT_FALSE(time_is_synced(0));
  TEST_ASSERT_TRUE(time_is_synced(1796789100LL));
}

void test_backlight_by_hour() {
  TEST_ASSERT_EQUAL(255, backlight_level(12, 0));
  TEST_ASSERT_EQUAL(25, backlight_level(23, 0));
  TEST_ASSERT_EQUAL(25, backlight_level(3, 30));
  TEST_ASSERT_EQUAL(25, backlight_level(22, 0));
  int mid = backlight_level(21, 45);
  TEST_ASSERT_TRUE(mid > 25 && mid < 255);
  int morning = backlight_level(7, 15);
  TEST_ASSERT_TRUE(morning > 25 && morning < 255);
  TEST_ASSERT_EQUAL(255, backlight_level(7, 30));
}

void test_open_meteo_parse() {
  const char* js =
      "{\"latitude\":31.2,\"current_units\":{\"time\":\"iso8601\",\"temperature_2m\":\"°C\","
      "\"weather_code\":\"wmo code\"},\"current\":{\"time\":\"2026-12-09T12:00\",\"interval\":900,"
      "\"temperature_2m\": -3.4,\"weather_code\":61}}";
  float t = 0;
  int w = -1;
  TEST_ASSERT_TRUE(parse_open_meteo_current(js, &t, &w));
  TEST_ASSERT_FLOAT_WITHIN(0.001f, -3.4f, t);
  TEST_ASSERT_EQUAL(61, w);
  TEST_ASSERT_EQUAL_STRING("雨", weather_text(w));
  TEST_ASSERT_EQUAL_STRING("晴", weather_text(0));
  TEST_ASSERT_EQUAL_STRING("未知", weather_text(200));
  // 被截断的数据、缺字段的数据都不认
  TEST_ASSERT_FALSE(parse_open_meteo_current("{\"current\":{\"temperature_2m\":5", &t, &w));
  TEST_ASSERT_FALSE(parse_open_meteo_current("{\"current\":{\"temperature_2m\":5}}", &t, &w));
  TEST_ASSERT_FALSE(parse_open_meteo_current("{\"current\":{\"temperature_2m\":null,\"weather_code\":1}}", &t, &w));
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_crc8_known_value);
  RUN_TEST(test_aht20_decode_ok);
  RUN_TEST(test_aht20_rejects_bad_data);
  RUN_TEST(test_stats_zero_samples_fail_and_jump_fail);
  RUN_TEST(test_civil_time_beijing);
  RUN_TEST(test_backlight_by_hour);
  RUN_TEST(test_open_meteo_parse);
  return UNITY_END();
}
