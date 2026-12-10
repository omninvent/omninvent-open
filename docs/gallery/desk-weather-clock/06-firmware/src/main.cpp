// 桌面天气时钟：开机自检程序
// 上电后按三级依次检查：一级只读通信，二级单个部件小动作，三级整机。
// 每项从串口打印一行  [SELFTEST] 名称: OK|FAIL 细节 ，最后打印汇总。
// 屏上同时按顺序画一条条色块：绿 = 通过，红 = 没过（第几条对应第几项，见 selftest.json）。
// 本机没有 RMT 点灯（板上彩色灯不用），所以不需要模拟器跳过开关。

#include <Arduino.h>
#include <SPI.h>
#include <WiFi.h>
#include <Wire.h>
#include <esp_system.h>

#include "clock_core.h"
#include "config.h"
#include "pins.h"

// ---------------- 结果记录 ----------------
static const int MAX_ITEMS = 12;
static bool g_result[MAX_ITEMS];
static int g_items = 0, g_pass = 0, g_fail = 0;
static bool g_lcd_ready = false;

static void lcdDrawResultBars();

static void report(const char* name, bool ok, const String& detail) {
  Serial.printf("[SELFTEST] %s: %s %s\n", name, ok ? "OK" : "FAIL", detail.c_str());
  if (g_items < MAX_ITEMS) g_result[g_items++] = ok;
  if (ok) g_pass++; else g_fail++;
  if (g_lcd_ready) lcdDrawResultBars();
}

// ---------------- 屏（ST7789，只写不读） ----------------
static SPISettings lcdSpi(LCD_SPI_HZ, MSBFIRST, SPI_MODE0);

static void lcdCmd(uint8_t c, const uint8_t* data = nullptr, size_t n = 0) {
  SPI.beginTransaction(lcdSpi);
  digitalWrite(PIN_LCD_CS, LOW);
  digitalWrite(PIN_LCD_DC, LOW);
  SPI.write(c);
  if (n) {
    digitalWrite(PIN_LCD_DC, HIGH);
    SPI.writeBytes(data, n);
  }
  digitalWrite(PIN_LCD_CS, HIGH);
  SPI.endTransaction();
}

static void lcdInit() {
  pinMode(PIN_LCD_CS, OUTPUT);
  pinMode(PIN_LCD_DC, OUTPUT);
  pinMode(PIN_LCD_RST, OUTPUT);
  digitalWrite(PIN_LCD_CS, HIGH);
  SPI.begin(PIN_LCD_SCK, -1, PIN_LCD_MOSI, PIN_LCD_CS);
  digitalWrite(PIN_LCD_RST, HIGH); delay(10);
  digitalWrite(PIN_LCD_RST, LOW);  delay(20);
  digitalWrite(PIN_LCD_RST, HIGH); delay(150);
  lcdCmd(0x01); delay(150);                 // 软复位
  lcdCmd(0x11); delay(120);                 // 退出睡眠
  uint8_t colmod = 0x55; lcdCmd(0x3A, &colmod, 1);  // 每点 16 位色
  uint8_t madctl = 0x00; lcdCmd(0x36, &madctl, 1);  // 竖屏
  lcdCmd(0x21);                             // IPS 屏要反色
  lcdCmd(0x13);                             // 正常显示
  lcdCmd(0x29); delay(20);                  // 开显示
  g_lcd_ready = true;
}

static void lcdFillRect(int x, int y, int w, int h, uint16_t color) {
  uint8_t ca[4] = {(uint8_t)(x >> 8), (uint8_t)x, (uint8_t)((x + w - 1) >> 8), (uint8_t)(x + w - 1)};
  uint8_t ra[4] = {(uint8_t)(y >> 8), (uint8_t)y, (uint8_t)((y + h - 1) >> 8), (uint8_t)(y + h - 1)};
  lcdCmd(0x2A, ca, 4);
  lcdCmd(0x2B, ra, 4);
  static uint8_t line[LCD_WIDTH * 2];
  for (int i = 0; i < w; i++) { line[2 * i] = color >> 8; line[2 * i + 1] = color & 0xFF; }
  SPI.beginTransaction(lcdSpi);
  digitalWrite(PIN_LCD_CS, LOW);
  digitalWrite(PIN_LCD_DC, LOW);
  SPI.write(0x2C);
  digitalWrite(PIN_LCD_DC, HIGH);
  for (int r = 0; r < h; r++) SPI.writeBytes(line, w * 2);
  digitalWrite(PIN_LCD_CS, HIGH);
  SPI.endTransaction();
}

