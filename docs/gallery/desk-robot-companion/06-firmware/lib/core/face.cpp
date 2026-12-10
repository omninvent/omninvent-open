#include "face.h"

namespace core {

const char* expression_name(Expression e) {
  switch (e) {
    case CALM: return "calm";
    case HAPPY: return "happy";
    case SURPRISED: return "surprised";
    case SLEEPY: return "sleepy";
    case CURIOUS: return "curious";
    default: return "?";
  }
}

Face::Face(uint32_t seed) : rng_(seed ? seed : 1) { next_blink_ = next_gap(); }

uint32_t Face::next_gap() {
  rng_ = rng_ * 1664525u + 1013904223u;
  return kMinGapMs + (rng_ >> 8) % (kMaxGapMs - kMinGapMs + 1);
}

void Face::set(Expression e, uint32_t now_ms) {
  base_ = e;
  last_voice_ = now_ms;
  surprised_ = false;
}

void Face::on_voice(float angle_deg, uint32_t now_ms) {
  surprised_ = true;
  surprise_until_ = now_ms + kSurpriseMs;
  last_voice_ = now_ms;
  if (base_ == SLEEPY) base_ = CALM;  // 被叫醒
  float l = angle_deg / 60.f * 100.f;
  if (l > 100) l = 100;
  if (l < -100) l = -100;
  look_ = (int8_t)l;
}

EyeFrame Face::frame(uint32_t now_ms) {
  if (surprised_ && (int32_t)(now_ms - surprise_until_) >= 0) {
    surprised_ = false;
    base_ = CURIOUS;  // 惊讶完了变好奇
  }
  if (!surprised_ && base_ != SLEEPY && now_ms - last_voice_ >= kSleepAfterMs) base_ = SLEEPY;
  if (base_ == SLEEPY) look_ = 0;

  // 眨眼：惊讶时不眨
  if (!blinking_ && !surprised_ && (int32_t)(now_ms - next_blink_) >= 0) {
    blinking_ = true;
    blink_start_ = now_ms;
  }
  uint8_t open = (base_ == SLEEPY) ? 35 : 100;
  if (surprised_) open = 100;
  if (blinking_) {
    uint32_t t = now_ms - blink_start_;
    if (t >= kBlinkMs) {
      blinking_ = false;
      next_blink_ = now_ms + next_gap();
    } else {
      uint32_t half = kBlinkMs / 2;
      uint32_t k = t < half ? (half - t) : (t - half);  // 先变小再变大
      open = (uint8_t)(open * k / half);
    }
  }
  EyeFrame f;
  f.expr = surprised_ ? SURPRISED : base_;
  f.open = open;
  f.look = look_;
  return f;
}

}  // namespace core
