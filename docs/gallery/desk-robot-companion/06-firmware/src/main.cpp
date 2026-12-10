// 桌面机器人伙伴 · 上电自检
// 第一级（自动）：只读、只发不动 —— 主控、引脚表、上次重启原因、屏幕、两个麦克风、舵机信号通道。
// 第二级（要你配合）：一次只动一个舵机，中位附近 ±10°，慢慢动，然后松开。
// 第三级（要你配合）：整机 —— 眨眼、听声音、转头看过去。
// 引脚一律用 include/pins.h 里的名字。

#ifndef SIM_SKIP_RMT
#define SIM_SKIP_RMT 0   // 本机没有 RMT 灯带，这个开关不起作用，留着给检查用
#endif

#include <Arduino.h>
#include <SPI.h>
#include <driver/i2s_std.h>
#include <esp_system.h>

#include "audio.h"
#include "face.h"
#include "motion.h"
#include "pincheck.h"
#include "pins.h"

using namespace core;

// ---------------- 参数 ----------------
static const uint32_t SAMPLE_RATE = 48000;     // 48kHz，两麦间距小，采样率高才分得清左右
static const double MIC_SPACING_M = 0.058;     // 两麦间距，按第 5 步结构图（左右内壁各 29mm）
static const bool MIC_SWAP_LR = false;         // 第三级发现左右反了就改成 true
static const size_t MIC_CHUNK_FRAMES = 4096;   // 每块 4096 帧
static const int MIC_CHUNKS = 12;              // 共约 49000 个样本/路，约 1 秒
static const int MIC_RETRIES = 3;              // 刚上电麦克风可能还没准备好，重试 3 次
static const uint32_t I2S_READ_TIMEOUT_MS = 100;
static const uint32_t LCD_SPI_HZ = 20000000;   // 线穿过脖子约 20cm，不用太快
static const int LCD_W = 240, LCD_H = 280, LCD_Y_OFFSET = 20;
static const uint8_t SERVO_BITS = 14;
static const int SERVO_CH[JOINT_COUNT] = {0, 1, 2, 3};
static const int SERVO_PIN[JOINT_COUNT] = {PIN_PAN_PWM, PIN_TILT_PWM, PIN_FIN_L_PWM, PIN_FIN_R_PWM};
static const char* SERVO_NAME[JOINT_COUNT] = {"转头", "点头", "左鳍", "右鳍"};
static const int BL_CH = 4;

static const PinEntry PIN_LIST[] = {
    {"PAN_PWM", PIN_PAN_PWM, true},   {"TILT_PWM", PIN_TILT_PWM, true}, {"FIN_L_PWM", PIN_FIN_L_PWM, true},
    {"FIN_R_PWM", PIN_FIN_R_PWM, true}, {"LCD_MOSI", PIN_LCD_MOSI, true}, {"LCD_SCLK", PIN_LCD_SCLK, true},
    {"LCD_CS", PIN_LCD_CS, true},     {"LCD_DC", PIN_LCD_DC, true},     {"LCD_RST", PIN_LCD_RST, true},
    {"LCD_BL", PIN_LCD_BL, true},     {"I2S_BCLK", PIN_I2S_BCLK, true}, {"I2S_WS", PIN_I2S_WS, true},
    {"I2S_DATA", PIN_I2S_DATA, false},
};
static const size_t PIN_COUNT = sizeof(PIN_LIST) / sizeof(PIN_LIST[0]);

// ---------------- 结果记录 ----------------
static int g_pass = 0, g_fail = 0, g_row = 0;
static bool g_lcd_ready = false;
static bool g_i2s_ready = false;
static bool g_servo_ready = false;

static void lcd_line(const char* label, bool ok);

static void report(const char* name, const char* lcd_label, bool ok, const String& detail) {
  Serial.printf("[SELFTEST] %s: %s %s\n", name, ok ? "OK" : "FAIL", detail.c_str());
  if (ok) g_pass++; else g_fail++;
  lcd_line(lcd_label, ok);
}

