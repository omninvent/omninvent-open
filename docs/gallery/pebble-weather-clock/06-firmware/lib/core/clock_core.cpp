#include "clock_core.h"

#include <cmath>
#include <cstdio>

namespace core {

int maxRainChance(const int* pct, size_t n) {
  int best = -1;
  if (!pct) return best;
  for (size_t i = 0; i < n; ++i) {
    if (pct[i] < 0 || pct[i] > 100) continue;
    if (pct[i] > best) best = pct[i];
  }
  return best;
}

bool RainGlow::update(int p) {
  if (p < 0 || p > 100) return on_;  // no data: keep what we have
  if (!on_ && p >= RAIN_ON_PCT) on_ = true;
  else if (on_ && p < RAIN_OFF_PCT) on_ = false;
  return on_;
}

static uint8_t clampCap(int v) {
  if (v < 0) return 0;
  if (v > RING_CAP) return RING_CAP;
  return static_cast<uint8_t>(v);
}

Rgb capColor(Rgb c) { return {clampCap(c.r), clampCap(c.g), clampCap(c.b)}; }

Rgb rainColor(int pct) {
  if (pct < 0) pct = 0;
  if (pct > 100) pct = 100;
  const int floor = RING_CAP / 4;
  const int blue = floor + (RING_CAP - floor) * pct / 100;
  // Blue only: adding any other color would go over the ring's 72 mA budget.
  return capColor({0, 0, static_cast<uint8_t>(blue)});
}

uint8_t pulseLevel(uint32_t ms) {
  const double kPi = 3.14159265358979323846;
  const double phase = static_cast<double>(ms % RAIN_PULSE_MS) / RAIN_PULSE_MS;  // 0..1
  const double wave = (1.0 - std::cos(2.0 * kPi * phase)) / 2.0;              // 0 -> 1 -> 0
  const double minLevel = 255.0 * PULSE_MIN_PCT / 100.0;
  return static_cast<uint8_t>(std::lround(minLevel + (255.0 - minLevel) * wave));
}

Rgb rainPulse(int pct, uint32_t ms) {
  const Rgb c = rainColor(pct);
  const int k = pulseLevel(ms);
  auto scale = [k](uint8_t v) { return static_cast<uint8_t>((v * k + 127) / 255); };
  return capColor({scale(c.r), scale(c.g), scale(c.b)});
}

int ringCurrentMa(Rgb c, int leds) {
  const int perLedX255 = 255 * 1 + 20 * (c.r + c.g + c.b);  // in mA * 255
  return (perLedX255 * leds + 254) / 255;                    // round up
}

bool formatTime12(int hour, int minute, char* out, size_t outLen) {
  if (!out || outLen < 9) return false;
  if (hour < 0 || hour > 23 || minute < 0 || minute > 59) {
    std::snprintf(out, outLen, "--:--");
    return false;
  }
  int h = hour % 12;
  if (h == 0) h = 12;
  std::snprintf(out, outLen, "%d:%02d %s", h, minute, hour < 12 ? "AM" : "PM");
  return true;
}

Icon iconForWmo(int code) {
  switch (code) {
    case 0: case 1: return Icon::Clear;
    case 2: return Icon::PartlyCloudy;
    case 3: return Icon::Cloudy;
    case 45: case 48: return Icon::Fog;
    case 51: case 53: case 55: case 56: case 57: return Icon::Drizzle;
    case 61: case 63: case 65: case 66: case 67: case 80: case 81: case 82: return Icon::Rain;
    case 71: case 73: case 75: case 77: case 85: case 86: return Icon::Snow;
    case 95: case 96: case 99: return Icon::Storm;
    default: return Icon::Unknown;
  }
}

}  // namespace core