static const uint16_t C_BLACK = 0x0000, C_RED = 0xF800, C_GREEN = 0x07E0, C_BLUE = 0x001F, C_WHITE = 0xFFFF, C_GRAY = 0x4208;

static void lcdDrawResultBars() {
  lcdFillRect(0, 0, LCD_WIDTH, LCD_HEIGHT, C_BLACK);
  for (int i = 0; i < g_items; i++) {
    lcdFillRect(8, 8 + i * 24, LCD_WIDTH - 16, 18, g_result[i] ? C_GREEN : C_RED);
  }
}

// ---------------- 背光 PWM ----------------
static void blBegin() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(PIN_LCD_BL, BL_PWM_FREQ_HZ, BL_PWM_BITS);
#else
  ledcSetup(0, BL_PWM_FREQ_HZ, BL_PWM_BITS);
  ledcAttachPin(PIN_LCD_BL, 0);
#endif
}
static void blSet(int level) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(PIN_LCD_BL, level);
#else
  ledcWrite(0, level);
#endif
}

// ---------------- 串口问答（要人配合的项，一直等，可以重来） ----------------
static bool hostConnected() { return (bool)Serial; }

// 一直等用户输入 y / n / r（r = 再来一遍）。返回 'y' 'n' 'r'
static char askUser(const char* question) {
  while (Serial.available()) Serial.read();
  Serial.printf("[ASK] %s 输入 y=是 n=否 r=再来一遍，然后回车\n", question);
  uint32_t last = millis();
  for (;;) {
    while (Serial.available()) {
      char c = tolower(Serial.read());
      if (c == 'y' || c == 'n' || c == 'r') return c;
    }
    if (millis() - last > 15000) { Serial.printf("[ASK] 还在等你回答：%s\n", question); last = millis(); }
    delay(20);
  }
}

// ---------------- 温湿度传感器 AHT20 ----------------
static bool i2cPresent(uint8_t addr) {
  Wire.beginTransmission(addr);
  return Wire.endTransmission() == 0;
}

static bool ahtInit() {
  if (Wire.requestFrom((uint8_t)TH_I2C_ADDR, (uint8_t)1) != 1) return false;
  uint8_t st = Wire.read();
  if (!(st & 0x08)) {  // 没校准过，发初始化命令
    Wire.beginTransmission(TH_I2C_ADDR);
    Wire.write(0xBE); Wire.write(0x08); Wire.write(0x00);
    if (Wire.endTransmission() != 0) return false;
    delay(10);
  }
  return true;
}

// 读一次。返回 false 表示传感器没应答（总线层面的失败）
static bool ahtReadOnce(uint8_t raw[7]) {
  Wire.beginTransmission(TH_I2C_ADDR);
  Wire.write(0xAC); Wire.write(0x33); Wire.write(0x00);
  if (Wire.endTransmission() != 0) return false;
  delay(TH_MEASURE_WAIT_MS);
  uint32_t t0 = millis();
  for (;;) {
    if (Wire.requestFrom((uint8_t)TH_I2C_ADDR, (uint8_t)7) != 7) return false;
    for (int i = 0; i < 7; i++) raw[i] = Wire.read();
    if (!(raw[0] & 0x80) || millis() - t0 > TH_BUSY_TIMEOUT_MS) return true;  // 超时还忙就交给解码判 Busy
    delay(10);
  }
}

static bool ahtRead(float* t, float* rh) {
  uint8_t raw[7];
  if (!ahtReadOnce(raw)) return false;
  return core::aht20_decode(raw, t, rh) == core::ThResult::Ok;
}

static bool g_sensor_ok = false;

// ================= 一级：只读通信 =================
static void testChip() {
  int checked = 0, bad = 0;
  String model = ESP.getChipModel(); checked++;
  if (model.indexOf("C3") < 0) bad++;
  uint32_t flash = ESP.getFlashChipSize(); checked++;
  if (flash < 4u * 1024 * 1024) bad++;
  uint32_t heap = ESP.getFreeHeap(); checked++;
  if (heap < 100u * 1024) bad++;
  report("主控", bad == 0, String("查了 ") + checked + " 项：型号 " + model + "，存储 " + (flash >> 20) + "MB，空闲内存 " + (heap >> 10) + "KB");
}