// ---------------- 舵机 PWM（兼容新旧两版 Arduino 核心）----------------
static bool pwm_setup(int ch, int pin, uint32_t freq, uint8_t bits) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  (void)ch;
  return ledcAttach(pin, freq, bits);
#else
  uint32_t f = ledcSetup(ch, freq, bits);
  ledcAttachPin(pin, ch);
  return f != 0;
#endif
}
static void pwm_write(int ch, int pin, uint32_t duty) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  (void)ch;
  ledcWrite(pin, duty);
#else
  (void)pin;
  ledcWrite(ch, duty);
#endif
}
static void servo_release(int j) { pwm_write(SERVO_CH[j], SERVO_PIN[j], 0); }  // 停发信号 = 松开
static void servo_write_deg(int j, float deg) {
  float d = clamp_angle((Joint)j, deg);
  pwm_write(SERVO_CH[j], SERVO_PIN[j], pulse_to_duty(angle_to_pulse_us(d), SERVO_BITS));
}

// ---------------- 屏幕 ST7789（只发不收：屏没有接回读线）----------------
static SPIClass g_spi(VSPI);
static size_t g_lcd_cmds = 0;

static void lcd_cmd(uint8_t c, const uint8_t* data = nullptr, size_t n = 0) {
  g_spi.beginTransaction(SPISettings(LCD_SPI_HZ, MSBFIRST, SPI_MODE0));
  digitalWrite(PIN_LCD_CS, LOW);
  digitalWrite(PIN_LCD_DC, LOW);
  g_spi.write(c);
  if (n) {
    digitalWrite(PIN_LCD_DC, HIGH);
    for (size_t i = 0; i < n; ++i) g_spi.write(data[i]);
  }
  digitalWrite(PIN_LCD_CS, HIGH);
  g_spi.endTransaction();
  g_lcd_cmds++;
}

static void lcd_fill(int x, int y, int w, int h, uint16_t color) {
  if (!g_lcd_ready || w <= 0 || h <= 0) return;
  uint16_t x1 = x + w - 1, y0 = y + LCD_Y_OFFSET, y1 = y0 + h - 1;
  uint8_t ca[4] = {(uint8_t)(x >> 8), (uint8_t)x, (uint8_t)(x1 >> 8), (uint8_t)x1};
  uint8_t ra[4] = {(uint8_t)(y0 >> 8), (uint8_t)y0, (uint8_t)(y1 >> 8), (uint8_t)y1};
  lcd_cmd(0x2A, ca, 4);
  lcd_cmd(0x2B, ra, 4);
  g_spi.beginTransaction(SPISettings(LCD_SPI_HZ, MSBFIRST, SPI_MODE0));
  digitalWrite(PIN_LCD_CS, LOW);
  digitalWrite(PIN_LCD_DC, LOW);
  g_spi.write(0x2C);
  digitalWrite(PIN_LCD_DC, HIGH);
  for (uint32_t i = 0, n = (uint32_t)w * h; i < n; ++i) g_spi.write16(color);
  digitalWrite(PIN_LCD_CS, HIGH);
  g_spi.endTransaction();
}

