// 桌面空气小灯塔 —— 上电自检程序
// 一行一项：[SELFTEST] 名称: OK|FAIL 细节；最后一行汇总。
// 三级：第 1 级只读通信；第 2 级单个器件小动作（灯一颗一颗低亮度点）；第 3 级整机串起来跑一遍。
// 所有等外设回话的地方都有超时，外设不在也会往下走。
// 要人配合的测试（遮光、长时间采样）放在自检之后的串口菜单里，一直等，不限时。

#ifndef SIM_SKIP_RMT
#define SIM_SKIP_RMT 0
#endif

#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>
#include <Adafruit_NeoPixel.h>
#include "pins.h"
#include "air_core.h"

// 模拟器版本同时往芯片串口 0 打一份（真机上串口 0 的发脚 GPIO21 接着屏幕复位，不能用）
#ifndef LOG_ALSO_UART0
#define LOG_ALSO_UART0 SIM_SKIP_RMT
#endif

// ---------- 二氧化碳模块（STCC4）通信参数 ----------
// 地址和命令按 Sensirion STCC4 资料写；interface.json 里地址是 unknown，所以先扫描总线。
// 到货后对照数据手册核对一遍这几个数。
static const uint8_t STCC4_ADDR_A = 0x64;
static const uint8_t STCC4_ADDR_B = 0x65;
static const uint16_t CMD_GET_PRODUCT_ID = 0x365B;   // 回 18 字节（6 组 2 字节 + 校验）
static const uint16_t CMD_START_CONT = 0x218B;
static const uint16_t CMD_STOP_CONT = 0x3F86;
static const uint16_t CMD_READ_MEAS = 0xEC05;        // 回 12 字节：CO2、温度、湿度、状态

static U8G2_SH1106_128X64_NONAME_F_4W_SW_SPI oled(U8G2_R0, PIN_OLED_CLK, PIN_OLED_DIN,
                                                 PIN_OLED_CS, PIN_OLED_DC, PIN_OLED_RST);
static Adafruit_NeoPixel ring(RING_LED_COUNT, PIN_RING_DIN, NEO_GRB + NEO_KHZ800);

static int passCount = 0, failCount = 0;
static bool oledReady = false;
static String oledLog[6];
static int oledLines = 0;
static uint8_t co2Addr = 0;  // 0 = 没找到

// ---------- 输出 ----------
static void logLine(const String& s) {
    Serial.println(s);
#if LOG_ALSO_UART0
    Serial0.println(s);
#endif
}

static void oledShow(const String& line) {
    if (!oledReady) return;
    if (oledLines < 6) {
        oledLog[oledLines++] = line;
    } else {
        for (int i = 0; i < 5; ++i) oledLog[i] = oledLog[i + 1];
        oledLog[5] = line;
    }
    oled.clearBuffer();
    oled.setFont(u8g2_font_6x10_tf);
    for (int i = 0; i < oledLines; ++i) oled.drawStr(0, 10 + i * 10, oledLog[i].c_str());
    oled.sendBuffer();
}

// name：串口用的中文名；shortName：屏上用的英文短名（屏上字库没有中文）
static void report(int level, const char* name, const char* shortName, bool ok,
                   const String& detail) {
    if (ok) ++passCount; else ++failCount;
    logLine(String("[SELFTEST] ") + name + ": " + (ok ? "OK " : "FAIL ") + detail +
            " (第" + level + "级)");
    oledShow(String(shortName) + (ok ? " OK" : " FAIL"));
}

// ---------- I2C 小工具（都带超时） ----------
static bool i2cCmd(uint8_t addr, uint16_t cmd) {
    Wire.beginTransmission(addr);
    Wire.write(static_cast<uint8_t>(cmd >> 8));
    Wire.write(static_cast<uint8_t>(cmd & 0xFF));
    return Wire.endTransmission() == 0;
}

static bool i2cRead(uint8_t addr, uint8_t* buf, size_t n) {
    size_t got = Wire.requestFrom(static_cast<int>(addr), static_cast<int>(n));
    if (got != n) {
        while (Wire.available()) Wire.read();
        return false;
    }
    for (size_t i = 0; i < n; ++i) buf[i] = Wire.read();
    return true;
}

static bool wordsCrcOk(const uint8_t* buf, size_t n) {
    for (size_t i = 0; i + 2 < n; i += 3)
        if (air::crc8(buf + i, 2) != buf[i + 2]) return false;
    return true;
}