static void testLastReset() {
  esp_reset_reason_t r = esp_reset_reason();
  bool ok = (r != ESP_RST_BROWNOUT && r != ESP_RST_PANIC && r != ESP_RST_INT_WDT && r != ESP_RST_TASK_WDT && r != ESP_RST_WDT);
  String why = r == ESP_RST_BROWNOUT ? "上次是电压掉下去重启的：USB 供电或板上稳压不够，整机全开时撑不住"
             : r == ESP_RST_PANIC    ? "上次是程序崩溃重启的"
             : ok                    ? "正常上电或按键复位"
                                     : "上次是看门狗重启的（程序卡住）";
  report("上次重启原因", ok, String("查了 1 项：代码 ") + (int)r + "，" + why);
}

static void testI2cScan() {
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_FREQ_HZ);
  Wire.setTimeOut(I2C_TIMEOUT_MS);
  int probed = 0, round = 0;
  bool found = false;
  String others;
  for (round = 1; round <= I2C_SCAN_TRIES && !found; round++) {
    others = "";
    for (uint8_t a = 0x08; a <= 0x77; a++) {
      probed++;
      if (i2cPresent(a)) {
        if (a == TH_I2C_ADDR) found = true;
        else others += String(" 0x") + String(a, HEX);
      }
    }
    if (!found) delay(I2C_SCAN_GAP_MS);
  }
  round--;
  String d = String("扫了 ") + round + " 轮共 " + probed + " 个地址，";
  if (found) d += "找到 0x38";
  else d += "没找到 0x38（先查 W13、W14 和 3.3 伏、地线；再按接线表量上拉电阻）";
  if (others.length()) d += "，另外应答的地址：" + others;
  report("I2C 总线扫描", found, d);
}

static void testSensorSamples() {
  core::ThStats s;
  if (!ahtInit()) {
    report("温湿度连读", false, "查了 0 次：传感器不应答，没法读");
    return;
  }
  for (int i = 0; i < TH_SAMPLES; i++) {
    uint8_t raw[7];
    if (!ahtReadOnce(raw)) {
      core::th_add_no_reply(s);
      if (s.no_reply >= 5 && s.ok == 0) break;  // 一开始就连着不回，不再白等
      continue;
    }
    float t = 0, rh = 0;
    core::ThResult r = core::aht20_decode(raw, &t, &rh);
    core::th_add(s, r, t, rh);
    if (i % 50 == 49) Serial.printf("[INFO] 温湿度已读 %d/%d 次\n", i + 1, TH_SAMPLES);
  }
  g_sensor_ok = core::th_pass(s);
  String d = String("查了 ") + s.total + " 次，正确 " + s.ok + "，没应答 " + s.no_reply + "，校验错 " + s.bad_crc +
             "，一直忙 " + s.busy + "，数不合理 " + s.out_of_range + "，乱跳 " + s.jumps;
  if (s.ok) d += String("；温度 ") + String(s.t_min, 1) + "~" + String(s.t_max, 1) + "℃，湿度 " + String(s.rh_min, 1) + "~" + String(s.rh_max, 1) + "%";
  report("温湿度连读", g_sensor_ok, d);
}

static void testWifiScan() {
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  delay(100);
  int n = WiFi.scanNetworks();  // 自带超时，约几秒
  int best = -127;
  for (int i = 0; i < n; i++) best = max(best, (int)WiFi.RSSI(i));
  bool ok = n > 0;
  String d = ok ? String("扫到 ") + n + " 个网络，最强信号 " + best + " dBm"
                : String("查了 0 个网络：一个都没扫到（返回 ") + n + "）。附近确实有 Wi-Fi 的话，是天线或射频的问题";
  WiFi.scanDelete();
  report("Wi-Fi 收信", ok, d);
}

// ================= 二级：单个部件小动作 =================
static void testLcdColors() {
  lcdInit();
  blBegin();
  blSet(255);
  for (int pass = 0;; pass++) {
    const uint16_t cols[3] = {C_RED, C_GREEN, C_BLUE};
    for (int i = 0; i < 3; i++) { lcdFillRect(0, 0, LCD_WIDTH, LCD_HEIGHT, cols[i]); delay(1000); }
    lcdFillRect(0, 0, LCD_WIDTH, LCD_HEIGHT, C_GRAY);
    if (!hostConnected()) {
      report("屏 红绿蓝", false, "已发出 3 屏颜色，但没接电脑，没人确认看到没有");
      return;
    }
    char a = askUser("屏上是不是依次整屏红、绿、蓝，没有花屏、没有缺块？");
    if (a == 'r') continue;
    report("屏 红绿蓝", a == 'y', a == 'y' ? "查了 3 种颜色，你确认都对" : "你说颜色不对或花屏：先查 W7、W8、W10，再查 W9、W11");
    return;
  }
}

