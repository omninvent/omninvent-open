// 蛋形 AI 角色音箱 —— 上电自检
// 结果从 USB 串口打印（同时抄一份到串口0，方便没有 USB 串口的场合看），一行一项：
//   [SELFTEST] 名称: OK|FAIL 细节
// 分三级：
//   第 1 级 只读通信：内存、闪存、无线、按键静止电平
//   第 2 级 单个部件小动作：灯环逐颗低亮度点一下
//   第 3 级 整机：不在自检程序里做，见 selftest.json（刷聊天固件后人工走一遍）
// 板子自带的总线、传感器、时钟、触摸、背光不在这里查：接线表 pins[] 只列了外接的两根脚，
// 板载那几根脚的用途接线表没写全，不手抄脚号，留到刷聊天固件时一起看（见 selftest.json 第 3 级）。
// 汇总之后进入“要你配合”的按键检查：一直等，不限时，可以反复按。

#ifndef SIM_SKIP_RMT
#define SIM_SKIP_RMT 0
#endif
// 模拟器里也没有无线电，跳过无线扫描（跟着上面的开关走）
#ifndef SIM_SKIP_RADIO
#define SIM_SKIP_RADIO SIM_SKIP_RMT
#endif

#include <Arduino.h>
#if !SIM_SKIP_RADIO
#include <WiFi.h>
#endif
#if !SIM_SKIP_RMT
#include <Adafruit_NeoPixel.h>
#endif

#include "core.h"
#include "pins.h"

// ---------------- 输出 ----------------
static bool g_uart0On = false;      // 串口0 是否在用（GPIO43/44 自检时要让出来）
static String g_uart0Backlog;       // 串口0 让出期间的行，回头补发
static int g_pass = 0, g_fail = 0;

static void outLine(const String& s) {
  Serial.println(s);
  if (g_uart0On) Serial0.println(s);
  else g_uart0Backlog += s + "\n";
}

static void report(const char* name, bool ok, const String& detail) {
  if (ok) ++g_pass; else ++g_fail;
  outLine(String("[SELFTEST] ") + name + ": " + (ok ? "OK " : "FAIL ") + detail);
}

static void note(const String& s) { outLine(String("[SELFTEST] ---- ") + s); }

static void uart0Release() {
  if (!g_uart0On) return;
  Serial0.flush();
  Serial0.end();
  g_uart0On = false;
  g_uart0Backlog = "";
}

static void uart0Restore() {
  Serial0.begin(115200);
  g_uart0On = true;
  if (g_uart0Backlog.length()) Serial0.print(g_uart0Backlog);
  g_uart0Backlog = "";
}


// ---------------- 第 1 级：只读通信 ----------------
static const int SAMPLES = 2000;  // 通信抽样次数：少了查不出偶发错误


static void checkPSRAM() {
  size_t sz = ESP.getPsramSize();
  if (sz == 0) {
    report("外扩内存", false, "没认到（应为 8MB）");
    return;
  }
  const size_t words = (2u * 1024 * 1024) / 4;  // 测 2MB
  uint32_t* p = (uint32_t*)ps_malloc(words * 4);
  if (!p) {
    report("外扩内存", false, String("认到 ") + (sz >> 20) + "MB，但借不出 2MB 来测");
    return;
  }
  core::Tally t;
  for (int pass = 0; pass < 2; ++pass) {
    uint32_t seed = pass ? 0xA5A5A5A5u : 0x12345678u;
    for (size_t i = 0; i < words; ++i) p[i] = core::memPattern(i, seed);
    for (size_t i = 0; i < words; ++i) t.add(p[i] == core::memPattern(i, seed));
  }
  free(p);
  bool sizeOk = sz >= 7u * 1024 * 1024;
  report("外扩内存", sizeOk && t.pass(),
         String("认到 ") + (sz >> 20) + "MB；写读 " + t.total + " 个字，错 " +
             (t.total - t.good) + " 个");
}

static void checkFlash() {
  uint32_t sz = ESP.getFlashChipSize();
  report("闪存", sz >= 16u * 1024 * 1024,
         String("认到 ") + (sz >> 20) + "MB（按 16MB 编的程序；不对就是板子版本不一样）");
}

