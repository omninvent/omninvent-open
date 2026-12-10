#include "timer_core.h"

namespace core {

// ---------- 旋钮 ----------
// 状态编码 (a<<1)|b。顺时针顺序：00 -> 01 -> 11 -> 10 -> 00（方向以实物为准，反了在程序里对调 A/B）
static int stepDir(uint8_t from, uint8_t to) {
  static const int8_t table[16] = {
      0, +1, -1, 2,   // from 00
      -1, 0, 2, +1,   // from 01
      +1, 2, 0, -1,   // from 10
      2, -1, +1, 0};  // from 11
  return table[(from << 2) | to];
}

QuadDecoder::QuadDecoder(int transitionsPerDetent)
    : perDetent_(transitionsPerDetent > 0 ? transitionsPerDetent : 4),
      prev_(3), acc_(0), valid_(0), invalid_(0) {}

void QuadDecoder::reset(uint8_t a, uint8_t b) {
  prev_ = (uint8_t)(((a ? 1 : 0) << 1) | (b ? 1 : 0));
  acc_ = 0;
  valid_ = 0;
  invalid_ = 0;
}

int QuadDecoder::update(uint8_t a, uint8_t b) {
  uint8_t cur = (uint8_t)(((a ? 1 : 0) << 1) | (b ? 1 : 0));
  if (cur == prev_) return 0;
  int d = stepDir(prev_, cur);
  prev_ = cur;
  if (d == 2) {  // A、B 同时变：丢了一步，不计方向
    invalid_++;
    return 0;
  }
  valid_++;
  acc_ += d;
  int out = 0;
  while (acc_ >= perDetent_) { acc_ -= perDetent_; out++; }
  while (acc_ <= -perDetent_) { acc_ += perDetent_; out--; }
  return out;
}

// ---------- 按键 ----------
Debouncer::Debouncer(uint32_t stableMs)
    : stableMs_(stableMs), stable_(false), lastRaw_(false), lastChange_(0), rawEdges_(0) {}

bool Debouncer::update(bool rawPressed, uint32_t nowMs) {
  if (rawPressed != lastRaw_) {
    lastRaw_ = rawPressed;
    lastChange_ = nowMs;
    rawEdges_++;
    return false;
  }
  if (rawPressed != stable_ && (uint32_t)(nowMs - lastChange_) >= stableMs_) {
    stable_ = rawPressed;
    return stable_;
  }
  return false;
}

// ---------- 计时 ----------
int clampMinutes(int m) {
  if (m < kMinMinutes) return kMinMinutes;
  if (m > kMaxMinutes) return kMaxMinutes;
  return m;
}

uint8_t clampBrightness(int b) {
  if (b < 0) return 0;
  if (b > kMaxBrightness) return kMaxBrightness;
  return (uint8_t)b;
}

FocusTimer::FocusTimer()
    : state_(State::Setting), minutes_(25), totalMs_(0), startMs_(0),
      leftAtPause_(0), lastActivity_(0), beep_(false) {}

void FocusTimer::rotate(int detents, uint32_t nowMs) {
  if (detents == 0) return;
  lastActivity_ = nowMs;
  if (state_ == State::Running) return;  // 计时中转旋钮不改时间，防误碰
  minutes_ = clampMinutes(minutes_ + detents);
  state_ = State::Setting;               // 暂停或到点后转旋钮：回到设定
}

void FocusTimer::press(uint32_t nowMs) {
  lastActivity_ = nowMs;
  switch (state_) {
    case State::Setting:
      totalMs_ = (uint32_t)minutes_ * 60000UL;
      startMs_ = nowMs;
      state_ = State::Running;
      break;
    case State::Running:
      leftAtPause_ = remainingMs(nowMs);
      state_ = State::Paused;
      break;
    case State::Paused:
      // 接着走：把起点往回推，剩余时间不变
      startMs_ = nowMs - (totalMs_ - leftAtPause_);
      state_ = State::Running;
      break;
    case State::Done:
      state_ = State::Setting;
      break;
  }
}

void FocusTimer::tick(uint32_t nowMs) {
  if (state_ == State::Running && remainingMs(nowMs) == 0) {
    state_ = State::Done;
    beep_ = true;
    lastActivity_ = nowMs;
  }
}

uint32_t FocusTimer::remainingMs(uint32_t nowMs) const {
  switch (state_) {
    case State::Setting: return (uint32_t)minutes_ * 60000UL;
    case State::Paused: return leftAtPause_;
    case State::Done: return 0;
    case State::Running: {
      uint32_t el = nowMs - startMs_;  // 无符号相减，millis 绕回也对
      return el >= totalMs_ ? 0 : totalMs_ - el;
    }
  }
  return 0;
}

int FocusTimer::displayMinutes(uint32_t nowMs) const {
  uint32_t r = remainingMs(nowMs);
  return (int)((r + 59999UL) / 60000UL);
}

int FocusTimer::ringLit(uint32_t nowMs) const {
  if (state_ == State::Setting) return kRingLeds;
  if (state_ == State::Done || totalMs_ == 0) return 0;
  uint32_t r = remainingMs(nowMs);
  // 向上取整：还剩一点时间就至少亮一颗
  uint64_t lit = ((uint64_t)r * kRingLeds + totalMs_ - 1) / totalMs_;
  return lit > (uint64_t)kRingLeds ? kRingLeds : (int)lit;
}

bool FocusTimer::takeBeep() {
  bool b = beep_;
  beep_ = false;
  return b;
}

bool FocusTimer::screenOn(uint32_t nowMs) const {
  if (state_ == State::Running) return true;
  return (uint32_t)(nowMs - lastActivity_) < kScreenSleepMs;
}

// ---------- 自检判断 ----------
SampleStats analyzeSamples(const uint8_t* samples, size_t n) {
  SampleStats s = {n, 0, 0};
  for (size_t i = 0; i < n; i++) {
    if (!samples[i]) s.lows++;
    if (i > 0 && samples[i] != samples[i - 1]) s.changes++;
  }
  return s;
}

int checkPinTable(const int* gpios, size_t n) {
  int problems = 0;
  for (size_t i = 0; i < n; i++) {
    int g = gpios[i];
    // 2/8/9 启动电平脚，10 板载彩灯，11~17 接内部存储，18/19 USB，21 以上 C3 没有
    if (g < 0 || g > 21 || g == 2 || g == 8 || g == 9 || (g >= 10 && g <= 19)) problems++;
    for (size_t j = 0; j < i; j++)
      if (gpios[j] == g) problems++;
  }
  return problems;
}

bool encoderTurnOk(int detents, int minDetents, uint32_t valid, uint32_t invalid,
                   uint32_t maxInvalidPermille) {
  int absd = detents < 0 ? -detents : detents;
  if (absd < minDetents) return false;
  uint32_t total = valid + invalid;
  if (total == 0) return false;
  return (uint64_t)invalid * 1000ULL <= (uint64_t)total * maxInvalidPermille;
}

}  // namespace core