static void testBacklight() {
  for (;;) {
    for (int k = 0; k < 2; k++) {
      for (int v = 0; v <= 255; v += 5) { blSet(v); delay(15); }
      for (int v = 255; v >= 0; v -= 5) { blSet(v); delay(15); }
    }
    blSet(255);
    if (!hostConnected()) {
      report("背光调光", false, "已让背光暗亮变了 2 遍，但没接电脑，没人确认");
      return;
    }
    char a = askUser("背光是不是慢慢变亮又变暗了两遍（不是只会全亮全灭）？");
    if (a == 'r') continue;
    report("背光调光", a == 'y', a == 'y' ? "查了 2 遍渐变，你确认能调光" : "背光不能渐变：这个脚不吃调光，以后只做开关，夜里没法调暗");
    return;
  }
}

// ================= 三级：整机 =================
static void testFullLoad() {
  // 屏全白、背光全亮、Wi-Fi 扫描、传感器连读，同时进行。电压撑不住会直接重启，下次开机的“上次重启原因”会报出来
  lcdFillRect(0, 0, LCD_WIDTH, LCD_HEIGHT, C_WHITE);
  blSet(255);
  int scans = 0, reads = 0, goodReads = 0;
  for (int i = 0; i < 3; i++) {
    WiFi.scanNetworks(true);  // 后台扫，不卡住
    uint32_t t0 = millis();
    while (WiFi.scanComplete() == WIFI_SCAN_RUNNING && millis() - t0 < 8000) {
      float t, rh;
      reads++;
      if (ahtRead(&t, &rh)) goodReads++;
    }
    if (WiFi.scanComplete() >= 0) scans++;
    WiFi.scanDelete();
  }
  bool ok = scans == 3 && (!g_sensor_ok || goodReads == reads) && reads > 0;
  report("整机全开", ok, String("查了 ") + (scans + reads) + " 项：屏全白背光全亮时 Wi-Fi 扫描完成 " + scans + "/3 次，传感器读对 " + goodReads + "/" + reads +
                         " 次，没有掉电重启" + (g_sensor_ok ? "" : "（传感器前面就没过，这里不算它）"));
}

static void testBreath() {
  if (!g_sensor_ok) { report("哈气测湿度", false, "查了 0 次：传感器前面没过，跳过"); return; }
  if (!hostConnected()) { report("哈气测湿度", false, "查了 0 次：没接电脑，没人来哈气"); return; }
  float t, rh0 = 0;
  if (!ahtRead(&t, &rh0)) { report("哈气测湿度", false, "查了 0 次：起始读数没读到"); return; }
  while (Serial.available()) Serial.read();
  Serial.printf("[ASK] 对着传感器哈一口气。现在湿度 %.1f%%，涨 %.0f 个百分点就算过。会一直等；输入 s 回车可以放弃\n", rh0, BREATH_RISE_RH);
  int reads = 0;
  uint32_t last = millis();
  for (;;) {
    float rh;
    if (ahtRead(&t, &rh)) {
      reads++;
      if (rh - rh0 >= BREATH_RISE_RH) {
        report("哈气测湿度", true, String("查了 ") + reads + " 次，湿度从 " + String(rh0, 1) + "% 涨到 " + String(rh, 1) + "%");
        return;
      }
    }
    while (Serial.available()) {
      if (tolower(Serial.read()) == 's') {
        report("哈气测湿度", false, String("你放弃了，查了 ") + reads + " 次，湿度没涨够 " + String(BREATH_RISE_RH, 0) + " 个百分点");
        return;
      }
    }
    if (millis() - last > 15000) { Serial.println("[ASK] 还在等你哈气（输入 s 放弃）"); last = millis(); }
    delay(200);
  }
}

void setup() {
  Serial.begin(115200);
  uint32_t t0 = millis();
  while (!Serial && millis() - t0 < SERIAL_WAIT_MS) delay(10);  // 等电脑串口，最多 3 秒
  delay(200);
  Serial.println();
  Serial.println("[SELFTEST] 开始：桌面天气时钟自检");

  Serial.println("[SELFTEST] ---- 第一级：只读通信 ----");
  testChip();
  testLastReset();
  testI2cScan();
  testSensorSamples();
  testWifiScan();

  Serial.println("[SELFTEST] ---- 第二级：单个部件小动作 ----");
  testLcdColors();
  lcdDrawResultBars();
  testBacklight();

  Serial.println("[SELFTEST] ---- 第三级：整机 ----");
  testFullLoad();
  testBreath();

  Serial.printf("[SELFTEST] 汇总: 通过 %d 项，失败 %d 项\n", g_pass, g_fail);
  lcdDrawResultBars();
}

void loop() {
  delay(1000);
}
