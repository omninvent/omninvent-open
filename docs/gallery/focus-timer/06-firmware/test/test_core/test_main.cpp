#include <unity.h>
#include "timer_core.h"

using namespace core;

void setUp() {}
void tearDown() {}

// 顺时针走一整格（4 次变化）：00->01->11->10->00
static int turnCw(QuadDecoder& q) {
  int d = 0;
  d += q.update(0, 1); d += q.update(1, 1); d += q.update(1, 0); d += q.update(0, 0);
  return d;
}
static int turnCcw(QuadDecoder& q) {
  int d = 0;
  d += q.update(1, 0); d += q.update(1, 1); d += q.update(0, 1); d += q.update(0, 0);
  return d;
}

void test_decoder_direction_and_count() {
  QuadDecoder q(4);
  q.reset(0, 0);
  TEST_ASSERT_EQUAL(1, turnCw(q));
  TEST_ASSERT_EQUAL(1, turnCw(q));
  TEST_ASSERT_EQUAL(-1, turnCcw(q));
  TEST_ASSERT_EQUAL_UINT32(12, q.valid());
  TEST_ASSERT_EQUAL_UINT32(0, q.invalid());
}

void test_decoder_counts_skipped_steps() {
  QuadDecoder q(4);
  q.reset(0, 0);
  TEST_ASSERT_EQUAL(0, q.update(1, 1));  // A、B 同时变
  TEST_ASSERT_EQUAL_UINT32(1, q.invalid());
  TEST_ASSERT_EQUAL(0, q.update(1, 1));  // 没变化不计
  TEST_ASSERT_EQUAL_UINT32(0, q.valid());
}

void test_debouncer_ignores_bounce() {
  Debouncer d(20);
  uint32_t t = 0;
  int presses = 0;
  // 抖动 5 下，然后稳定按住 30 毫秒
  for (int i = 0; i < 5; i++) { presses += d.update(i % 2 == 0, t); t += 2; }
  for (int i = 0; i < 30; i++) { presses += d.update(true, t); t += 1; }
  TEST_ASSERT_EQUAL(1, presses);
  TEST_ASSERT_TRUE(d.pressed());
  TEST_ASSERT_TRUE(d.rawEdges() >= 5);
}

void test_minutes_clamped_1_to_99() {
  FocusTimer f;
  f.rotate(-100, 0);
  TEST_ASSERT_EQUAL(1, f.setMinutes());
  f.rotate(500, 0);
  TEST_ASSERT_EQUAL(99, f.setMinutes());
}

void test_run_ring_and_beep() {
  FocusTimer f;
  f.rotate(-100, 0);
  f.rotate(11, 0);                 // 12 分钟：每分钟灭一颗
  TEST_ASSERT_EQUAL(12, f.setMinutes());
  f.press(1000);                   // 开始
  TEST_ASSERT_TRUE(f.state() == State::Running);
  TEST_ASSERT_EQUAL(12, f.ringLit(1000));
  TEST_ASSERT_EQUAL(12, f.displayMinutes(1000));
  uint32_t t = 1000 + 60000UL;     // 过 1 分钟
  TEST_ASSERT_EQUAL(11, f.ringLit(t));
  TEST_ASSERT_EQUAL(11, f.displayMinutes(t));
  TEST_ASSERT_EQUAL(1, f.displayMinutes(1000 + 12 * 60000UL - 1));  // 只剩 1 毫秒也显示 1
  TEST_ASSERT_EQUAL(1, f.ringLit(1000 + 12 * 60000UL - 1));
  f.tick(1000 + 12 * 60000UL);
  TEST_ASSERT_TRUE(f.state() == State::Done);
  TEST_ASSERT_EQUAL(0, f.ringLit(1000 + 12 * 60000UL));
  TEST_ASSERT_TRUE(f.takeBeep());
  TEST_ASSERT_FALSE(f.takeBeep());  // 只响一次
}

