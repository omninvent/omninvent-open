#include "clock_core.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

namespace core {

// ---------- AHT20 ----------
uint8_t aht20_crc8(const uint8_t* data, size_t len) {
  uint8_t crc = 0xFF;
  for (size_t i = 0; i < len; i++) {
    crc ^= data[i];
    for (int b = 0; b < 8; b++) crc = (crc & 0x80) ? (uint8_t)((crc << 1) ^ 0x31) : (uint8_t)(crc << 1);
  }
  return crc;
}

ThResult aht20_decode(const uint8_t raw[7], float* t, float* rh) {
  if (raw[0] & 0x80) return ThResult::Busy;  // 状态字节最高位 = 还在测
  if (aht20_crc8(raw, 6) != raw[6]) return ThResult::BadCrc;
  uint32_t h = ((uint32_t)raw[1] << 12) | ((uint32_t)raw[2] << 4) | (raw[3] >> 4);
  uint32_t tt = ((uint32_t)(raw[3] & 0x0F) << 16) | ((uint32_t)raw[4] << 8) | raw[5];
  float rhv = h * 100.0f / 1048576.0f;
  float tv = tt * 200.0f / 1048576.0f - 50.0f;
  // AHT20 的量程：-40 到 85 摄氏度，0 到 100%。室内用的东西再收紧一点：0 到 50 度之外基本是读错了
  if (tv < -10.0f || tv > 60.0f || rhv <= 0.0f || rhv >= 100.0f) return ThResult::OutOfRange;
  *t = tv;
  *rh = rhv;
  return ThResult::Ok;
}

void th_add(ThStats& s, ThResult r, float t, float rh) {
  s.total++;
  switch (r) {
    case ThResult::Busy: s.busy++; return;
    case ThResult::BadCrc: s.bad_crc++; return;
    case ThResult::OutOfRange: s.out_of_range++; return;
    case ThResult::Ok: break;
  }
  // 相邻两次温度差 2 度以上、湿度差 10 个百分点以上，在桌上不可能，算乱跳
  if (s.ok > 0 && (fabsf(t - s.last_t) > 2.0f || fabsf(rh - s.last_rh) > 10.0f)) s.jumps++;
  s.ok++;
  s.last_t = t;
  s.last_rh = rh;
  if (t < s.t_min) s.t_min = t;
  if (t > s.t_max) s.t_max = t;
  if (rh < s.rh_min) s.rh_min = rh;
  if (rh > s.rh_max) s.rh_max = rh;
}

void th_add_no_reply(ThStats& s) { s.total++; s.no_reply++; }

bool th_pass(const ThStats& s) { return s.total > 0 && s.ok == s.total && s.jumps == 0; }

// ---------- 时间 ----------
CivilTime civil_from_epoch(int64_t epoch_utc, int tz_offset_min) {
  int64_t t = epoch_utc + (int64_t)tz_offset_min * 60;
  int64_t days = t / 86400, rem = t % 86400;
  if (rem < 0) { rem += 86400; days--; }
  CivilTime c;
  c.hour = (int)(rem / 3600);
  c.minute = (int)(rem % 3600 / 60);
  c.second = (int)(rem % 60);
  c.weekday = (int)((days % 7 + 11) % 7);  // 1970-01-01 是周四
  // 按天数推年月日（公历，H. Hinnant 的算法）
  int64_t z = days + 719468;
  int64_t era = (z >= 0 ? z : z - 146096) / 146097;
  int64_t doe = z - era * 146097;
  int64_t yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
  int64_t doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
  int64_t mp = (5 * doy + 2) / 153;
  c.day = (int)(doy - (153 * mp + 2) / 5 + 1);
  c.month = (int)(mp < 10 ? mp + 3 : mp - 9);
  c.year = (int)(yoe + era * 400 + (c.month <= 2 ? 1 : 0));
  return c;
}

void format_hhmm(const CivilTime& c, char* buf, size_t n) { snprintf(buf, n, "%02d:%02d", c.hour, c.minute); }

void format_date_zh(const CivilTime& c, char* buf, size_t n) {
  static const char* wd[] = {"日", "一", "二", "三", "四", "五", "六"};
  snprintf(buf, n, "%d月%d日 周%s", c.month, c.day, wd[c.weekday]);
}

bool time_is_synced(int64_t epoch_utc) { return epoch_utc >= 1704067200LL; }  // 2024-01-01

// ---------- 背光 ----------
int backlight_level(int hour, int minute) {
  const int DAY = 255, NIGHT = 25;
  int m = ((hour % 24 + 24) % 24) * 60 + minute;
  if (m >= 22 * 60 || m < 7 * 60) return NIGHT;
  if (m >= 21 * 60 + 30) return DAY - (DAY - NIGHT) * (m - (21 * 60 + 30)) / 30;  // 21:30 起慢慢变暗
  if (m < 7 * 60 + 30) return NIGHT + (DAY - NIGHT) * (m - 7 * 60) / 30;          // 7:00 起慢慢变亮
  return DAY;
}

// ---------- 天气 ----------
const char* weather_text(int c) {
  if (c == 0) return "晴";
  if (c == 1 || c == 2) return "多云";
  if (c == 3) return "阴";
  if (c == 45 || c == 48) return "雾";
  if (c >= 51 && c <= 57) return "毛毛雨";
  if (c == 66 || c == 67) return "冻雨";
  if ((c >= 61 && c <= 65) || (c >= 80 && c <= 82)) return "雨";
  if ((c >= 71 && c <= 77) || c == 85 || c == 86) return "雪";
  if (c >= 95 && c <= 99) return "雷阵雨";
  return "未知";
}

// 在 [begin, end) 里找 "key": 数字
static bool find_number(const char* begin, const char* end, const char* key, double* out) {
  char pat[48];
  snprintf(pat, sizeof pat, "\"%s\"", key);
  size_t pl = strlen(pat);
  for (const char* p = begin; p + pl <= end; p++) {
    if (memcmp(p, pat, pl) != 0) continue;
    const char* q = p + pl;
    while (q < end && (*q == ' ' || *q == '\t' || *q == '\n' || *q == '\r')) q++;
    if (q >= end || *q != ':') continue;
    q++;
    while (q < end && (*q == ' ' || *q == '\t' || *q == '\n' || *q == '\r')) q++;
    if (q >= end || !(*q == '-' || (*q >= '0' && *q <= '9'))) return false;  // 是字符串或 null，不是数
    char* e = nullptr;
    double v = strtod(q, &e);
    if (e == q || e > end) return false;
    *out = v;
    return true;
  }
  return false;
}

bool parse_open_meteo_current(const char* json, float* temp_c, int* wmo_code) {
  if (!json) return false;
  const char* p = strstr(json, "\"current\"");  // 带引号，不会撞上 "current_units"
  if (!p) return false;
  p = strchr(p, '{');
  if (!p) return false;
  const char* e = p + 1;
  int depth = 1;
  while (*e && depth > 0) {
    if (*e == '{') depth++;
    else if (*e == '}') depth--;
    e++;
  }
  if (depth != 0) return false;  // 数据被截断
  double t, w;
  if (!find_number(p, e, "temperature_2m", &t) || !find_number(p, e, "weather_code", &w)) return false;
  if (t < -80 || t > 60) return false;
  *temp_c = (float)t;
  *wmo_code = (int)w;
  return true;
}

}  // namespace core