// ---------- 第 1 级：只读通信 ----------
static void testChip() {
    String d = String("芯片 ") + ESP.getChipModel() + " 版本 " + ESP.getChipRevision() +
               "，内存剩 " + ESP.getFreeHeap() + " 字节，查了 1 项";
    report(1, "主控芯片", "MCU", ESP.getFreeHeap() > 0, d);
}

static void testCoreLogic() {
    // 用固定的例子把核心逻辑过一遍（和电脑上的测试同一套）
    int checked = 0, bad = 0;
    const uint8_t v[2] = {0xBE, 0xEF};
    ++checked; if (air::crc8(v, 2) != 0x92) ++bad;
    air::Level lv = air::nextLevel(air::Level::Good, 1200);
    ++checked; if (lv != air::Level::Poor) ++bad;
    ++checked; if (air::ringColor(air::Level::Good, true, 0).g != 0) ++bad;
    report(1, "核心逻辑", "Logic", checked > 0 && bad == 0,
           String("查了 ") + checked + " 项，错 " + bad + " 项");
}

static void testI2cScan() {
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, 100000);
    Wire.setTimeOut(50);
    // 刚上电的模块头几秒可能不应答：最多扫 5 轮，每轮间隔 700 毫秒，约 3 秒
    const int rounds = 5;
    const uint32_t deadline = millis() + 6000;  // 总线异常时整个扫描最多 6 秒
    int scanned = 0, found = 0, roundUsed = 0;
    uint8_t firstFound = 0;
    bool timedOut = false;
    String list;
    for (int r = 0; r < rounds && found == 0 && !timedOut; ++r) {
        roundUsed = r + 1;
        if (r > 0) delay(700);
        for (uint8_t a = 0x08; a <= 0x77; ++a) {
            if ((int32_t)(millis() - deadline) > 0) { timedOut = true; break; }
            ++scanned;
            Wire.beginTransmission(a);
            if (Wire.endTransmission() == 0) {
                ++found;
                if (!firstFound) firstFound = a;
                char buf[8];
                snprintf(buf, sizeof buf, "0x%02X ", a);
                list += buf;
                if (a == STCC4_ADDR_A || a == STCC4_ADDR_B) co2Addr = a;
            }
        }
    }
    // 地址不是资料里的两个之一时，总线上只接了它一个，就先当它是
    if (found > 0 && co2Addr == 0) co2Addr = firstFound;
    if (timedOut) list += "（扫描超时，总线可能被拉住）";
    String d = String("扫了 ") + roundUsed + " 轮共 " + scanned + " 个地址，找到 " + found +
               " 个" + (found ? (": " + list) : ("（没找到：查 W08/W09/W17/W18 和上拉电阻）" + list));
    report(1, "I2C 总线扫描", "I2C scan", found > 0 && scanned > 0, d);
}

// 连续读产品编号 N 次：每次都要校验对、而且和第一次一样。样本少了查不出偶发错。
static int co2IdRepeats = 2000;
static void testCo2Id() {
    if (co2Addr == 0) {
        report(1, "二氧化碳模块通信", "CO2 link", false, "总线上没找到模块，跳过，查了 0 次");
        return;
    }
    i2cCmd(co2Addr, CMD_STOP_CONT);  // 万一上次停在连续测量里
    delay(1300);
    uint8_t first[18], buf[18];
    int ok = 0, nack = 0, crcBad = 0, diff = 0, tried = 0;
    bool haveFirst = false;
    for (int i = 0; i < co2IdRepeats; ++i) {
        ++tried;
        if (!i2cCmd(co2Addr, CMD_GET_PRODUCT_ID)) { ++nack; }
        else {
            delay(1);
            if (!i2cRead(co2Addr, buf, 18)) ++nack;
            else if (!wordsCrcOk(buf, 18)) ++crcBad;
            else if (!haveFirst) { memcpy(first, buf, 18); haveFirst = true; ++ok; }
            else if (memcmp(first, buf, 18) != 0) ++diff;
            else ++ok;
        }
        if (i == 19 && ok == 0) break;  // 头 20 次一次都不通，不再浪费时间
    }
    char idb[24] = "unknown";
    if (haveFirst)
        snprintf(idb, sizeof idb, "%02X%02X%02X%02X", first[0], first[1], first[3], first[4]);
    String d = String("地址 0x") + String(co2Addr, HEX) + "，读产品编号 " + tried + " 次：对 " +
               ok + "，不应答 " + nack + "，校验错 " + crcBad + "，前后不一致 " + diff +
               "；编号 " + idb;
    report(1, "二氧化碳模块通信", "CO2 link", tried > 0 && ok == tried, d);
}

