#include "core.h"

#include <cmath>

namespace core {

float rms(const int16_t* samples, size_t n) {
  if (n == 0 || samples == nullptr) return 0.0f;
  double acc = 0.0;
  for (size_t i = 0; i < n; ++i) {
    double s = samples[i];
    acc += s * s;
  }
  return static_cast<float>(std::sqrt(acc / static_cast<double>(n)));
}

float toDbfs(float r, float floorDb) {
  if (r <= 0.0f) return floorDb;
  float db = 20.0f * std::log10(r / 32767.0f);
  return db < floorDb ? floorDb : db;
}

LevelFollower::LevelFollower(float attack, float release)
    : attack_(attack), release_(release), v_(0.0f) {}

float LevelFollower::update(float target) {
  if (target < 0.0f) target = 0.0f;
  if (target > 1.0f) target = 1.0f;
  float k = target > v_ ? attack_ : release_;
  v_ += (target - v_) * k;
  return v_;
}

float dbToLevel(float db, float floorDb, float ceilDb) {
  if (ceilDb <= floorDb) return 0.0f;
  if (db <= floorDb) return 0.0f;
  if (db >= ceilDb) return 1.0f;
  return (db - floorDb) / (ceilDb - floorDb);
}

void ringFrame(float level, uint8_t* out, size_t count, uint8_t maxB) {
  if (out == nullptr || count == 0) return;
  for (size_t i = 0; i < count; ++i) out[i] = 0;
  if (!(level > 0.0f)) return;  // 也挡住 NaN
  if (level > 1.0f) level = 1.0f;
  // 按“对称点亮的步数”算：第 0 步点第 0 颗，第 k 步点 k 和 count-k。
  const size_t steps = count / 2 + 1;  // 16 颗 -> 9 步
  float lit = level * static_cast<float>(steps);
  for (size_t k = 0; k < steps; ++k) {
    float f = lit - static_cast<float>(k);
    if (f <= 0.0f) break;
    if (f > 1.0f) f = 1.0f;
    uint8_t b = static_cast<uint8_t>(std::lround(f * maxB));
    out[k % count] = b;
    out[(count - k) % count] = b;
  }
}

Button::Button(uint32_t debounceMs, uint32_t longMs)
    : debounceMs_(debounceMs), longMs_(longMs) {}

ButtonEvent Button::update(uint32_t now, bool pressed) {
  if (pressed != raw_) {
    raw_ = pressed;
    rawSince_ = now;
  }
  if (raw_ != stable_ && (now - rawSince_) >= debounceMs_) {
    stable_ = raw_;
    if (stable_) {
      pressSince_ = rawSince_;
      longFired_ = false;
    } else {
      bool wasLong = longFired_;
      longFired_ = false;
      if (!wasLong) return ButtonEvent::Short;
    }
  }
  if (stable_ && !longFired_ && (now - pressSince_) >= longMs_) {
    longFired_ = true;
    return ButtonEvent::Long;
  }
  return ButtonEvent::None;
}

Face nextFace(Face cur, Event e) {
  // 网络事件优先，任何状态都能断网；静音时断网也保持静音。
  if (e == Event::NetLost) return cur == Face::Muted ? Face::Muted : Face::Offline;
  if (e == Event::ButtonLong) return cur == Face::Muted ? Face::Idle : Face::Muted;

  switch (cur) {
    case Face::Muted:
      if (e == Event::ButtonShort) return Face::Idle;
      return Face::Muted;  // 静音时不理唤醒词
    case Face::Offline:
      if (e == Event::NetBack) return Face::Idle;
      return Face::Offline;
    case Face::Idle:
      if (e == Event::WakeWord || e == Event::ButtonShort) return Face::Listening;
      return Face::Idle;
    case Face::Listening:
      if (e == Event::UserDone) return Face::Thinking;
      if (e == Event::Timeout) return Face::Idle;
      return Face::Listening;
    case Face::Thinking:
      if (e == Event::ReplyStart) return Face::Speaking;
      if (e == Event::Timeout) return Face::Idle;
      return Face::Thinking;
    case Face::Speaking:
      if (e == Event::ReplyEnd) return Face::Idle;
      // 说话时被唤醒：打断，转去听
      if (e == Event::WakeWord || e == Event::ButtonShort) return Face::Listening;
      return Face::Speaking;
  }
  return cur;
}

const char* faceName(Face f) {
  switch (f) {
    case Face::Idle: return "idle";
    case Face::Listening: return "listening";
    case Face::Thinking: return "thinking";
    case Face::Speaking: return "speaking";
    case Face::Muted: return "muted";
    case Face::Offline: return "offline";
  }
  return "?";
}

bool bcdValid(uint8_t bcd, uint8_t maxValue) {
  uint8_t hi = bcd >> 4, lo = bcd & 0x0F;
  if (hi > 9 || lo > 9) return false;
  return (hi * 10 + lo) <= maxValue;
}

uint8_t bcdToInt(uint8_t bcd) { return static_cast<uint8_t>((bcd >> 4) * 10 + (bcd & 0x0F)); }

bool accelLooksStill(int16_t x, int16_t y, int16_t z, float fs, float tol) {
  float k = fs / 32768.0f;
  float gx = x * k, gy = y * k, gz = z * k;
  float m = std::sqrt(gx * gx + gy * gy + gz * gz);
  return m > (1.0f - tol) && m < (1.0f + tol);
}

bool Tally::pass(float maxBadRatio) const {
  if (total == 0) return false;
  uint32_t bad = total - good;
  return static_cast<float>(bad) <= maxBadRatio * static_cast<float>(total);
}

uint32_t memPattern(uint32_t i, uint32_t seed) {
  uint32_t x = i * 2654435761u ^ seed;
  x ^= x >> 16;
  x *= 0x7feb352dU;
  x ^= x >> 15;
  return x;
}

}  // namespace core
