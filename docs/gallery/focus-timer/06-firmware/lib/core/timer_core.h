// 计时器里不碰硬件的逻辑：旋钮解码、按键消抖、计时状态、灯环亮几颗、自检数据判断。
// 只用标准 C++，不包含 Arduino 头文件，可以在电脑上测试。
#pragma once
#include <stdint.h>
#include <stddef.h>

namespace core {

const int kMinMinutes = 1;
const int kMaxMinutes = 99;
const int kRingLeds = 12;
const uint8_t kMaxBrightness = 40;            // 灯环亮度上限（0~255），限电流
const uint32_t kScreenSleepMs = 5UL * 60UL * 1000UL;  // 不在计时时 5 分钟熄屏，防烧屏

// ---------- 旋钮（两相方波）解码 ----------
// 每次 A/B 电平变化调用一次 update。合法的变化（格雷码相邻）计入 valid，
// 跳了一格的（A、B 同时变）计入 invalid —— 这个比例用来判断接线和抖动好不好。
class QuadDecoder {
 public:
  explicit QuadDecoder(int transitionsPerDetent = 4);
  void reset(uint8_t a, uint8_t b);
  // 返回这次走过的“格”数：+1 顺时针，-1 逆时针，0 没满一格
  int update(uint8_t a, uint8_t b);
  uint32_t valid() const { return valid_; }
  uint32_t invalid() const { return invalid_; }
 private:
  int perDetent_;
  uint8_t prev_;
  int acc_;
  uint32_t valid_;
  uint32_t invalid_;
};

// ---------- 按键消抖 ----------
// 电平稳定 stableMs 毫秒才算数；返回 true 表示“刚按下”这一下。
class Debouncer {
 public:
  explicit Debouncer(uint32_t stableMs = 20);
  bool update(bool rawPressed, uint32_t nowMs);
  bool pressed() const { return stable_; }
  uint32_t rawEdges() const { return rawEdges_; }  // 原始跳变次数（看抖得多厉害）
 private:
  uint32_t stableMs_;
  bool stable_;
  bool lastRaw_;
  uint32_t lastChange_;
  uint32_t rawEdges_;
};

// ---------- 计时状态 ----------
enum class State { Setting, Running, Paused, Done };

class FocusTimer {
 public:
  FocusTimer();
  void rotate(int detents, uint32_t nowMs);  // 转旋钮
  void press(uint32_t nowMs);                // 按旋钮
  void tick(uint32_t nowMs);                 // 每次循环调用
  State state() const { return state_; }
  int setMinutes() const { return minutes_; }
  uint32_t remainingMs(uint32_t nowMs) const;
  int displayMinutes(uint32_t nowMs) const;  // 屏上显示的分钟数（不足一分钟按一分钟）
  int ringLit(uint32_t nowMs) const;         // 灯环亮几颗（0~12）
  bool takeBeep();                           // 到点要响一声：取一次后清掉
  bool screenOn(uint32_t nowMs) const;
 private:
  State state_;
  int minutes_;
  uint32_t totalMs_;
  uint32_t startMs_;
  uint32_t leftAtPause_;
  uint32_t lastActivity_;
  bool beep_;
};

int clampMinutes(int m);
uint8_t clampBrightness(int b);

// ---------- 自检用的判断 ----------
// 一组电平采样（0/1）：数一共多少个低电平、跳变了几次
struct SampleStats {
  size_t n;
  size_t lows;
  size_t changes;
};
SampleStats analyzeSamples(const uint8_t* samples, size_t n);

// 引脚表检查：重复、用了 ESP32-C3 上不该用的脚，返回问题个数
int checkPinTable(const int* gpios, size_t n);

// 旋钮转动检查：至少走了 minDetents 格，且乱跳比例低于 maxInvalidPermille（千分之几）
bool encoderTurnOk(int detents, int minDetents, uint32_t valid, uint32_t invalid,
                   uint32_t maxInvalidPermille);

}  // namespace core
