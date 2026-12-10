#include "air_core.h"
#include <cstdio>

namespace air {

uint8_t crc8(const uint8_t* data, size_t len) {
    uint8_t crc = 0xFF;
    for (size_t i = 0; i < len; ++i) {
        crc ^= data[i];
        for (int b = 0; b < 8; ++b) {
            crc = (crc & 0x80) ? static_cast<uint8_t>((crc << 1) ^ 0x31)
                               : static_cast<uint8_t>(crc << 1);
        }
    }
    return crc;
}

bool plausible(int co2_ppm, float temp_c, float rh_pct) {
    if (co2_ppm < 0 || co2_ppm > 40000) return false;
    if (temp_c < -10.0f || temp_c > 60.0f) return false;
    if (rh_pct < 0.0f || rh_pct > 100.0f) return false;
    return true;
}

Reading parseMeasurement(const uint8_t* buf, size_t len) {
    Reading r{false, 0, 0.0f, 0.0f, ""};
    if (buf == nullptr || len < 9) { r.why = "数据不够长"; return r; }
    uint16_t w[3];
    for (int i = 0; i < 3; ++i) {
        const uint8_t* p = buf + i * 3;
        if (crc8(p, 2) != p[2]) { r.why = "校验不对"; return r; }
        w[i] = static_cast<uint16_t>((p[0] << 8) | p[1]);
    }
    // 全 0 或全 1 多半是线没接好或总线卡住
    if ((w[0] == 0 && w[1] == 0 && w[2] == 0) ||
        (w[0] == 0xFFFF && w[1] == 0xFFFF && w[2] == 0xFFFF)) {
        r.why = "全是同一个值，像是没接好"; return r;
    }
    r.co2_ppm = static_cast<int16_t>(w[0]);
    r.temp_c = -45.0f + 175.0f * static_cast<float>(w[1]) / 65535.0f;
    float rh = -6.0f + 125.0f * static_cast<float>(w[2]) / 65535.0f;
    if (rh < 0.0f) rh = 0.0f;
    if (rh > 100.0f) rh = 100.0f;
    r.rh_pct = rh;
    if (!plausible(r.co2_ppm, r.temp_c, r.rh_pct)) { r.why = "数值超出合理范围"; return r; }
    r.ok = true;
    r.why = "";
    return r;
}

Level nextLevel(Level cur, int ppm, const LevelConfig& c) {
    switch (cur) {
        case Level::Good:
            if (ppm >= c.bad_on) return Level::Bad;
            if (ppm >= c.poor_on) return Level::Poor;
            return Level::Good;
        case Level::Poor:
            if (ppm >= c.bad_on) return Level::Bad;
            if (ppm < c.poor_off) return Level::Good;
            return Level::Poor;
        case Level::Bad:
            if (ppm < c.poor_off) return Level::Good;
            if (ppm < c.bad_off) return Level::Poor;
            return Level::Bad;
    }
    return cur;
}

bool nextDark(bool cur, int adc, const DarkConfig& c) {
    if (cur) return adc <= c.dark_off;  // 天黑状态：要亮过 dark_off 才算天亮
    return adc < c.dark_on;
}

static int clampAdc(int adc) { return adc < 0 ? 0 : (adc > 4095 ? 4095 : adc); }

uint8_t ringBrightness(Level lv, bool dark, int adc) {
    if (dark) {
        // 天黑：只有很差才亮，用最低一档，免得晃眼
        return lv == Level::Bad ? static_cast<uint8_t>(kBrightnessCap / 4) : 0;
    }
    // 白天：亮度随环境光，从上限的 1/4 到上限
    const int lo = kBrightnessCap / 4;
    const int v = lo + (kBrightnessCap - lo) * clampAdc(adc) / 4095;
    return static_cast<uint8_t>(v);
}

Rgb ringColor(Level lv, bool dark, int adc) {
    const uint8_t br = ringBrightness(lv, dark, adc);
    Rgb base = (lv == Level::Good) ? Rgb{0, 255, 0} : Rgb{255, 100, 0};
    return Rgb{static_cast<uint8_t>(base.r * br / 255),
               static_cast<uint8_t>(base.g * br / 255),
               static_cast<uint8_t>(base.b * br / 255)};
}

bool formatLines(const Reading& r, char* l1, char* l2, char* l3, size_t cap) {
    int a, b, c;
    if (!r.ok) {
        a = std::snprintf(l1, cap, "CO2  ---- ppm");
        b = std::snprintf(l2, cap, "T  --.- C");
        c = std::snprintf(l3, cap, "RH --  %%");
    } else {
        a = std::snprintf(l1, cap, "CO2 %5d ppm", r.co2_ppm);
        b = std::snprintf(l2, cap, "T  %4.1f C", static_cast<double>(r.temp_c));
        c = std::snprintf(l3, cap, "RH %3d %%", static_cast<int>(r.rh_pct + 0.5f));
    }
    return a > 0 && b > 0 && c > 0 && static_cast<size_t>(a) < cap &&
           static_cast<size_t>(b) < cap && static_cast<size_t>(c) < cap;
}

}  // namespace air
