#include <unity.h>

#include <cmath>
#include <vector>

#include "audio.h"
#include "face.h"
#include "motion.h"
#include "pincheck.h"

using namespace core;

void setUp() {}
void tearDown() {}

// ---------- 声音 ----------
static void make_noise(std::vector<int32_t>& v, uint32_t seed, int amp) {
  for (auto& s : v) {
    seed = seed * 1103515245u + 12345u;
    s = (int32_t)((seed >> 8) % (2 * amp + 1)) - amp;
  }
}

void test_deinterleave_takes_high_24_bits() {
  int32_t raw[4] = {0x12345600, (int32_t)0xFFFFFF00, 0x00000100, (int32_t)0x80000000};
  int32_t l[2], r[2];
  deinterleave(raw, 2, l, r);
  TEST_ASSERT_EQUAL_INT32(0x123456, l[0]);
  TEST_ASSERT_EQUAL_INT32(-1, r[0]);
  TEST_ASSERT_EQUAL_INT32(1, l[1]);
  TEST_ASSERT_EQUAL_INT32(-(1 << 23), r[1]);
}

void test_mic_check_rejects_bad_data() {
  std::vector<int32_t> z(4096, 0);
  TEST_ASSERT_FALSE(check_mic(z.data(), z.size()).ok);          // 全 0
  std::vector<int32_t> m1(4096, -1);
  TEST_ASSERT_FALSE(check_mic(m1.data(), m1.size()).ok);        // 全 -1
  std::vector<int32_t> few(100);
  make_noise(few, 3, 500);
  TEST_ASSERT_FALSE(check_mic(few.data(), few.size()).ok);      // 样本太少
  std::vector<int32_t> clip(4096);
  make_noise(clip, 5, 500);
  for (size_t i = 0; i < 200; ++i) clip[i * 20] = (1 << 23) - 1;
  TEST_ASSERT_FALSE(check_mic(clip.data(), clip.size()).ok);    // 削顶
  std::vector<int32_t> stuck(4096);
  make_noise(stuck, 7, 500);
  for (size_t i = 1000; i < 3000; ++i) stuck[i] = 42;
  TEST_ASSERT_FALSE(check_mic(stuck.data(), stuck.size()).ok);  // 卡住不变
}

void test_mic_check_accepts_room_noise() {
  std::vector<int32_t> v(4096);
  make_noise(v, 11, 800);
  MicHealth h = check_mic(v.data(), v.size());
  TEST_ASSERT_TRUE_MESSAGE(h.ok, h.why.c_str());
  TEST_ASSERT_EQUAL_UINT32(4096, h.samples);
}

// 用带宽噪声模拟说话，右路比左路晚 lag 个样本 → 声音在左边
static void direction_case(int lag, bool expect_left) {
  const size_t n = 2048;
  std::vector<int32_t> src(n + 32), l(n), r(n);
  make_noise(src, 99, 200000);
  // 简单低通，像人声一点
  for (size_t i = 1; i < src.size(); ++i) src[i] = (src[i] + src[i - 1]) / 2;
  for (size_t i = 0; i < n; ++i) {
    l[i] = src[i + 16];
    r[i] = src[i + 16 - lag];
  }
  DirectionResult d = estimate_direction(l.data(), r.data(), n, 48000, 0.058, 100);
  TEST_ASSERT_TRUE(d.valid);
  TEST_ASSERT_FLOAT_WITHIN(0.6, (float)lag, (float)d.lag_samples);
  if (lag == 0) TEST_ASSERT_FLOAT_WITHIN(8.0, 0.0, (float)d.angle_deg);
  else if (expect_left) TEST_ASSERT_TRUE(d.angle_deg > 15);
  else TEST_ASSERT_TRUE(d.angle_deg < -15);
}

void test_direction_left_right_front() {
  direction_case(4, true);    // 左边
  direction_case(-4, false);  // 右边
  direction_case(0, false);   // 正前方
}

void test_direction_ignores_silence() {
  std::vector<int32_t> l(2048), r(2048);
  make_noise(l, 1, 20);
  make_noise(r, 2, 20);
  TEST_ASSERT_FALSE(estimate_direction(l.data(), r.data(), 2048, 48000, 0.058, 1000).valid);
}

void test_voice_gate_hysteresis() {
  VoiceGate g(1000, 500, 3);
  TEST_ASSERT_FALSE(g.update(2000));
  TEST_ASSERT_FALSE(g.update(2000));
  TEST_ASSERT_TRUE(g.update(2000));   // 连续 3 次才算
  TEST_ASSERT_TRUE(g.update(700));    // 在两个门限之间，保持
  TEST_ASSERT_TRUE(g.update(100));
  TEST_ASSERT_TRUE(g.update(100));
  TEST_ASSERT_FALSE(g.update(100));
}

