#include "core.h"

#include <algorithm>
#include <cctype>

namespace core {

namespace {

// 读 "[mm:ss.xx]" 或 "[mm:ss]"，成功时返回毫秒并把 i 移到 ']' 后面。
bool readTag(const std::string& s, size_t& i, uint32_t& ms) {
  if (i >= s.size() || s[i] != '[') return false;
  size_t j = i + 1;
  auto readNum = [&](uint32_t& out, int& digits) {
    out = 0;
    digits = 0;
    while (j < s.size() && std::isdigit(static_cast<unsigned char>(s[j]))) {
      out = out * 10 + (s[j] - '0');
      ++j;
      ++digits;
    }
  };
  uint32_t mm, ss, frac = 0;
  int d;
  readNum(mm, d);
  if (d == 0 || j >= s.size() || s[j] != ':') return false;
  ++j;
  readNum(ss, d);
  if (d == 0) return false;
  if (j < s.size() && (s[j] == '.' || s[j] == ':')) {
    ++j;
    readNum(frac, d);
    if (d == 1) frac *= 100;
    else if (d == 2) frac *= 10;
    else while (d > 3) { frac /= 10; --d; }
  }
  if (j >= s.size() || s[j] != ']') return false;
  ms = mm * 60000 + ss * 1000 + frac;
  i = j + 1;
  return true;
}

std::string trim(const std::string& s) {
  size_t a = s.find_first_not_of(" \t\r\n");
  if (a == std::string::npos) return "";
  size_t b = s.find_last_not_of(" \t\r\n");
  return s.substr(a, b - a + 1);
}

}  // namespace

std::vector<LyricLine> parseLrc(const std::string& lrc) {
  std::vector<LyricLine> out;
  size_t start = 0;
  while (start <= lrc.size()) {
    size_t end = lrc.find('\n', start);
    if (end == std::string::npos) end = lrc.size();
    std::string line = lrc.substr(start, end - start);
    size_t i = 0;
    std::vector<uint32_t> times;
    uint32_t ms;
    while (readTag(line, i, ms)) times.push_back(ms);
    std::string text = trim(line.substr(i));
    for (uint32_t t : times) out.push_back({t, text});
    start = end + 1;
  }
  std::stable_sort(out.begin(), out.end(),
                   [](const LyricLine& a, const LyricLine& b) { return a.ms < b.ms; });
  return out;
}

int lineAt(const std::vector<LyricLine>& lines, uint32_t posMs) {
  auto it = std::upper_bound(lines.begin(), lines.end(), posMs,
                             [](uint32_t p, const LyricLine& l) { return p < l.ms; });
  return static_cast<int>(it - lines.begin()) - 1;
}

void PlayClock::newTrack(uint32_t nowMs) {
  basePos_ = 0;
  baseNow_ = nowMs;
  playing_ = true;
}

void PlayClock::sync(uint32_t posMs, uint32_t nowMs) {
  basePos_ = posMs;
  baseNow_ = nowMs;
}

void PlayClock::pause(uint32_t nowMs) {
  if (!playing_) return;
  basePos_ = position(nowMs);
  baseNow_ = nowMs;
  playing_ = false;
}

void PlayClock::resume(uint32_t nowMs) {
  if (playing_) return;
  baseNow_ = nowMs;
  playing_ = true;
}

uint32_t PlayClock::position(uint32_t nowMs) const {
  if (!playing_) return basePos_;
  return basePos_ + (nowMs - baseNow_);  // 无符号减法，millis() 绕回也对
}

uint8_t brightnessFromLevel(uint32_t level, uint8_t maxBrightness) {
  const uint32_t floor = 300;   // 低于这个当静音
  const uint32_t full = 12000;  // 到这个就算最响
  if (level <= floor) return 0;
  if (level >= full) return maxBrightness;
  return static_cast<uint8_t>((level - floor) * maxBrightness / (full - floor));
}

uint32_t averageLevel(const int16_t* samples, size_t n) {
  if (n == 0) return 0;
  uint64_t sum = 0;
  for (size_t i = 0; i < n; ++i) {
    int32_t v = samples[i];
    sum += static_cast<uint32_t>(v < 0 ? -v : v);
  }
  return static_cast<uint32_t>(sum / n);
}

std::string msgTrack(const std::string& title, const std::string& artist) {
  auto clean = [](std::string s) {
    for (char& c : s) if (c == '|' || c == '\n' || c == '\r') c = ' ';
    return s;
  };
  return "T|" + clean(title) + "|" + clean(artist);
}

std::string msgProgress(uint32_t posMs, bool playing) {
  return "P|" + std::to_string(posMs) + "|" + (playing ? "1" : "0");
}

Cmd parseCmd(const std::string& raw) {
  std::string s = trim(raw);
  if (s == "L|1") return Cmd::LightOn;
  if (s == "L|0") return Cmd::LightOff;
  if (s == "PONG") return Cmd::Pong;
  return Cmd::None;
}

}  // namespace core
