// 不碰硬件的逻辑：只用标准 C++，不包含 Arduino 头文件。
#pragma once
#include <cstdint>
#include <string>
#include <vector>

namespace core {

// ---- 带时间的歌词（LRC 格式，例如 "[01:02.50]第一句"） ----
struct LyricLine {
  uint32_t ms;       // 这句从第几毫秒开始
  std::string text;
};

// 解析整首 LRC。一行带多个时间标签时拆成多句；没有时间的行（标题等）丢掉。
// 结果按时间排好。
std::vector<LyricLine> parseLrc(const std::string& lrc);

// 播到 posMs 时该亮哪一句。还没到第一句返回 -1。
int lineAt(const std::vector<LyricLine>& lines, uint32_t posMs);

// ---- 播放进度：手机不发进度时，从切歌那刻自己计时 ----
class PlayClock {
 public:
  void newTrack(uint32_t nowMs);              // 切歌，从 0 开始
  void sync(uint32_t posMs, uint32_t nowMs);  // 手机发来真实进度时对齐
  void pause(uint32_t nowMs);
  void resume(uint32_t nowMs);
  uint32_t position(uint32_t nowMs) const;
  bool playing() const { return playing_; }

 private:
  uint32_t basePos_ = 0;
  uint32_t baseNow_ = 0;
  bool playing_ = false;
};

// ---- 灯：按音量算亮度 ----
// level 是一小段声音的平均幅度（0~32767）。返回 0~255 的亮度，
// 永远不超过 maxBrightness（程序里按 25% 即 63 设，防止电流过大）。
uint8_t brightnessFromLevel(uint32_t level, uint8_t maxBrightness);

// 一段 16 位声音样本的平均幅度
uint32_t averageLevel(const int16_t* samples, size_t n);

// ---- 两块板之间的串口消息，一行一条 ----
// 发：  "T|歌名|歌手"   "P|进度毫秒|1或0(在不在放)"   "S|自检文字"   "PING"
// 收：  "L|1" 开灯  "L|0" 关灯  "PONG"
std::string msgTrack(const std::string& title, const std::string& artist);
std::string msgProgress(uint32_t posMs, bool playing);

enum class Cmd { None, LightOn, LightOff, Pong };
Cmd parseCmd(const std::string& line);

}  // namespace core
