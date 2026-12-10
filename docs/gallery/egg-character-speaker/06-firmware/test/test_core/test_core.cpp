#include <unity.h>

#include <cmath>
#include <cstdint>

#include "core.h"

using namespace core;

void setUp() {}
void tearDown() {}

static void test_rms_and_db() {
  int16_t silent[100] = {0};
  TEST_ASSERT_EQUAL_FLOAT(0.0f, rms(silent, 100));
  TEST_ASSERT_EQUAL_FLOAT(-60.0f, toDbfs(0.0f));
  TEST_ASSERT_EQUAL_FLOAT(0.0f, rms(silent, 0));

  int16_t square[100];
  for (int i = 0; i < 100; ++i) square[i] = (i % 2) ? 32767 : -32767;
  TEST_ASSERT_FLOAT_WITHIN(0.5f, 32767.0f, rms(square, 100));
  TEST_ASSERT_FLOAT_WITHIN(0.01f, 0.0f, toDbfs(rms(square, 100)));

  // 一半幅度约 -6 dB
  for (int i = 0; i < 100; ++i) square[i] = (i % 2) ? 16384 : -16384;
  TEST_ASSERT_FLOAT_WITHIN(0.1f, -6.02f, toDbfs(rms(square, 100)));
}

static void test_db_to_level_clamps() {
  TEST_ASSERT_EQUAL_FLOAT(0.0f, dbToLevel(-70.0f));
  TEST_ASSERT_EQUAL_FLOAT(1.0f, dbToLevel(0.0f));
  TEST_ASSERT_FLOAT_WITHIN(1e-4f, 0.5f, dbToLevel(-30.0f));
  TEST_ASSERT_EQUAL_FLOAT(0.0f, dbToLevel(-30.0f, -10.0f, -50.0f));  // 上下限给反了
}

static void test_follower_fast_up_slow_down() {
  LevelFollower f(0.6f, 0.08f);
  float up = f.update(1.0f);
  TEST_ASSERT_FLOAT_WITHIN(1e-4f, 0.6f, up);
  for (int i = 0; i < 20; ++i) f.update(1.0f);
  TEST_ASSERT_TRUE(f.value() > 0.99f);
  float down = f.update(0.0f);
  TEST_ASSERT_TRUE(down > 0.9f);  // 落得慢，灯不会一下全灭
  TEST_ASSERT_TRUE(f.update(5.0f) <= 1.0f);  // 超范围输入被夹住
}

static void test_ring_frame_symmetry_and_cap() {
  uint8_t px[16];
  ringFrame(0.0f, px, 16);
  for (int i = 0; i < 16; ++i) TEST_ASSERT_EQUAL_UINT8(0, px[i]);

  ringFrame(1.0f, px, 16, 77);
  for (int i = 0; i < 16; ++i) TEST_ASSERT_EQUAL_UINT8(77, px[i]);  // 全亮也不超过三成

  ringFrame(0.5f, px, 16, 77);
  for (int k = 1; k < 8; ++k) TEST_ASSERT_EQUAL_UINT8(px[k], px[16 - k]);  // 左右对称
  TEST_ASSERT_EQUAL_UINT8(77, px[0]);
  TEST_ASSERT_EQUAL_UINT8(0, px[8]);  // 一半音量点不到对面

  ringFrame(NAN, px, 16);
  for (int i = 0; i < 16; ++i) TEST_ASSERT_EQUAL_UINT8(0, px[i]);
}

static void test_button_debounce_short_long() {
  Button b(30, 800);
  // 10ms 的抖动不算
  TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(0, true));
  TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(10, false));
  TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(100, false));
  TEST_ASSERT_FALSE(b.isPressed());
  // 短按 200ms
  b.update(1000, true);
  b.update(1040, true);
  TEST_ASSERT_TRUE(b.isPressed());
  b.update(1200, false);
  TEST_ASSERT_EQUAL(ButtonEvent::Short, b.update(1240, false));
  // 长按：按住到 800ms 就触发，松开不再报短按
  b.update(2000, true);
  b.update(2040, true);
  TEST_ASSERT_EQUAL(ButtonEvent::Long, b.update(2810, true));
  TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(3000, true));
  b.update(3100, false);
  TEST_ASSERT_EQUAL(ButtonEvent::None, b.update(3200, false));
}

