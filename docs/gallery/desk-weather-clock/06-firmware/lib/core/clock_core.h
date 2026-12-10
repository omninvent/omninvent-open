// 天气时钟里不碰硬件的逻辑：只用标准 C++，电脑上能测。
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace core {

// ---------- 温湿度传感器 AHT20 的数据 ----------
// AHT20 每次回 7 个字节：状态、5 字节数据、CRC。CRC-8，多项式 0x31，初值 0xFF。
uint8_t aht20_crc8(const uint8_t* data, size_t len);

enum class ThResult { Ok, Busy, BadCrc, OutOfRange };
// 把 7 个字节换成温度（摄氏度）和湿度（%）。只有 Ok 时 t、rh 有效。
ThResult aht20_decode(const uint8_t raw[7], float* t, float* rh);

// 多次读数的统计：通过要求 每次都对、数值合理、相邻两次不乱跳
struct ThStats {
  int total = 0, ok = 0, busy = 0, bad_crc = 0, out_of_range = 0, no_reply = 0, jumps = 0;
  float t_min = 1e9f, t_max = -1e9f, rh_min = 1e9f, rh_max = -1e9f;
  float last_t = 0, last_rh = 0;
};
void th_add(ThStats& s, ThResult r, float t, float rh);
void th_add_no_reply(ThStats& s);
// 全部读数都对才算过；查了零次算失败
bool th_pass(const ThStats& s);

// ---------- 时间 ----------
struct CivilTime { int year, month, day, hour, minute, second, weekday; };  // weekday 0=周日
// 从 1970-01-01 起的秒数（UTC）加时区偏移，换成年月日时分秒
CivilTime civil_from_epoch(int64_t epoch_utc, int tz_offset_min);
// 屏上的“12:05”和“12月9日 周三”。buf 至少 8 / 32 字节
void format_hhmm(const CivilTime& c, char* buf, size_t n);
void format_date_zh(const CivilTime& c, char* buf, size_t n);
// 联网对时拿到的时间是不是可信：2024 年以前的数说明还没对上
bool time_is_synced(int64_t epoch_utc);

// ---------- 背光 ----------
// 按钟点给背光亮度（0-255）：白天全亮，夜里 22 点到 7 点调暗，前后各半小时慢慢过渡
int backlight_level(int hour, int minute);

// ---------- 天气 ----------
// Open-Meteo 的天气代码（WMO）换成中文短词
const char* weather_text(int wmo_code);
// 从 Open-Meteo 返回的 JSON 里取 "current" 里的温度和天气代码。缺字段返回 false
bool parse_open_meteo_current(const char* json, float* temp_c, int* wmo_code);

}  // namespace core
