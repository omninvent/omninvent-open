// 不碰硬件的核心逻辑：只用标准 C++，不含 Arduino 头文件，电脑上就能测。
#pragma once
#include <cstdint>
#include <cstddef>

namespace air {

// ---------- 二氧化碳模块数据帧 ----------
// Sensirion 系列 I2C 传感器通用校验：CRC-8，多项式 0x31，初值 0xFF。
uint8_t crc8(const uint8_t* data, size_t len);

struct Reading {
    bool ok;          // 校验全过且数值在合理范围
    int co2_ppm;
    float temp_c;
    float rh_pct;
    const char* why;  // 不 ok 时的原因
};

// 解析一次测量帧：3 组 [高字节, 低字节, CRC]，依次是 CO2、温度原始值、湿度原始值。
// 帧格式和换算公式按 Sensirion 同系列资料写的，拿到 STCC4 数据手册后要核对。
Reading parseMeasurement(const uint8_t* buf, size_t len);

// 数值合不合理：CO2 0~40000ppm（传感器量程以内）；温度 -10~60；湿度 0~100。
bool plausible(int co2_ppm, float temp_c, float rh_pct);

// ---------- 空气等级（带回差，防止在门槛附近来回跳） ----------
enum class Level { Good, Poor, Bad };

struct LevelConfig {
    int poor_on = 1000;   // 到这个值转“变差”（橙）
    int poor_off = 900;   // 降到这个值以下才回“好”（绿）
    int bad_on = 1500;    // 到这个值算“很差”
    int bad_off = 1400;
};

Level nextLevel(Level cur, int co2_ppm, const LevelConfig& cfg = LevelConfig());

// ---------- 光线：判断“天黑了” ----------
// adc：0~4095。值越大越亮（DFR0026 光越强输出电压越高）。
struct DarkConfig {
    int dark_on = 300;   // 低于它算天黑
    int dark_off = 450;  // 高于它才算天亮
};
bool nextDark(bool cur_dark, int adc, const DarkConfig& cfg = DarkConfig());

// ---------- 灯圈颜色 ----------
struct Rgb { uint8_t r, g, b; };

constexpr uint8_t kBrightnessCap = 64;  // 约 25%，见 interface.json buses.ws2812

// 亮度 0~kBrightnessCap：按光线线性调；天黑时只有“很差”才亮，且用较低亮度。
uint8_t ringBrightness(Level lv, bool dark, int adc);

// 颜色已乘上亮度：好=绿，变差/很差=橙。亮度为 0 时全灭。
Rgb ringColor(Level lv, bool dark, int adc);

// ---------- 屏幕文字 ----------
// 写出三行读数，例如 "CO2  850 ppm" / "T 23.4 C" / "RH 45 %"。返回是否写得下。
bool formatLines(const Reading& r, char* l1, char* l2, char* l3, size_t cap);

}  // namespace air