static void testLightAdc() {
    analogReadResolution(12);
    const int n = 200;
    long sum = 0;
    int mn = 4095, mx = 0;
    for (int i = 0; i < n; ++i) {
        int v = analogRead(PIN_LIGHT_ADC);
        sum += v;
        if (v < mn) mn = v;
        if (v > mx) mx = v;
        delayMicroseconds(500);
    }
    int avg = static_cast<int>(sum / n);
    // 读数贴着顶（4095）多半是信号线碰了 3.3V；跳得很厉害多半是线没接、脚悬空
    bool ok = n > 0 && avg < 4080 && (mx - mn) < 400;
    String d = String("读了 ") + n + " 次，平均 " + avg + "，最小 " + mn + "，最大 " + mx;
    if (!ok) d += (avg >= 4080) ? "（贴满量程，查 W19 是否碰到 3.3V）" : "（跳得太厉害，查 W10/W11/W19）";
    else if (avg < 20) d += "（很暗；遮光测试请在菜单里做）";
    report(1, "光线传感器", "Light", ok, d);
}

// ---------- 第 2 级：单个器件小动作 ----------
static void oledInit() {
    if (oledReady) return;
    oled.begin();
    oledReady = true;
    oled.setContrast(128);
    oledShow("SELFTEST");
}

static void testOled() {
    // SPI 屏只收不回，程序没法知道屏亮没亮；这里只确认画面发出去了，要人眼看
    report(2, "屏幕", "OLED", true,
           "已发 1 帧，128x64，查了 1 项；屏只收不回，请看屏上有没有 SELFTEST 字样");
}

static void testRing() {
#if SIM_SKIP_RMT
    report(2, "灯圈", "Ring", false, "模拟器里跳过");
#else
    ring.begin();
    ring.setBrightness(255);  // 颜色值自己压低，不靠库里的整体亮度
    ring.clear();
    ring.show();
    int lit = 0;
    // 一颗一颗点，低亮度绿色，每颗 150 毫秒，不同时全亮
    for (int i = 0; i < RING_LED_COUNT; ++i) {
        ring.clear();
        ring.setPixelColor(i, ring.Color(0, 16, 0));
        ring.show();
        ++lit;
        delay(150);
    }
    ring.clear();
    ring.show();
    report(2, "灯圈", "Ring", lit == RING_LED_COUNT,
           String("逐颗点亮 ") + lit + " 颗（低亮度绿）；灯不回话，请看是否 12 颗依次亮过");
#endif
}

// ---------- 第 3 级：整机串起来 ----------
static bool readCo2Once(air::Reading& out, uint32_t timeoutMs) {
    uint32_t t0 = millis();
    while (millis() - t0 < timeoutMs) {
        delay(1100);  // 连续测量约 1 秒出一个数
        uint8_t buf[12];
        if (i2cCmd(co2Addr, CMD_READ_MEAS)) {
            delay(1);
            if (i2cRead(co2Addr, buf, 12)) {
                out = air::parseMeasurement(buf, 12);
                return true;
            }
        }
    }
    return false;
}

static void testWholeSystem() {
    if (co2Addr == 0) {
        report(3, "整机一遍", "System", false, "没有二氧化碳模块，跳过，查了 0 次");
        return;
    }
    i2cCmd(co2Addr, CMD_START_CONT);
    const int want = 5;
    int got = 0, good = 0;
    air::Reading last{false, 0, 0, 0, "没读到"};
    for (int i = 0; i < want; ++i) {
        air::Reading r;
        if (!readCo2Once(r, 4000)) break;  // 4 秒没回就算这次没读到
        ++got;
        if (r.ok) ++good;
        last = r;
    }
    int adc = analogRead(PIN_LIGHT_ADC);
    bool dark = air::nextDark(false, adc);
    air::Level lv = last.ok ? air::nextLevel(air::Level::Good, last.co2_ppm) : air::Level::Good;
    air::Rgb c = air::ringColor(lv, dark, adc);
    char l1[20], l2[20], l3[20];
    air::formatLines(last, l1, l2, l3, sizeof l1);
    if (oledReady) {
        oled.clearBuffer();
        oled.setFont(u8g2_font_7x14_tf);
        oled.drawStr(0, 16, l1);
        oled.drawStr(0, 36, l2);
        oled.drawStr(0, 56, l3);
        oled.sendBuffer();
    }
#if !SIM_SKIP_RMT
    ring.fill(ring.Color(c.r, c.g, c.b));
    ring.show();
#endif
    String d = String("读数 ") + got + "/" + want + " 次，合理 " + good + " 次；" + l1 + "，" +
               l2 + "，" + l3 + "；光线 " + adc + (dark ? "（暗）" : "（亮）") + "，灯色 R" +
               c.r + " G" + c.g + " B" + c.b;
    if (got > 0 && good < got) d += String("；不合理原因：") + last.why;
    report(3, "整机一遍", "System", got == want && good == got, d);
}