// 5x7 小字库，只有屏上要用的字符
static const char FONT_CHARS[] = "0123456789:ABCDEFGHIJKLMNOPQRSTUVWXYZ/-";
static const uint8_t FONT[][5] = {
    {0x3E, 0x51, 0x49, 0x45, 0x3E}, {0x00, 0x42, 0x7F, 0x40, 0x00}, {0x42, 0x61, 0x51, 0x49, 0x46},
    {0x21, 0x41, 0x45, 0x4B, 0x31}, {0x18, 0x14, 0x12, 0x7F, 0x10}, {0x27, 0x45, 0x45, 0x45, 0x39},
    {0x3C, 0x4A, 0x49, 0x49, 0x30}, {0x01, 0x71, 0x09, 0x05, 0x03}, {0x36, 0x49, 0x49, 0x49, 0x36},
    {0x06, 0x49, 0x49, 0x29, 0x1E}, {0x00, 0x36, 0x36, 0x00, 0x00}, {0x7E, 0x11, 0x11, 0x11, 0x7E},
    {0x7F, 0x49, 0x49, 0x49, 0x36}, {0x3E, 0x41, 0x41, 0x41, 0x22}, {0x7F, 0x41, 0x41, 0x22, 0x1C},
    {0x7F, 0x49, 0x49, 0x49, 0x41}, {0x7F, 0x09, 0x09, 0x01, 0x01}, {0x3E, 0x41, 0x41, 0x51, 0x32},
    {0x7F, 0x08, 0x08, 0x08, 0x7F}, {0x00, 0x41, 0x7F, 0x41, 0x00}, {0x20, 0x40, 0x41, 0x3F, 0x01},
    {0x7F, 0x08, 0x14, 0x22, 0x41}, {0x7F, 0x40, 0x40, 0x40, 0x40}, {0x7F, 0x02, 0x04, 0x02, 0x7F},
    {0x7F, 0x04, 0x08, 0x10, 0x7F}, {0x3E, 0x41, 0x41, 0x41, 0x3E}, {0x7F, 0x09, 0x09, 0x09, 0x06},
    {0x3E, 0x41, 0x51, 0x21, 0x5E}, {0x7F, 0x09, 0x19, 0x29, 0x46}, {0x46, 0x49, 0x49, 0x49, 0x31},
    {0x01, 0x01, 0x7F, 0x01, 0x01}, {0x3F, 0x40, 0x40, 0x40, 0x3F}, {0x1F, 0x20, 0x40, 0x20, 0x1F},
    {0x7F, 0x20, 0x18, 0x20, 0x7F}, {0x63, 0x14, 0x08, 0x14, 0x63}, {0x03, 0x04, 0x78, 0x04, 0x03},
    {0x61, 0x51, 0x49, 0x45, 0x43}, {0x20, 0x10, 0x08, 0x04, 0x02}, {0x08, 0x08, 0x08, 0x08, 0x08},
};

static void lcd_text(int x, int y, const char* s, uint16_t fg, int scale) {
  for (; *s; ++s, x += 6 * scale) {
    const char* p = strchr(FONT_CHARS, *s);
    if (!p || *s == 0) continue;  // 空格或没有的字
    const uint8_t* g = FONT[p - FONT_CHARS];
    for (int cx = 0; cx < 5; ++cx)
      for (int cy = 0; cy < 7; ++cy)
        if (g[cx] & (1 << cy)) lcd_fill(x + cx * scale, y + cy * scale, scale, scale, fg);
  }
}

static void lcd_line(const char* label, bool ok) {
  if (!g_lcd_ready) return;
  int y = 30 + g_row * 26;
  g_row++;
  if (y + 24 > LCD_H - 10) return;
  lcd_fill(24, y, 14, 20, ok ? 0x07E0 : 0xF800);  // 绿=通过 红=失败
  lcd_text(46, y + 3, label, 0xFFFF, 2);
}

static void lcd_clear(uint16_t c) { lcd_fill(0, 0, LCD_W, LCD_H, c); }

// ---------------- 第一级各项 ----------------
static void check_chip() {
  uint32_t heap = ESP.getFreeHeap();
  uint32_t flash = ESP.getFlashChipSize();
  uint32_t mhz = ESP.getCpuFreqMHz();
  int checked = 3;
  bool ok = heap > 100000 && flash >= 4u * 1024 * 1024 && mhz >= 160;
  report("主控", "CHIP", ok,
         String("查了 ") + checked + " 项：空闲内存 " + heap + " 字节，存储 " + (flash / 1048576) + "MB，主频 " + mhz +
             "MHz");
}

static void check_pin_table() {
  PinReport r = check_pins(PIN_LIST, PIN_COUNT);
  bool ok = r.checked > 0 && r.problems == 0;
  report("引脚表", "PINS", ok,
         String("查了 ") + (unsigned)r.checked + " 个脚，问题 " + (unsigned)r.problems +
             (r.problems ? String("：") + r.detail.c_str() : String("")));
}

