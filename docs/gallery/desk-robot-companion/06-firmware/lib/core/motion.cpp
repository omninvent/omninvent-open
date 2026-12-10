#include "motion.h"

namespace core {

const JointLimit kDefaultLimits[JOINT_COUNT] = {
    {45.f, 135.f, 90.f},  // PAN 转头：左右各 45°（和外壳允许的范围一致）
    {80.f, 100.f, 90.f},  // TILT 点头：上下各 10°（和外壳允许的范围一致）
    {40.f, 140.f, 90.f},  // FIN_L 左鳍
    {40.f, 140.f, 90.f},  // FIN_R 右鳍
};

float clamp_angle(Joint j, float deg, const JointLimit* lim) {
  if (deg < lim[j].min_deg) return lim[j].min_deg;
  if (deg > lim[j].max_deg) return lim[j].max_deg;
  return deg;
}

uint32_t angle_to_pulse_us(float deg, uint32_t us_min, uint32_t us_max) {
  if (deg < 0) deg = 0;
  if (deg > 180) deg = 180;
  return us_min + (uint32_t)((us_max - us_min) * deg / 180.f + 0.5f);
}

uint32_t pulse_to_duty(uint32_t pulse_us, uint8_t bits, uint32_t period_us) {
  uint64_t full = (1ULL << bits) - 1;
  return (uint32_t)((pulse_us * full + period_us / 2) / period_us);
}

float pan_target_from_sound(float head_deg, float rel_deg, const JointLimit* lim) {
  // 左边的声音（正角）→ 头往左转。转头舵机角度变大 = 往机器人自己的左边转（装配时按这个方向装）。
  return clamp_angle(PAN, head_deg + rel_deg, lim);
}

MotionPlanner::MotionPlanner(const JointLimit* lim, float speed_deg_s) : lim_(lim), speed_(speed_deg_s) {
  for (int i = 0; i < JOINT_COUNT; ++i) st_[i].pos = st_[i].target = lim_[i].center_deg;
}

void MotionPlanner::start(uint32_t now_ms) {
  start_ms_ = last_ms_ = now_ms;
  booting_ = true;
  for (int i = 0; i < JOINT_COUNT; ++i) {
    st_[i] = State();
    st_[i].pos = st_[i].target = lim_[i].center_deg;
  }
}

void MotionPlanner::request(Joint j, float deg) {
  float t = clamp_angle(j, deg, lim_);
  if (t == st_[j].target && (st_[j].moving || st_[j].pos == t)) return;
  st_[j].target = t;
  st_[j].pending = true;
}

int MotionPlanner::moving_count() const {
  int n = 0;
  for (int i = 0; i < JOINT_COUNT; ++i) n += st_[i].moving ? 1 : 0;
  return n;
}

int MotionPlanner::enabled_count() const {
  int n = 0;
  for (int i = 0; i < JOINT_COUNT; ++i) n += st_[i].enabled ? 1 : 0;
  return n;
}

void MotionPlanner::update(uint32_t now_ms) {
  float dt = (now_ms - last_ms_) / 1000.f;
  last_ms_ = now_ms;

  // 开机：第 i 个舵机在 start + i*300ms 时启用，回到中位
  if (booting_) {
    bool all = true;
    for (int i = 0; i < JOINT_COUNT; ++i) {
      if (!st_[i].started) {
        if (now_ms - start_ms_ >= (uint32_t)i * kStaggerMs && moving_count() < kMaxMoving) {
          st_[i].started = true;
          st_[i].enabled = true;
          st_[i].moving = true;
          st_[i].pending = false;
          st_[i].busy_until = now_ms + kBootMoveMs;
        } else {
          all = false;
        }
      }
    }
    if (all) booting_ = false;
  }

  // 推进正在动的舵机
  for (int i = 0; i < JOINT_COUNT; ++i) {
    State& s = st_[i];
    if (s.moving) {
      float step = speed_ * dt, d = s.target - s.pos;
      if (d > step) s.pos += step;
      else if (d < -step) s.pos -= step;
      else if ((int32_t)(now_ms - s.busy_until) < 0) {
        s.pos = s.target;  // 已到目标，但开机回中位还没过最短时间
      } else {
        s.pos = s.target;
        s.moving = false;
        s.reached_ms = now_ms;
      }
    } else if (s.enabled && now_ms - s.reached_ms >= kSettleMs && !s.pending) {
      s.enabled = false;  // 到位保持一会儿后松开
    }
  }

  // 排队的请求：空出名额才开始动
  if (!booting_) {
    for (int i = 0; i < JOINT_COUNT; ++i) {
      State& s = st_[i];
      if (s.pending && !s.moving && moving_count() < kMaxMoving) {
        s.pending = false;
        if (s.pos == s.target) continue;
        s.moving = true;
        s.enabled = true;
        s.busy_until = now_ms;
      }
    }
  }
}

}  // namespace core