static void checkWiFi() {
#if SIM_SKIP_RADIO
  report("无线扫描", false, "模拟器里跳过");
#else
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  int n = WiFi.scanNetworks(false, true);  // 阻塞扫描，库里自带超时
  if (n <= 0) {
    report("无线扫描", false, String("找到 0 个网络（返回 ") + n + "）");
  } else {
    core::Tally t;
    int best = -127;
    for (int i = 0; i < n; ++i) {
      int r = WiFi.RSSI(i);
      t.add(r < 0 && r > -100);
      if (r > best) best = r;
    }
    report("无线扫描", t.pass(),
           String("找到 ") + n + " 个网络，信号值合理 " + t.good + " 个，最强 " + best + " dBm");
  }
  WiFi.scanDelete();
  WiFi.mode(WIFI_OFF);
#endif
}

static void checkButtonIdle() {
  pinMode(PIN_TOP_BUTTON, INPUT_PULLUP);
  delay(5);
  int high = 0;
  for (int i = 0; i < SAMPLES; ++i) {
    high += digitalRead(PIN_TOP_BUTTON) == HIGH ? 1 : 0;
    delayMicroseconds(100);
  }
  report("顶部按键(没按时)", high == SAMPLES,
         String("读 ") + SAMPLES + " 次，高电平 " + high + " 次" +
             (high == 0 ? "（一直是按下：键被压住或线短路了）" : ""));
}

// ---------------- 第 2 级：单个部件小动作 ----------------
static void checkLedRing() {
#if SIM_SKIP_RMT
  report("灯环(逐颗低亮度)", false, "模拟器里跳过");
#else
  Adafruit_NeoPixel ring(LED_RING_COUNT, PIN_LED_RING_DATA, NEO_GRB + NEO_KHZ800);
  ring.begin();
  ring.setBrightness(255);
  int sent = 0;
  // 一次只亮一颗，亮度 20/255，绕一圈；再三色各整圈闪一下
  for (int i = 0; i < LED_RING_COUNT; ++i) {
    ring.clear();
    ring.setPixelColor(i, ring.Color(20, 20, 20));
    ring.show();
    ++sent;
    delay(60);
  }
  const uint32_t colors[3] = {ring.Color(20, 0, 0), ring.Color(0, 20, 0), ring.Color(0, 0, 20)};
  for (int c = 0; c < 3; ++c) {
    for (int i = 0; i < LED_RING_COUNT; ++i) ring.setPixelColor(i, colors[c]);
    ring.show();
    delay(300);
  }
  ring.clear();
  ring.show();
  report("灯环(逐颗低亮度)", sent == LED_RING_COUNT,
         String("发了 ") + sent + " 颗逐颗点亮 + 红绿蓝三圈。灯不会回话，亮没亮、顺序对不对要你看");
#endif
}

// ---------------- 汇总后：要你配合的按键检查 ----------------
static void waitForButtonPresses() {
  Serial.println("[SELFTEST-USER] 顶部按键: 请按一下顶部按键（不限时，可以反复按，每次都会报）");
  core::Button btn;
  uint32_t lastHint = millis();
  int presses = 0;
  for (;;) {
    core::ButtonEvent e = btn.update(millis(), digitalRead(PIN_TOP_BUTTON) == LOW);
    if (e == core::ButtonEvent::Short || e == core::ButtonEvent::Long) {
      ++presses;
      Serial.printf("[SELFTEST-USER] 顶部按键: OK 收到第 %d 次%s\n", presses,
                    e == core::ButtonEvent::Long ? "长按" : "短按");
    }
    if (millis() - lastHint > 15000) {
      lastHint = millis();
      if (presses == 0) Serial.println("[SELFTEST-USER] 顶部按键: 还在等你按");
    }
    delay(5);
  }
}

void setup() {
  Serial.begin(115200);
  uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 2000) delay(10);  // 等 USB 串口最多 2 秒，没接电脑也往下走
  uart0Restore();
  delay(200);

  outLine("[SELFTEST] 开始：蛋形 AI 角色音箱 自检");
  note("第 1 级：只读通信");
  checkPSRAM();
  checkFlash();
  checkWiFi();

  // GPIO43/44 要让给按键和灯环，串口0 先停，结果攒着回头补发
  uart0Release();
  checkButtonIdle();
  note("第 2 级：单个部件小动作（低亮度，一次一个）");
  checkLedRing();
  note("第 3 级：整机 —— 自检程序不做，按 selftest.json 刷聊天固件后人工检查");

  uart0Restore();
  outLine(String("[SELFTEST] 汇总: 通过 ") + g_pass + " 项，失败 " + g_fail + " 项");
  Serial0.flush();
  Serial0.end();
  g_uart0On = false;
  pinMode(PIN_TOP_BUTTON, INPUT_PULLUP);
}

void loop() { waitForButtonPresses(); }