static void check_reset_reason() {
  esp_reset_reason_t why = esp_reset_reason();
  bool ok = why != ESP_RST_BROWNOUT && why != ESP_RST_PANIC && why != ESP_RST_INT_WDT &&
            why != ESP_RST_TASK_WDT && why != ESP_RST_WDT;
  const char* txt = "其他";
  switch (why) {
    case ESP_RST_POWERON: txt = "刚插电"; break;
    case ESP_RST_SW: txt = "程序重启"; break;
    case ESP_RST_EXT: txt = "按了复位键"; break;
    case ESP_RST_BROWNOUT: txt = "电压掉下去了（舵机抽电？查电容和充电头）"; break;
    case ESP_RST_PANIC: txt = "程序出错"; break;
    case ESP_RST_INT_WDT:
    case ESP_RST_TASK_WDT:
    case ESP_RST_WDT: txt = "程序卡住被看门狗重启"; break;
    default: break;
  }
  report("上次重启原因", "RESET", ok, String("查了 1 项：") + txt + "（代码 " + (int)why + "）");
}

static void check_lcd() {
  pinMode(PIN_LCD_CS, OUTPUT);
  pinMode(PIN_LCD_DC, OUTPUT);
  pinMode(PIN_LCD_RST, OUTPUT);
  digitalWrite(PIN_LCD_CS, HIGH);
  g_spi.begin(PIN_LCD_SCLK, -1, PIN_LCD_MOSI, -1);
  // 硬复位
  digitalWrite(PIN_LCD_RST, HIGH); delay(5);
  digitalWrite(PIN_LCD_RST, LOW);  delay(20);
  digitalWrite(PIN_LCD_RST, HIGH); delay(150);
  g_lcd_cmds = 0;
  lcd_cmd(0x01); delay(150);                       // 软复位
  lcd_cmd(0x11); delay(120);                       // 退出睡眠
  uint8_t colmod = 0x55; lcd_cmd(0x3A, &colmod, 1); // 16 位色
  uint8_t madctl = 0x00; lcd_cmd(0x36, &madctl, 1);
  lcd_cmd(0x21);                                   // 反色（这类屏要开）
  lcd_cmd(0x13);
  lcd_cmd(0x29);                                   // 开显示
  bool bl = pwm_setup(BL_CH, PIN_LCD_BL, 5000, 8);
  pwm_write(BL_CH, PIN_LCD_BL, 200);
  size_t sent = g_lcd_cmds;
  g_lcd_ready = true;
  // 彩条：红绿蓝白四条，方便你看颜色对不对
  const uint16_t bars[4] = {0xF800, 0x07E0, 0x001F, 0xFFFF};
  for (int i = 0; i < 4; ++i) lcd_fill(0, i * (LCD_H / 4), LCD_W, LCD_H / 4, bars[i]);
  delay(800);
  lcd_clear(0x0000);
  lcd_text(36, 6, "SELFTEST", 0xFFE0, 2);
  g_row = 0;
  // 屏没有接回读线，程序没法确认屏真的亮了，只能确认命令发出去了；亮不亮、颜色对不对要你看。
  report("屏幕(只发不收)", "LCD", sent == 7 && bl,
         String("查了 ") + (unsigned)sent + " 条初始化命令已发出，背光" + (bl ? "已开" : "没开") +
             "；屏没有回读线，请看屏上是否先闪过红绿蓝白四条");
}

static i2s_chan_handle_t g_rx = nullptr;

static bool i2s_start() {
  if (g_i2s_ready) return true;
  i2s_chan_config_t chan_cfg = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
  chan_cfg.dma_desc_num = 6;
  chan_cfg.dma_frame_num = 512;
  if (i2s_new_channel(&chan_cfg, nullptr, &g_rx) != ESP_OK) { g_rx = nullptr; return false; }
  i2s_std_config_t std_cfg = {};
  std_cfg.clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(SAMPLE_RATE);
  std_cfg.slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_STEREO);
  std_cfg.gpio_cfg.mclk = I2S_GPIO_UNUSED;
  std_cfg.gpio_cfg.bclk = (gpio_num_t)PIN_I2S_BCLK;
  std_cfg.gpio_cfg.ws = (gpio_num_t)PIN_I2S_WS;
  std_cfg.gpio_cfg.dout = I2S_GPIO_UNUSED;
  std_cfg.gpio_cfg.din = (gpio_num_t)PIN_I2S_DATA;
  if (i2s_channel_init_std_mode(g_rx, &std_cfg) != ESP_OK || i2s_channel_enable(g_rx) != ESP_OK) {
    i2s_del_channel(g_rx);
    g_rx = nullptr;
    return false;
  }
  g_i2s_ready = true;
  return true;
}

