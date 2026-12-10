// 声音相关的纯计算：拆左右声道、算音量、查数据合不合理、估声音方向。
// 只用标准 C++，不碰硬件。
#pragma once
#include <cstddef>
#include <cstdint>
#include <string>

namespace core {

// I2S 收到的是 32 位一格、左右交替的数据，有效声音在高 24 位。
// 把第 i 帧的左右样本取出来（右移 8 位得到 24 位有符号数）。
void deinterleave(const int32_t* raw, size_t frames, int32_t* left, int32_t* right);

// 去掉直流后的均方根（音量），单位与样本相同。
double rms(const int32_t* x, size_t n);

// 一路麦克风数据的合理性检查结果
struct MicHealth {
  size_t samples = 0;     // 查了多少个样本
  int32_t minv = 0, maxv = 0;
  double rms = 0;
  size_t clipped = 0;     // 碰到满量程的样本数
  size_t longest_run = 0; // 最长一段完全相同的样本
  bool ok = false;
  std::string why;        // 不合理时的原因（中文短句）
};

// 判断规则：
//  - 样本数少于 min_samples：失败（查得太少不算数）
//  - 全是 0：线没接或麦没供电
//  - 全是 -1（0xFFFFFF）：数据线悬空被拉高
//  - 长时间一模一样：时钟没到麦克风
//  - 削顶超过 1%：增益不对或线上有干扰
//  - 安静房间也一定有一点底噪，rms 太小视为没数据；太大视为乱码
MicHealth check_mic(const int32_t* x, size_t n, size_t min_samples = 2048);

// 用两路麦克风的到达时间差估计声音方向。
// 返回角度（度），0 = 正前方，正数 = 机器人自己的左边，负数 = 右边。
// spacing_m：两麦间距（米）；fs：采样率。
// 结果写入 *angle_deg；两路声音太小或不相关时返回 false。
struct DirectionResult {
  bool valid = false;
  double angle_deg = 0;
  double lag_samples = 0; // 左比右早到多少个样本（正 = 左先到）
  double level = 0;       // 两路平均音量
  double corr = 0;        // 归一化相关系数峰值 0..1
};
DirectionResult estimate_direction(const int32_t* left, const int32_t* right, size_t n,
                                   double fs, double spacing_m, double min_level,
                                   double speed_of_sound = 343.0);

// 声音触发判定：音量连续 hold 次超过 on_level 才算“有人说话”，
// 低于 off_level 连续 hold 次才算安静（两个门限防止来回跳）。
class VoiceGate {
 public:
  VoiceGate(double on_level, double off_level, int hold) : on_(on_level), off_(off_level), hold_(hold) {}
  bool update(double level);  // 返回当前是否“有人说话”
  bool active() const { return active_; }
 private:
  double on_, off_;
  int hold_;
  int count_ = 0;
  bool active_ = false;
};

}  // namespace core
