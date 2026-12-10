// 不碰硬件的逻辑：只用标准 C++，不包含 Arduino 头文件。
// 1) 声音 -> 灯环（说话时一圈灯跟着声音跳）
// 2) 顶部按键去抖、分短按/长按
// 3) 表情状态怎么变
// 4) 自检用的“数据合不合理”判断
#pragma once
#include <cstddef>
#include <cstdint>

namespace core {

// ---------- 1. 声音 -> 灯环 ----------

// 一段 16 位声音样本的均方根（0~32767）。n==0 返回 0。
float rms(const int16_t* samples, size_t n);

// 均方根换成 dBFS（满幅为 0，越小越安静）。0 或负数返回 floorDb。
float toDbfs(float rmsValue, float floorDb = -60.0f);

// 包络跟随：声音变大时跟得快（attack），变小时落得慢（release），灯才不会乱闪。
// 输入输出都是 0~1。
class LevelFollower {
 public:
  LevelFollower(float attack = 0.6f, float release = 0.08f);
  float update(float target);
  float value() const { return v_; }
  void reset() { v_ = 0.0f; }

 private:
  float attack_, release_, v_;
};

// dBFS 映射到 0~1：floorDb 以下为 0，ceilDb 以上为 1。
float dbToLevel(float db, float floorDb = -50.0f, float ceilDb = -10.0f);

// 把 0~1 的音量画成一圈灯的亮度。out 长度为 count。
// 从第 0 颗开始左右对称往两边点亮，最后一颗按小数部分调暗。
// maxBrightness 默认 77（约三成亮度，接线那一步按灯环平均 30mA 估算用的就是三成）。
void ringFrame(float level, uint8_t* out, size_t count, uint8_t maxBrightness = 77);

// ---------- 2. 按键 ----------

enum class ButtonEvent { None, Short, Long };

// 输入：当前时间(毫秒) 和 是否按下。按下 >= longMs 毫秒算长按（按住时就触发），
// 松开时不到 longMs 算短按。抖动短于 debounceMs 的变化不算。
class Button {
 public:
  Button(uint32_t debounceMs = 30, uint32_t longMs = 800);
  ButtonEvent update(uint32_t nowMs, bool pressed);
  bool isPressed() const { return stable_; }

 private:
  uint32_t debounceMs_, longMs_;
  bool raw_ = false, stable_ = false, longFired_ = false;
  uint32_t rawSince_ = 0, pressSince_ = 0;
};

// ---------- 3. 表情状态 ----------

enum class Face { Idle, Listening, Thinking, Speaking, Muted, Offline };

enum class Event {
  WakeWord,      // 听到唤醒词
  ButtonShort,   // 短按顶键：唤醒（或静音时解除静音）
  ButtonLong,    // 长按顶键：静音/解除静音
  UserDone,      // 用户说完
  ReplyStart,    // 开始播回复
  ReplyEnd,      // 回复播完
  NetLost,       // 断网
  NetBack,       // 网络恢复
  Timeout        // 等太久没动静
};

Face nextFace(Face cur, Event e);
const char* faceName(Face f);

// ---------- 4. 自检用的合理性判断 ----------

// BCD 码是否合法且不超过 maxValue（时钟芯片的秒、分都是 BCD）。
bool bcdValid(uint8_t bcd, uint8_t maxValue);
uint8_t bcdToInt(uint8_t bcd);

// 加速度三轴原始值（满量程 ±fullScaleG 对应 ±32768），合成后是否接近 1g（静止放着）。
bool accelLooksStill(int16_t x, int16_t y, int16_t z, float fullScaleG = 2.0f,
                     float tol = 0.25f);

// 统计一组读数里合理的次数。规矩：查了零项算失败；坏的比例要 <= maxBadRatio。
struct Tally {
  uint32_t total = 0;
  uint32_t good = 0;
  void add(bool ok) {
    ++total;
    if (ok) ++good;
  }
  bool pass(float maxBadRatio = 0.0f) const;
};

// 内存读写测试用的花样：给地址 i 生成一个确定的 32 位值。
uint32_t memPattern(uint32_t i, uint32_t seed);

}  // namespace core