static int32_t g_raw[MIC_CHUNK_FRAMES * 2];
static int32_t g_left[MIC_CHUNK_FRAMES], g_right[MIC_CHUNK_FRAMES];

// 读一块左右声道。超时就返回读到的帧数（可能是 0）。
static size_t mic_read_chunk(size_t frames) {
  if (!g_i2s_ready) return 0;
  size_t want = frames * 2 * sizeof(int32_t), got_total = 0;
  uint8_t* p = (uint8_t*)g_raw;
  while (got_total < want) {
    size_t got = 0;
    if (i2s_channel_read(g_rx, p + got_total, want - got_total, &got, I2S_READ_TIMEOUT_MS) != ESP_OK || got == 0)
      break;  // 超时：麦克风没给数据
    got_total += got;
  }
  size_t n = got_total / (2 * sizeof(int32_t));
  if (MIC_SWAP_LR) deinterleave(g_raw, n, g_right, g_left);
  else deinterleave(g_raw, n, g_left, g_right);
  return n;
}

struct MicTally {
  size_t samples = 0, good_chunks = 0, chunks = 0;
  double rms_sum = 0;
  String why;
};

static void check_mics() {
  bool started = i2s_start();
  MicTally t[2];
  int attempt = 0;
  for (attempt = 1; attempt <= MIC_RETRIES; ++attempt) {
    t[0] = MicTally(); t[1] = MicTally();
    if (started) {
      mic_read_chunk(MIC_CHUNK_FRAMES);  // 丢掉第一块：刚开时钟时数据不稳
      for (int c = 0; c < MIC_CHUNKS; ++c) {
        size_t n = mic_read_chunk(MIC_CHUNK_FRAMES);
        int32_t* ch[2] = {g_left, g_right};
        for (int k = 0; k < 2; ++k) {
          MicHealth h = check_mic(ch[k], n, MIC_CHUNK_FRAMES);
          t[k].chunks++;
          t[k].samples += n;
          if (h.ok) { t[k].good_chunks++; t[k].rms_sum += h.rms; }
          else if (t[k].why.length() == 0) t[k].why = h.why.c_str();
        }
        if (n == 0) break;  // 读超时就别等满 12 块了
      }
    }
    if (t[0].good_chunks == (size_t)MIC_CHUNKS && t[1].good_chunks == (size_t)MIC_CHUNKS) break;
    if (attempt < MIC_RETRIES) {
      Serial.printf("[SELFTEST] 麦克风第 %d 次没读好，1 秒后重试\n", attempt);
      delay(1000);
    }
  }
  if (attempt > MIC_RETRIES) attempt = MIC_RETRIES;
  const char* names[2] = {"左麦克风", "右麦克风"};
  const char* labels[2] = {"MIC L", "MIC R"};
  for (int k = 0; k < 2; ++k) {
    bool ok = started && t[k].samples > 0 && t[k].good_chunks == (size_t)MIC_CHUNKS;
    String d = String("查了 ") + (unsigned)t[k].samples + " 个样本，" + (unsigned)t[k].good_chunks + "/" + MIC_CHUNKS +
               " 块合理，试了 " + attempt + " 次";
    if (!started) d += "；I2S 启动失败";
    else if (t[k].samples == 0) d += "；读超时，没有数据";
    if (ok) d += String("，底噪 rms≈") + (int)(t[k].rms_sum / t[k].good_chunks);
    else if (t[k].why.length()) d += String("；") + t[k].why;
    report(names[k], labels[k], ok, d);
  }
}