static void test_face_flow() {
  Face f = Face::Idle;
  f = nextFace(f, Event::WakeWord);
  TEST_ASSERT_EQUAL(Face::Listening, f);
  f = nextFace(f, Event::UserDone);
  TEST_ASSERT_EQUAL(Face::Thinking, f);
  f = nextFace(f, Event::ReplyStart);
  TEST_ASSERT_EQUAL(Face::Speaking, f);
  TEST_ASSERT_EQUAL(Face::Listening, nextFace(f, Event::WakeWord));  // 可以打断
  f = nextFace(f, Event::ReplyEnd);
  TEST_ASSERT_EQUAL(Face::Idle, f);

  // 静音时不理唤醒词，长按或短按解除
  f = nextFace(Face::Idle, Event::ButtonLong);
  TEST_ASSERT_EQUAL(Face::Muted, f);
  TEST_ASSERT_EQUAL(Face::Muted, nextFace(f, Event::WakeWord));
  TEST_ASSERT_EQUAL(Face::Muted, nextFace(f, Event::NetLost));
  TEST_ASSERT_EQUAL(Face::Idle, nextFace(f, Event::ButtonShort));

  // 断网
  f = nextFace(Face::Speaking, Event::NetLost);
  TEST_ASSERT_EQUAL(Face::Offline, f);
  TEST_ASSERT_EQUAL(Face::Offline, nextFace(f, Event::WakeWord));
  TEST_ASSERT_EQUAL(Face::Idle, nextFace(f, Event::NetBack));
  TEST_ASSERT_EQUAL_STRING("speaking", faceName(Face::Speaking));
}

static void test_bcd_and_accel_plausibility() {
  TEST_ASSERT_TRUE(bcdValid(0x59, 59));
  TEST_ASSERT_FALSE(bcdValid(0x60, 59));
  TEST_ASSERT_FALSE(bcdValid(0x1A, 59));
  TEST_ASSERT_FALSE(bcdValid(0xFF, 59));  // 总线没人应答时常读到 0xFF
  TEST_ASSERT_EQUAL_UINT8(42, bcdToInt(0x42));

  // ±2g 量程下 1g = 16384
  TEST_ASSERT_TRUE(accelLooksStill(0, 0, 16384));
  TEST_ASSERT_TRUE(accelLooksStill(9459, 9459, 9459));  // 斜着放也是 1g
  TEST_ASSERT_FALSE(accelLooksStill(0, 0, 0));          // 全 0 是坏数据
  TEST_ASSERT_FALSE(accelLooksStill(-1, -1, -1));       // 0xFFFF 也是坏数据
  TEST_ASSERT_FALSE(accelLooksStill(32767, 32767, 32767));
}

static void test_tally_zero_items_fails() {
  Tally t;
  TEST_ASSERT_FALSE(t.pass());  // 查了零项算失败
  for (int i = 0; i < 2000; ++i) t.add(true);
  TEST_ASSERT_TRUE(t.pass());
  t.add(false);
  TEST_ASSERT_FALSE(t.pass(0.0f));  // 2001 次里坏 1 次，严格模式就算失败
  TEST_ASSERT_TRUE(t.pass(0.001f));
  TEST_ASSERT_NOT_EQUAL(memPattern(1, 7), memPattern(2, 7));
  TEST_ASSERT_NOT_EQUAL(memPattern(1, 7), memPattern(1, 8));
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_rms_and_db);
  RUN_TEST(test_db_to_level_clamps);
  RUN_TEST(test_follower_fast_up_slow_down);
  RUN_TEST(test_ring_frame_symmetry_and_cap);
  RUN_TEST(test_button_debounce_short_long);
  RUN_TEST(test_face_flow);
  RUN_TEST(test_bcd_and_accel_plausibility);
  RUN_TEST(test_tally_zero_items_fails);
  return UNITY_END();
}
