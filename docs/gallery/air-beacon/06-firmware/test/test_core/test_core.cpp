#include <unity.h>
#include <cstring>
#include "air_core.h"

using namespace air;

void setUp() {}
void tearDown() {}

// Sensirion 资料里的标准例子：0xBEEF 的校验是 0x92
void test_crc8_known_vector() {
    const uint8_t d[2] = {0xBE, 0xEF};
    TEST_ASSERT_EQUAL_HEX8(0x92, crc8(d, 2));
}

static void putWord(uint8_t* p, uint16_t v) {
    p[0] = v >> 8; p[1] = v & 0xFF; p[2] = crc8(p, 2);
}

void test_parse_good_frame() {
    uint8_t f[9];
    putWord(f, 850);
    putWord(f + 3, 26214);   // 约 25.0 C
    putWord(f + 6, 26738);   // 约 45 %
    Reading r = parseMeasurement(f, 9);
    TEST_ASSERT_TRUE(r.ok);
    TEST_ASSERT_EQUAL_INT(850, r.co2_ppm);
    TEST_ASSERT_FLOAT_WITHIN(0.1f, 25.0f, r.temp_c);
    TEST_ASSERT_FLOAT_WITHIN(0.5f, 45.0f, r.rh_pct);
}

void test_parse_rejects_bad_crc_and_junk() {
    uint8_t f[9];
    putWord(f, 850); putWord(f + 3, 26214); putWord(f + 6, 26738);
    f[5] ^= 0x01;  // 改坏温度的校验
    TEST_ASSERT_FALSE(parseMeasurement(f, 9).ok);

    uint8_t ff[9];
    putWord(ff, 0xFFFF); putWord(ff + 3, 0xFFFF); putWord(ff + 6, 0xFFFF);
    TEST_ASSERT_FALSE(parseMeasurement(ff, 9).ok);  // 校验对，但像是总线卡住

    uint8_t hot[9];
    putWord(hot, 850); putWord(hot + 3, 60000); putWord(hot + 6, 26738);  // 约 115 C
    TEST_ASSERT_FALSE(parseMeasurement(hot, 9).ok);

    TEST_ASSERT_FALSE(parseMeasurement(f, 6).ok);  // 太短
}

void test_level_hysteresis() {
    Level lv = Level::Good;
    lv = nextLevel(lv, 999);  TEST_ASSERT_TRUE(lv == Level::Good);
    lv = nextLevel(lv, 1000); TEST_ASSERT_TRUE(lv == Level::Poor);
    lv = nextLevel(lv, 950);  TEST_ASSERT_TRUE(lv == Level::Poor);  // 回差内不变
    lv = nextLevel(lv, 899);  TEST_ASSERT_TRUE(lv == Level::Good);
    lv = nextLevel(lv, 1600); TEST_ASSERT_TRUE(lv == Level::Bad);
    lv = nextLevel(lv, 1450); TEST_ASSERT_TRUE(lv == Level::Bad);
    lv = nextLevel(lv, 1399); TEST_ASSERT_TRUE(lv == Level::Poor);
}

void test_dark_hysteresis() {
    bool d = false;
    d = nextDark(d, 350); TEST_ASSERT_FALSE(d);
    d = nextDark(d, 299); TEST_ASSERT_TRUE(d);
    d = nextDark(d, 400); TEST_ASSERT_TRUE(d);
    d = nextDark(d, 451); TEST_ASSERT_FALSE(d);
}

void test_ring_color_rules() {
    // 白天空气好：绿色，不超过亮度上限
    Rgb g = ringColor(Level::Good, false, 4095);
    TEST_ASSERT_EQUAL_UINT8(0, g.r);
    TEST_ASSERT_TRUE(g.g > 0 && g.g <= kBrightnessCap);
    // 白天变差：橙色（红多绿少）
    Rgb o = ringColor(Level::Poor, false, 2000);
    TEST_ASSERT_TRUE(o.r > o.g && o.g > 0 && o.b == 0);
    // 越亮的环境灯越亮
    TEST_ASSERT_TRUE(ringBrightness(Level::Good, false, 4000) >
                     ringBrightness(Level::Good, false, 500));
    // 天黑：好、变差都灭；很差才亮
    Rgb n1 = ringColor(Level::Good, true, 100);
    Rgb n2 = ringColor(Level::Poor, true, 100);
    TEST_ASSERT_EQUAL_UINT8(0, n1.r + n1.g + n1.b);
    TEST_ASSERT_EQUAL_UINT8(0, n2.r + n2.g + n2.b);
    Rgb n3 = ringColor(Level::Bad, true, 100);
    TEST_ASSERT_TRUE(n3.r > 0);
}

void test_format_lines() {
    char a[20], b[20], c[20];
    Reading r{true, 850, 23.44f, 45.2f, ""};
    TEST_ASSERT_TRUE(formatLines(r, a, b, c, sizeof a));
    TEST_ASSERT_EQUAL_STRING("CO2   850 ppm", a);
    TEST_ASSERT_EQUAL_STRING("T  23.4 C", b);
    TEST_ASSERT_EQUAL_STRING("RH  45 %", c);
    Reading bad{false, 0, 0, 0, "x"};
    TEST_ASSERT_TRUE(formatLines(bad, a, b, c, sizeof a));
    TEST_ASSERT_EQUAL_STRING("CO2  ---- ppm", a);
}

int main(int, char**) {
    UNITY_BEGIN();
    RUN_TEST(test_crc8_known_vector);
    RUN_TEST(test_parse_good_frame);
    RUN_TEST(test_parse_rejects_bad_crc_and_junk);
    RUN_TEST(test_level_hysteresis);
    RUN_TEST(test_dark_hysteresis);
    RUN_TEST(test_ring_color_rules);
    RUN_TEST(test_format_lines);
    return UNITY_END();
}
