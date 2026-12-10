// 脸（屏幕）上的表情和眨眼，只算“现在该画哪一帧”，不碰屏幕。
#pragma once
#include <cstdint>

namespace core {

enum Expression { CALM = 0, HAPPY, SURPRISED, SLEEPY, CURIOUS, EXPRESSION_COUNT };

const char* expression_name(Expression e);

// 眼睛睁开程度 0（闭）~ 100（全开），以及眼睛看向哪边（-100 右 ~ +100 左）
struct EyeFrame {
  Expression expr;
  uint8_t open;  // 0..100
  int8_t look;   // -100..100
};

class Face {
 public:
  static const uint32_t kBlinkMs = 150;        // 一次眨眼总时长（闭上再睁开）
  static const uint32_t kMinGapMs = 2500;      // 两次眨眼最短间隔
  static const uint32_t kMaxGapMs = 6000;      // 两次眨眼最长间隔
  static const uint32_t kSurpriseMs = 1200;    // 听到声音后“惊讶”保持多久
  static const uint32_t kSleepAfterMs = 60000; // 安静多久后犯困

  explicit Face(uint32_t seed = 1);

  void set(Expression e, uint32_t now_ms);        // 直接换表情
  void on_voice(float angle_deg, uint32_t now_ms); // 听到声音：先惊讶，眼睛看过去
  EyeFrame frame(uint32_t now_ms);                 // 算当前帧，内部推进状态
  Expression base() const { return base_; }

 private:
  uint32_t next_gap();
  uint32_t rng_;
  Expression base_ = CALM;
  uint32_t next_blink_ = 0, blink_start_ = 0;
  bool blinking_ = false;
  uint32_t surprise_until_ = 0, last_voice_ = 0;
  bool surprised_ = false;
  int8_t look_ = 0;
};

}  // namespace core