void test_pause_keeps_remaining() {
  FocusTimer f;
  f.rotate(-100, 0);  // 1 分钟
  f.press(0);
  f.press(20000);     // 走了 20 秒后暂停
  TEST_ASSERT_TRUE(f.state() == State::Paused);
  TEST_ASSERT_EQUAL_UINT32(40000, f.remainingMs(500000));  // 暂停多久都不变
  f.press(500000);    // 继续
  TEST_ASSERT_EQUAL_UINT32(30000, f.remainingMs(510000));
  f.rotate(3, 510000);  // 计时中转旋钮不改时间
  TEST_ASSERT_TRUE(f.state() == State::Running);
  TEST_ASSERT_EQUAL(1, f.setMinutes());
}

void test_millis_wraparound() {
  FocusTimer f;
  f.rotate(-100, 0);
  uint32_t start = 0xFFFFFFFFUL - 10000UL;  // 计数器快绕回时开始
  f.press(start);
  TEST_ASSERT_EQUAL_UINT32(30000, f.remainingMs(start + 30000UL));  // 绕回以后
  f.tick(start + 60000UL);
  TEST_ASSERT_TRUE(f.state() == State::Done);
}

void test_screen_sleep() {
  FocusTimer f;
  f.rotate(1, 0);
  TEST_ASSERT_TRUE(f.screenOn(kScreenSleepMs - 1));
  TEST_ASSERT_FALSE(f.screenOn(kScreenSleepMs));
  f.press(kScreenSleepMs);  // 开始计时
  TEST_ASSERT_TRUE(f.screenOn(kScreenSleepMs * 3));  // 计时中一直亮
}

void test_brightness_cap() {
  TEST_ASSERT_EQUAL_UINT8(40, clampBrightness(255));
  TEST_ASSERT_EQUAL_UINT8(0, clampBrightness(-5));
  TEST_ASSERT_EQUAL_UINT8(20, clampBrightness(20));
}

void test_sample_stats_and_pin_table() {
  uint8_t s[6] = {1, 1, 0, 0, 1, 1};
  SampleStats st = analyzeSamples(s, 6);
  TEST_ASSERT_EQUAL(2, (int)st.lows);
  TEST_ASSERT_EQUAL(2, (int)st.changes);
  int good[9] = {0, 1, 3, 4, 5, 6, 7, 20, 21};
  TEST_ASSERT_EQUAL(0, checkPinTable(good, 9));
  int bad[3] = {9, 4, 4};  // 9 是启动脚；4 重复
  TEST_ASSERT_EQUAL(2, checkPinTable(bad, 3));
}

void test_encoder_turn_check() {
  TEST_ASSERT_TRUE(encoderTurnOk(10, 10, 40, 0, 50));
  TEST_ASSERT_TRUE(encoderTurnOk(-10, 10, 40, 2, 50));   // 2/42 ≈ 4.8%
  TEST_ASSERT_FALSE(encoderTurnOk(10, 10, 40, 3, 50));   // 3/43 ≈ 7%
  TEST_ASSERT_FALSE(encoderTurnOk(9, 10, 36, 0, 50));    // 格数不够
  TEST_ASSERT_FALSE(encoderTurnOk(10, 10, 0, 0, 50));    // 查了零次算失败
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_decoder_direction_and_count);
  RUN_TEST(test_decoder_counts_skipped_steps);
  RUN_TEST(test_debouncer_ignores_bounce);
  RUN_TEST(test_minutes_clamped_1_to_99);
  RUN_TEST(test_run_ring_and_beep);
  RUN_TEST(test_pause_keeps_remaining);
  RUN_TEST(test_millis_wraparound);
  RUN_TEST(test_screen_sleep);
  RUN_TEST(test_brightness_cap);
  RUN_TEST(test_sample_stats_and_pin_table);
  RUN_TEST(test_encoder_turn_check);
  return UNITY_END();
}
