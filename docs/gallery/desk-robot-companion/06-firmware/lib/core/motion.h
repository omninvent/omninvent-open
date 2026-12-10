// 舵机的纯计算：角度换脉宽、限位、以及“同一时间最多 2 个舵机在动”的排队规则。
// 规则来自 04-wiring/interface.json 的 power.peak_note：
//   同时最多 2 个舵机在动；开机时一个一个启用，间隔约 0.3 秒；不动的舵机停发信号（松开）。
#pragma once
#include <cstdint>

namespace core {

enum Joint { PAN = 0, TILT = 1, FIN_L = 2, FIN_R = 3, JOINT_COUNT = 4 };

struct JointLimit {
  float min_deg, max_deg, center_deg;
};

// 默认限位（装好后要按实物再调，见 selftest.json 第二级）。
// SG90 标称 0~180°，这里留了余量，避免顶到外壳。
extern const JointLimit kDefaultLimits[JOINT_COUNT];

// SG90 脉宽：0° ≈ 500us，180° ≈ 2400us（常见值，商品页没写准，到货可微调）
float clamp_angle(Joint j, float deg, const JointLimit* lim = kDefaultLimits);
uint32_t angle_to_pulse_us(float deg, uint32_t us_min = 500, uint32_t us_max = 2400);
// 50Hz、bits 位分辨率下的占空比数值
uint32_t pulse_to_duty(uint32_t pulse_us, uint8_t bits = 14, uint32_t period_us = 20000);

// 声音方向（度，左正右负）→ 转头舵机目标角度。
// 机器人头当前角度 head_deg，声音相对头的方向 rel_deg，结果夹在限位内。
float pan_target_from_sound(float head_deg, float rel_deg, const JointLimit* lim = kDefaultLimits);

class MotionPlanner {
 public:
  static const int kMaxMoving = 2;
  static const uint32_t kStaggerMs = 300;   // 开机逐个启用的间隔
  static const uint32_t kSettleMs = 400;    // 到位后再保持多久就松开
  static const uint32_t kBootMoveMs = 500;  // 开机回中位按最坏情况算它动这么久

  explicit MotionPlanner(const JointLimit* lim = kDefaultLimits, float speed_deg_s = 120.f);

  // 开机：从 now_ms 起每隔 kStaggerMs 让一个舵机回中位
  void start(uint32_t now_ms);
  // 设目标，超出限位会被夹住
  void request(Joint j, float deg);
  // 每隔一段时间调用一次，推进各舵机位置
  void update(uint32_t now_ms);

  bool enabled(Joint j) const { return st_[j].enabled; }   // 是否正在发信号
  bool moving(Joint j) const { return st_[j].moving; }
  float position(Joint j) const { return st_[j].pos; }
  int moving_count() const;
  int enabled_count() const;

 private:
  struct State {
    float pos = 90, target = 90;
    bool pending = false, moving = false, enabled = false, started = false;
    uint32_t reached_ms = 0;
    uint32_t busy_until = 0;  // 开机回中位时位置未知，至少当它在动这么久
  };
  const JointLimit* lim_;
  float speed_;
  State st_[JOINT_COUNT];
  uint32_t start_ms_ = 0, last_ms_ = 0;
  bool booting_ = false;
};

}  // namespace core