// ---------- 自检之后的串口菜单（要人配合的，都一直等） ----------
static void printMenu() {
    logLine("[MENU] 输入字母后回车：L=二氧化碳长测 2000 次  D=遮光测试  R=灯圈再点一遍  S=重跑自检");
}

static void longCo2Test() {
    if (co2Addr == 0) { logLine("[LONG] 没找到二氧化碳模块"); return; }
    // 连续测量约 1 秒 1 个数，2000 次约 37 分钟。随时输入任意字母停止。
    logLine("[LONG] 开始，约 37 分钟，输入任意字母停止");
    i2cCmd(co2Addr, CMD_START_CONT);
    int got = 0, good = 0, miss = 0;
    for (int i = 0; i < 2000; ++i) {
        if (Serial.available()) { while (Serial.available()) Serial.read(); break; }
        air::Reading r;
        if (readCo2Once(r, 4000)) { ++got; if (r.ok) ++good; } else ++miss;
        if ((i + 1) % 100 == 0)
            logLine(String("[LONG] 已读 ") + (i + 1) + "：合理 " + good + "，不合理 " + (got - good) +
                    "，没回 " + miss);
    }
    logLine(String("[LONG] 结束：读 ") + (got + miss) + " 次，合理 " + good + "，不合理 " +
            (got - good) + "，没回 " + miss + ((got > 0 && good == got && miss == 0) ? "，通过" : "，有问题"));
}

static void darkTest() {
    int base = analogRead(PIN_LIGHT_ADC);
    logLine(String("[DARK] 现在 ") + base + "。请用手完全遮住光线传感器的小孔，会一直等；输入任意字母放弃");
    while (true) {
        if (Serial.available()) { while (Serial.available()) Serial.read(); logLine("[DARK] 放弃"); return; }
        int v = analogRead(PIN_LIGHT_ADC);
        if (v < base / 2 || (base < 50 && v < 10)) {
            logLine(String("[DARK] 通过：从 ") + base + " 降到 " + v);
            return;
        }
        delay(100);
    }
}

static void runSelftest() {
    passCount = failCount = 0;
    logLine("[SELFTEST] 开始（第1级只读通信 / 第2级单个器件小动作 / 第3级整机）");
    oledInit();  // 先把屏点起来，后面每一项都同时显示在屏上
    // 第 1 级
    testChip();
    testCoreLogic();
    testI2cScan();
    testCo2Id();
    testLightAdc();
    // 第 2 级
    testOled();
    testRing();
    // 第 3 级
    testWholeSystem();
    String sum = String("[SELFTEST] 汇总: 通过 ") + passCount + " 项，失败 " + failCount + " 项";
    logLine(sum);
    oledShow(String("PASS ") + passCount + " FAIL " + failCount);
}

void setup() {
    Serial.begin(115200);
#if LOG_ALSO_UART0
    Serial0.begin(115200);
#endif
    uint32_t t0 = millis();
    while (!Serial && millis() - t0 < 3000) delay(10);  // 等电脑打开串口，最多 3 秒
    delay(300);
    runSelftest();
    printMenu();
}

void loop() {
    if (Serial.available()) {
        char ch = toupper(Serial.read());
        while (Serial.available()) Serial.read();
        if (ch == 'L') longCo2Test();
        else if (ch == 'D') darkTest();
        else if (ch == 'R') testRing();
        else if (ch == 'S') runSelftest();
        else return;
        printMenu();
    }
    delay(20);
}
