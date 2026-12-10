#include "audio.h"

#include <cmath>
#include <vector>

namespace core {

static const int32_t FULL_POS = (1 << 23) - 1;
static const int32_t FULL_NEG = -(1 << 23);

void deinterleave(const int32_t* raw, size_t frames, int32_t* left, int32_t* right) {
  for (size_t i = 0; i < frames; ++i) {
    left[i] = raw[2 * i] >> 8;
    right[i] = raw[2 * i + 1] >> 8;
  }
}

static double mean_of(const int32_t* x, size_t n) {
  if (n == 0) return 0;
  double s = 0;
  for (size_t i = 0; i < n; ++i) s += x[i];
  return s / (double)n;
}

double rms(const int32_t* x, size_t n) {
  if (n == 0) return 0;
  double m = mean_of(x, n), s = 0;
  for (size_t i = 0; i < n; ++i) {
    double d = x[i] - m;
    s += d * d;
  }
  return std::sqrt(s / (double)n);
}

MicHealth check_mic(const int32_t* x, size_t n, size_t min_samples) {
  MicHealth h;
  h.samples = n;
  if (n < min_samples || n == 0) {
    h.why = "样本太少（" + std::to_string(n) + "/" + std::to_string(min_samples) + "）";
    return h;
  }
  h.minv = h.maxv = x[0];
  size_t run = 1, zeros = 0, ones = 0;
  h.longest_run = 1;
  for (size_t i = 0; i < n; ++i) {
    if (x[i] < h.minv) h.minv = x[i];
    if (x[i] > h.maxv) h.maxv = x[i];
    if (x[i] >= FULL_POS || x[i] <= FULL_NEG) h.clipped++;
    if (x[i] == 0) zeros++;
    if (x[i] == -1) ones++;
    if (i > 0) {
      run = (x[i] == x[i - 1]) ? run + 1 : 1;
      if (run > h.longest_run) h.longest_run = run;
    }
  }
  h.rms = rms(x, n);
  if (zeros == n) { h.why = "全是 0，查供电和数据线"; return h; }
  if (ones == n) { h.why = "全是 -1，数据线可能悬空"; return h; }
  if (h.longest_run > n / 4) { h.why = "长时间不变，查时钟线"; return h; }
  if (h.clipped * 100 > n) { h.why = "削顶太多（" + std::to_string(h.clipped) + " 个）"; return h; }
  // 下面两个门限是估算：安静房间底噪约几百，满量程约 840 万。
  if (h.rms < 5.0) { h.why = "声音太小，像没数据"; return h; }
  if (h.rms > 3.0e6) { h.why = "声音大得不合理，像乱码"; return h; }
  h.ok = true;
  return h;
}

DirectionResult estimate_direction(const int32_t* left, const int32_t* right, size_t n,
                                   double fs, double spacing_m, double min_level,
                                   double speed_of_sound) {
  DirectionResult r;
  if (n < 16 || fs <= 0 || spacing_m <= 0) return r;
  double ml = mean_of(left, n), mr = mean_of(right, n);
  std::vector<double> a(n), b(n);
  double ea = 0, eb = 0;
  for (size_t i = 0; i < n; ++i) {
    a[i] = left[i] - ml;
    b[i] = right[i] - mr;
    ea += a[i] * a[i];
    eb += b[i] * b[i];
  }
  r.level = 0.5 * (std::sqrt(ea / n) + std::sqrt(eb / n));
  if (r.level < min_level || ea <= 0 || eb <= 0) return r;

  // 最大可能的时间差（样本）再多留 1 个
  int maxlag = (int)std::ceil(spacing_m / speed_of_sound * fs) + 1;
  if (maxlag >= (int)n / 2) maxlag = (int)n / 2 - 1;
  std::vector<double> c(2 * maxlag + 1);
  int best = 0;
  double bestv = -1e300;
  for (int k = -maxlag; k <= maxlag; ++k) {
    double s = 0;
    for (size_t t = 0; t < n; ++t) {
      long j = (long)t + k;
      if (j < 0 || j >= (long)n) continue;
      s += a[t] * b[(size_t)j];
    }
    c[k + maxlag] = s;
    if (s > bestv) { bestv = s; best = k; }
  }
  r.corr = bestv / std::sqrt(ea * eb);
  if (r.corr < 0.3) return r;  // 两路不像同一个声音

  // 抛物线插值，得到比一个样本更细的时间差
  double lag = best;
  if (best > -maxlag && best < maxlag) {
    double y0 = c[best - 1 + maxlag], y1 = c[best + maxlag], y2 = c[best + 1 + maxlag];
    double den = y0 - 2 * y1 + y2;
    if (den != 0) lag += 0.5 * (y0 - y2) / den;
  }
  r.lag_samples = lag;
  double s = lag * speed_of_sound / (fs * spacing_m);
  if (s > 1) s = 1;
  if (s < -1) s = -1;
  r.angle_deg = std::asin(s) * 180.0 / M_PI;
  r.valid = true;
  return r;
}

bool VoiceGate::update(double level) {
  bool want = active_ ? !(level < off_) : (level > on_);
  if (want != active_) {
    if (++count_ >= hold_) {
      active_ = want;
      count_ = 0;
    }
  } else {
    count_ = 0;
  }
  return active_;
}

}  // namespace core
