#include <unity.h>

#include "core.h"

using namespace core;

void setUp() {}
void tearDown() {}

void test_parse_lrc() {
  const char* lrc =
      "[ti:晴天]\n"
      "[00:12.30]故事的小黄花\n"
      "[00:05.00][01:05.5]副歌重复\n"
      "[00:20]从出生那年就飘着\r\n"
      "没有时间的行\n";
  auto lines = parseLrc(lrc);
  TEST_ASSERT_EQUAL(4, lines.size());
  TEST_ASSERT_EQUAL_UINT32(5000, lines[0].ms);
  TEST_ASSERT_EQUAL_STRING("副歌重复", lines[0].text.c_str());
  TEST_ASSERT_EQUAL_UINT32(12300, lines[1].ms);
  TEST_ASSERT_EQUAL_STRING("故事的小黄花", lines[1].text.c_str());
  TEST_ASSERT_EQUAL_UINT32(20000, lines[2].ms);
  TEST_ASSERT_EQUAL_STRING("从出生那年就飘着", lines[2].text.c_str());
  TEST_ASSERT_EQUAL_UINT32(65500, lines[3].ms);
}

void test_line_at() {
  auto lines = parseLrc("[00:01.00]a\n[00:03.00]b\n[00:06.00]c\n");
  TEST_ASSERT_EQUAL_INT(-1, lineAt(lines, 500));
  TEST_ASSERT_EQUAL_INT(0, lineAt(lines, 1000));
  TEST_ASSERT_EQUAL_INT(0, lineAt(lines, 2999));
  TEST_ASSERT_EQUAL_INT(1, lineAt(lines, 3000));
  TEST_ASSERT_EQUAL_INT(2, lineAt(lines, 999999));
  TEST_ASSERT_EQUAL_INT(-1, lineAt({}, 1000));
}

void test_play_clock() {
  PlayClock c;
  c.newTrack(1000);
  TEST_ASSERT_EQUAL_UINT32(2500, c.position(3500));
  c.pause(4000);
  TEST_ASSERT_EQUAL_UINT32(3000, c.position(9000));
  c.resume(10000);
  TEST_ASSERT_EQUAL_UINT32(3500, c.position(10500));
  c.sync(60000, 11000);  // 用户拖了进度条，手机发来新进度
  TEST_ASSERT_EQUAL_UINT32(61000, c.position(12000));
  // millis() 在 49 天后绕回 0，进度仍然连续
  PlayClock w;
  w.newTrack(0xFFFFFF00u);
  TEST_ASSERT_EQUAL_UINT32(0x200, w.position(0x100));
}

void test_brightness_capped() {
  const uint8_t cap = 63;  // 25%
  TEST_ASSERT_EQUAL_UINT8(0, brightnessFromLevel(0, cap));
  TEST_ASSERT_EQUAL_UINT8(cap, brightnessFromLevel(32767, cap));
  uint8_t mid = brightnessFromLevel(6000, cap);
  TEST_ASSERT_TRUE(mid > 0 && mid < cap);
  for (uint32_t l = 0; l < 40000; l += 97) TEST_ASSERT_TRUE(brightnessFromLevel(l, cap) <= cap);
  int16_t s[] = {-1000, 1000, -3000, 3000};
  TEST_ASSERT_EQUAL_UINT32(2000, averageLevel(s, 4));
  TEST_ASSERT_EQUAL_UINT32(0, averageLevel(s, 0));
  int16_t extreme[] = {-32768};
  TEST_ASSERT_EQUAL_UINT32(32768, averageLevel(extreme, 1));
}

void test_link_messages() {
  TEST_ASSERT_EQUAL_STRING("T|晴天 a|周杰伦", msgTrack("晴天|a", "周杰伦").c_str());
  TEST_ASSERT_EQUAL_STRING("P|12345|1", msgProgress(12345, true).c_str());
  TEST_ASSERT_TRUE(parseCmd("L|1\r\n") == Cmd::LightOn);
  TEST_ASSERT_TRUE(parseCmd("L|0") == Cmd::LightOff);
  TEST_ASSERT_TRUE(parseCmd("PONG\n") == Cmd::Pong);
  TEST_ASSERT_TRUE(parseCmd("乱码") == Cmd::None);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_parse_lrc);
  RUN_TEST(test_line_at);
  RUN_TEST(test_play_clock);
  RUN_TEST(test_brightness_capped);
  RUN_TEST(test_link_messages);
  return UNITY_END();
}