static void check_servo_channels() {
  int ok_count = 0;
  for (int j = 0; j < JOINT_COUNT; ++j) {
    if (pwm_setup(SERVO_CH[j], SERVO_PIN[j], 50, SERVO_BITS)) ok_count++;
    servo_release(j);  // 第一级不动舵机，只把信号通道准备好、保持松开
  }
  g_servo_ready = ok_count == JOINT_COUNT;
  // 自算一遍中位脉宽，确认换算没问题：90° 应该约 1.45ms
  uint32_t us = angle_to_pulse_us(90);
  bool math_ok = us > 1300 && us < 1600;
  report("舵机信号通道", "SERVO", g_servo_ready && math_ok,
         String("查了 ") + JOINT_COUNT + " 路，准备好 " + ok_count + " 路，中位脉宽 " + us +
             "us；舵机不会回传，动没动看第二级");
}

static void run_level1() {
  g_pass = g_fail = 0;
  Serial.println("[SELFTEST] ===== 第一级：只读通信，不动舵机 =====");
  check_chip();
  check_pin_table();
  check_reset_reason();
  check_lcd();
  check_mics();
  check_servo_channels();
  Serial.printf("[SELFTEST] 汇总: 通过 %d 项，失败 %d 项\n", g_pass, g_fail);
  if (g_lcd_ready) {
    char buf[24];
    snprintf(buf, sizeof(buf), "PASS %d FAIL %d", g_pass, g_fail);
    lcd_text(24, LCD_H - 34, buf, g_fail ? 0xF800 : 0x07E0, 2);
  }
}

// ---------------- 等你在串口输入（一直等，不设时限）----------------
static int wait_key() {
  while (true) {
    if (Serial.available()) {
      int c = Serial.read();
      if (c != '\r' && c != '\n') return c;
    }
    delay(10);
  }
}

static void print_menu() {
  Serial.println("[SELFTEST] 输入 1 = 重跑第一级；2 = 第二级 单个舵机小幅动作；3 = 第三级 整机（眨眼+听声转头）");
}

// ---------------- 第二级：一次一个舵机，中位 ±10°，慢 ----------------
static void sweep_one(int j) {
  float c = kDefaultLimits[j].center_deg;
  servo_write_deg(j, c);
  delay(500);
  for (int k = 0; k < 2; ++k) {
    for (float a = c; a <= c + 10; a += 1) { servo_write_deg(j, a); delay(40); }
    for (float a = c + 10; a >= c - 10; a -= 1) { servo_write_deg(j, a); delay(40); }
    for (float a = c - 10; a <= c; a += 1) { servo_write_deg(j, a); delay(40); }
  }
  delay(300);
  servo_release(j);
}

static void run_level2() {
  Serial.println("[SELFTEST] ===== 第二级：单个舵机小幅动作（一次只动一个，中位左右各 10°）=====");
  Serial.println("[SELFTEST] SG90 不能调力矩，所以只做小角度、慢速。手别挡着鳍和头。");
  int pass = 0, fail = 0;
  if (!g_servo_ready) {
    Serial.println("[SELFTEST] 舵机信号通道没准备好，先看第一级");
  }
  for (int j = 0; j < JOINT_COUNT; ++j) {
    while (true) {
      Serial.printf("[SELFTEST] 准备动 %s。按 g 开始，s 跳过\n", SERVO_NAME[j]);
      int c = wait_key();
      if (c == 's') { Serial.printf("[SELFTEST] %s: FAIL 你跳过了\n", SERVO_NAME[j]); fail++; break; }
      if (c != 'g') continue;
      sweep_one(j);
      Serial.printf("[SELFTEST] %s 刚才左右摆了 2 次、没有顶住或嗡嗡响吗？y=是 n=不是 r=再来一次\n", SERVO_NAME[j]);
      int a;
      do { a = wait_key(); } while (a != 'y' && a != 'n' && a != 'r');
      if (a == 'r') continue;
      Serial.printf("[SELFTEST] %s: %s 摆了 2 个来回，%s\n", SERVO_NAME[j], a == 'y' ? "OK" : "FAIL",
                    a == 'y' ? "你确认动作正常" : "你说不正常：查插头方向（棕线靠板边）和 5V");
      if (a == 'y') pass++; else fail++;
      break;
    }
  }
  Serial.printf("[SELFTEST] 第二级汇总: 通过 %d 项，失败 %d 项\n", pass, fail);
}