// ---------- 舵机 ----------
void test_servo_pulse_and_limits() {
  TEST_ASSERT_EQUAL_UINT32(500, angle_to_pulse_us(0));
  TEST_ASSERT_EQUAL_UINT32(1450, angle_to_pulse_us(90));
  TEST_ASSERT_EQUAL_UINT32(2400, angle_to_pulse_us(180));
  TEST_ASSERT_EQUAL_UINT32(2400, angle_to_pulse_us(250));
  // 1450us / 20000us * 16383 ≈ 1188
  TEST_ASSERT_EQUAL_UINT32(1188, pulse_to_duty(1450, 14));
  // 限位要和外壳一致：转头 45~135°，点头 80~100°
  TEST_ASSERT_EQUAL_FLOAT(80.f, clamp_angle(TILT, 10.f));
  TEST_ASSERT_EQUAL_FLOAT(100.f, clamp_angle(TILT, 170.f));
  TEST_ASSERT_EQUAL_FLOAT(45.f, clamp_angle(PAN, 0.f));
  TEST_ASSERT_EQUAL_FLOAT(135.f, clamp_angle(PAN, 180.f));
  TEST_ASSERT_EQUAL_FLOAT(135.f, pan_target_from_sound(120.f, 60.f));
  TEST_ASSERT_EQUAL_FLOAT(60.f, pan_target_from_sound(90.f, -30.f));
}

void test_planner_never_more_than_two_moving() {
  MotionPlanner p;
  p.start(0);
  int max_moving = 0;
  uint32_t t = 0;
  for (; t <= 3000; t += 10) {
    p.update(t);
    if (p.moving_count() > max_moving) max_moving = p.moving_count();
  }
  TEST_ASSERT_EQUAL_INT(2, max_moving);
  // 开机结束后都松开了
  TEST_ASSERT_EQUAL_INT(0, p.enabled_count());
  // 一次要求 4 个都动
  p.request(PAN, 130);
  p.request(TILT, 100);
  p.request(FIN_L, 130);
  p.request(FIN_R, 50);
  max_moving = 0;
  for (; t <= 8000; t += 10) {
    p.update(t);
    if (p.moving_count() > max_moving) max_moving = p.moving_count();
  }
  TEST_ASSERT_EQUAL_INT(2, max_moving);
  TEST_ASSERT_EQUAL_FLOAT(130.f, p.position(PAN));
  TEST_ASSERT_EQUAL_FLOAT(100.f, p.position(TILT));
  TEST_ASSERT_EQUAL_FLOAT(130.f, p.position(FIN_L));
  TEST_ASSERT_EQUAL_FLOAT(50.f, p.position(FIN_R));
  TEST_ASSERT_EQUAL_INT(0, p.enabled_count());
}

void test_planner_boot_staggered() {
  MotionPlanner p;
  p.start(1000);
  p.update(1000);
  TEST_ASSERT_TRUE(p.enabled(PAN));
  TEST_ASSERT_FALSE(p.enabled(TILT));
  p.update(1299);
  TEST_ASSERT_FALSE(p.enabled(TILT));
  p.update(1300);
  TEST_ASSERT_TRUE(p.enabled(TILT));
  p.update(1600);  // 已有 2 个在动，第 3 个要等
  TEST_ASSERT_FALSE(p.enabled(FIN_L));
}

// ---------- 表情 ----------
void test_face_blinks_and_reacts() {
  Face f(7);
  bool saw_closed = false;
  for (uint32_t t = 0; t < 7000; t += 5) {
    EyeFrame e = f.frame(t);
    if (e.open < 20) saw_closed = true;
  }
  TEST_ASSERT_TRUE(saw_closed);  // 7 秒内一定眨过眼
  f.on_voice(45.f, 7000);
  EyeFrame e = f.frame(7001);
  TEST_ASSERT_EQUAL_INT(SURPRISED, e.expr);
  TEST_ASSERT_EQUAL_INT(75, e.look);
  e = f.frame(7000 + Face::kSurpriseMs + 1);
  TEST_ASSERT_EQUAL_INT(CURIOUS, e.expr);
  e = f.frame(7000 + Face::kSleepAfterMs + 10);
  TEST_ASSERT_EQUAL_INT(SLEEPY, e.expr);
}

// ---------- 引脚表 ----------
void test_pin_check() {
  PinEntry good[] = {{"PAN_PWM", 16, true}, {"I2S_DATA", 35, false}, {"LCD_BL", 4, true}};
  PinReport r = check_pins(good, 3);
  TEST_ASSERT_EQUAL_UINT32(3, r.checked);
  TEST_ASSERT_EQUAL_UINT32(0, r.problems);
  PinEntry bad[] = {{"A", 35, true}, {"B", 16, true}, {"C", 16, true}, {"D", 7, true}, {"E", 2, true}};
  r = check_pins(bad, 5);
  TEST_ASSERT_EQUAL_UINT32(4, r.problems);
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_deinterleave_takes_high_24_bits);
  RUN_TEST(test_mic_check_rejects_bad_data);
  RUN_TEST(test_mic_check_accepts_room_noise);
  RUN_TEST(test_direction_left_right_front);
  RUN_TEST(test_direction_ignores_silence);
  RUN_TEST(test_voice_gate_hysteresis);
  RUN_TEST(test_servo_pulse_and_limits);
  RUN_TEST(test_planner_never_more_than_two_moving);
  RUN_TEST(test_planner_boot_staggered);
  RUN_TEST(test_face_blinks_and_reacts);
  RUN_TEST(test_pin_check);
  return UNITY_END();
}