// ---------------- 第三级：整机 ----------------
static void draw_eyes(const EyeFrame& f) {
  // 两只眼睛：睁开程度决定高度，look 决定左右偏移
  const int ew = 50, emax = 80, cy = LCD_H / 2;
  int h = emax * f.open / 100;
  if (h < 4) h = 4;
  int dx = -f.look * 20 / 100;  // 机器人的左 = 屏幕上你看到的右
  uint16_t col = f.expr == SURPRISED ? 0xFFE0 : (f.expr == SLEEPY ? 0x7BEF : 0x07FF);
  lcd_fill(30, cy - emax / 2 - 2, LCD_W - 60, emax + 4, 0x0000);
  lcd_fill(60 + dx - ew / 2 + 10, cy - h / 2, ew, h, col);
  lcd_fill(LCD_W - 60 + dx - ew / 2 - 10, cy - h / 2, ew, h, col);
}

static void run_level3() {
  Serial.println("[SELFTEST] ===== 第三级：整机 =====");
  Serial.println("[SELFTEST] 舵机会一个一个回中位。然后在它左边或右边拍手、说话，看它是否转过去。");
  Serial.println("[SELFTEST] 随时按 q 结束。");
  lcd_clear(0x0000);
  MotionPlanner plan;
  Face face(esp_random());
  VoiceGate gate(3000, 1500, 2);  // 门限是估计值，到货后按底噪调
  plan.start(millis());
  face.set(CALM, millis());
  uint32_t last_draw = 0, heard = 0, left_n = 0, right_n = 0;
  int last_print_s = -1;
  while (true) {
    if (Serial.available() && Serial.read() == 'q') break;
    uint32_t now = millis();
    size_t n = mic_read_chunk(1024);
    if (n >= 256) {
      DirectionResult d = estimate_direction(g_left, g_right, n, SAMPLE_RATE, MIC_SPACING_M, 500);
      bool talk = gate.update(d.level);
      if (talk && d.valid) {
        heard++;
        if (d.angle_deg > 0) left_n++; else right_n++;
        float rel = (float)d.angle_deg;
        face.on_voice(rel, now);
        plan.request(PAN, pan_target_from_sound(plan.position(PAN), rel));
        if ((int)(now / 1000) != last_print_s) {
          last_print_s = now / 1000;
          Serial.printf("[SELFTEST] 听到声音：方向 %+.0f°（%s），音量 %.0f，相关 %.2f\n", d.angle_deg,
                        d.angle_deg > 0 ? "左" : "右", d.level, d.corr);
        }
      }
    }
    plan.update(now);
    for (int j = 0; j < JOINT_COUNT; ++j) {
      if (plan.enabled((Joint)j)) servo_write_deg(j, plan.position((Joint)j));
      else servo_release(j);
    }
    if (now - last_draw >= 40) {
      last_draw = now;
      draw_eyes(face.frame(now));
    }
  }
  for (int j = 0; j < JOINT_COUNT; ++j) servo_release(j);
  Serial.printf("[SELFTEST] 第三级结束：听到 %u 次（左 %u、右 %u）。\n", (unsigned)heard, (unsigned)left_n,
                (unsigned)right_n);
  Serial.println("[SELFTEST] 在左边拍手却显示“右”：把 main.cpp 里 MIC_SWAP_LR 改成 true 再烧一次。");
}

void setup() {
  Serial.begin(115200);
  uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 2000) delay(10);  // 最多等 2 秒串口
  delay(300);
  Serial.println();
  Serial.println("[SELFTEST] 桌面机器人伙伴 自检开始");
  run_level1();
  print_menu();
}

void loop() {
  if (!Serial.available()) { delay(20); return; }
  int c = Serial.read();
  if (c == '1') run_level1();
  else if (c == '2') run_level2();
  else if (c == '3') run_level3();
  else return;
  print_menu();
}
