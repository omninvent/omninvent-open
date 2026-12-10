// 桌面专注计时器 —— 上电自检程序
//
// 第一级（自动，只读）：上电就跑，不动任何东西，最后打一行“汇总”。
// 第二级（单个外设，一次只动一样，小亮度、短声音）：要你配合，一直等你，不限时。
// 第三级（整机）：加速走一遍完整计时，看灯一格格灭、到点响。
//
// 串口：USB 口，115200。每项一行：[SELFTEST] 名称: OK|FAIL 细节
// 串口里也能答题：y = 看到了/听到了，n = 没有，s = 跳过这一项，r = 从第二级重来

#ifndef SIM_SKIP_RMT
#define SIM_SKIP_RMT 0
#endif

#include <Arduino.h>
#include <SPI.h>
#include <U8g2lib.h>
#include <Adafruit_NeoPixel.h>
#include "pins.h"
#include "timer_core.h"

using core::FocusTimer;
using core::QuadDecoder;
using core::Debouncer;

// ---------------- 外设对象 ----------------
// 屏：SH1106 128x64，4 线 SPI，片选常接地所以不用 CS 脚
static U8G2_SH1106_128X64_NONAME_F_4W_HW_SPI oled(U8G2_R0, U8X8_PIN_NONE, PIN_OLED_DC, PIN_OLED_RST);
static Adafruit_NeoPixel ring(core::kRingLeds, PIN_RING_DIN, NEO_GRB + NEO_KHZ800);

static const int kSamples = 2000;       // 每个输入脚采样次数（样本要够多才看得出偶发问题）
static const int kRetries = 3;          // 静止检查不过时重试几次（防止开机时手正好碰着旋钮）
static const uint16_t kBeepHz = 2000;   // 提示音频率
static const uint8_t kTestBright = 20;  // 第二级灯环测试亮度（上限 40）

// ---------------- 结果统计 ----------------
struct Tally { int ok = 0; int fail = 0; };
static Tally lv1, lv2, lv3;

// 屏上最近几行
static String screenLines[4];
static bool oledReady = false;

static void screenShow(const String& title, const String* lines, int n) {
  if (!oledReady) return;
  oled.clearBuffer();
  oled.setFont(u8g2_font_wqy12_t_gb2312);
  oled.drawUTF8(0, 12, title.c_str());
  oled.drawHLine(0, 14, 128);
  for (int i = 0; i < n && i < 4; i++) oled.drawUTF8(0, 27 + i * 12, lines[i].c_str());
  oled.sendBuffer();
}

static void report(Tally& t, const char* name, bool ok, const String& detail) {
  if (ok) t.ok++; else t.fail++;
  Serial.printf("[SELFTEST] %s: %s %s\n", name, ok ? "OK" : "FAIL", detail.c_str());
  for (int i = 0; i < 3; i++) screenLines[i] = screenLines[i + 1];
  screenLines[3] = String(name) + (ok ? " 好" : " 不好");
  screenShow("自检 第一级", screenLines, 4);
}

static bool readEncSwPressed() { return digitalRead(PIN_ENC_SW) == LOW; }

// 采样一个脚 kSamples 次，间隔 100 微秒（共约 0.2 秒）
static core::SampleStats samplePin(int pin) {
  static uint8_t buf[kSamples];
  for (int i = 0; i < kSamples; i++) { buf[i] = digitalRead(pin) ? 1 : 0; delayMicroseconds(100); }
  return core::analyzeSamples(buf, kSamples);
}

static void ringAllOff() {
#if SIM_SKIP_RMT
  // 模拟器里不点灯
#else
  ring.clear();
  ring.show();
#endif
}

// ================= 第一级：只读、自动 =================
static void level1() {
  Serial.println("[SELFTEST] ==== 第一级：只读检查（不动任何东西）====");

  // 1. 主控本身
  {
    int checks = 0, bad = 0;
    String model = ESP.getChipModel();
    checks++; if (model.indexOf("C3") < 0) bad++;
    uint32_t flash = ESP.getFlashChipSize();
    checks++; if (flash < 4UL * 1024 * 1024) bad++;
    uint32_t heap = ESP.getFreeHeap();
    checks++; if (heap < 100UL * 1024) bad++;
    report(lv1, "主控", bad == 0,
           String("查了 ") + checks + " 项，型号 " + model + "，存储 " + (flash / 1024 / 1024) +
           "MB，空闲内存 " + (heap / 1024) + "KB");
  }

  // 2. 引脚表（pins.h）有没有重复、有没有用到不该用的脚
  {
    const int pins[] = {PIN_ENC_A, PIN_ENC_B, PIN_ENC_SW, PIN_OLED_CLK, PIN_OLED_DC,
                        PIN_OLED_DIN, PIN_RING_DIN, PIN_SPK_PWM, PIN_OLED_RST};
    const size_t n = sizeof(pins) / sizeof(pins[0]);
    int problems = core::checkPinTable(pins, n);
    report(lv1, "引脚表", n > 0 && problems == 0,
           String("查了 ") + n + " 个脚，问题 " + problems + " 个");
  }

  // 3. 旋钮按键：没人按时应一直是高电平（采样 2000 次，一次低都不该有）
  {
    core::SampleStats s = {0, 0, 0};
    int tries = 0;
    for (; tries < kRetries; tries++) {
      s = samplePin(PIN_ENC_SW);
      if (s.lows == 0) break;
      delay(500);
    }
    bool ok = s.n > 0 && s.lows == 0;
    report(lv1, "旋钮按键静止", ok,
           String("采样 ") + s.n + " 次，低电平 " + s.lows + " 次，试了 " + (tries < kRetries ? tries + 1 : kRetries) +
           " 轮" + (ok ? "（没有短路到地；按下有没有反应看第二级）" : "（一直被按着，或线碰到了地）"));
  }

  // 4. 旋钮 A/B 两相：不转时电平不该跳
  {
    core::SampleStats a = {0, 0, 0}, b = {0, 0, 0};
    int tries = 0;
    for (; tries < kRetries; tries++) {
      a = samplePin(PIN_ENC_A);
      b = samplePin(PIN_ENC_B);
      if (a.changes == 0 && b.changes == 0) break;
      delay(500);
    }
    bool ok = a.n > 0 && b.n > 0 && a.changes == 0 && b.changes == 0;
    report(lv1, "旋钮两相静止", ok,
           String("A、B 各采样 ") + a.n + " 次，跳变 A=" + a.changes + " B=" + b.changes +
           (ok ? "（转动对不对看第二级）" : "（开机时有人在转，或接触不好；不碰它再开一次机）"));
  }

  // 5. 屏：这块屏只能写不能读，这里只能查主控这边发得出去
  {
    uint32_t t0 = micros();
    oled.clearBuffer();
    oled.setFont(u8g2_font_wqy12_t_gb2312);
    oled.drawUTF8(0, 12, "自检 第一级");
    oled.drawHLine(0, 14, 128);
    oled.sendBuffer();
    uint32_t us = micros() - t0;
    oledReady = true;
    // 一整屏 1024 字节，正常在几毫秒到几十毫秒之间发完
    bool ok = us > 200 && us < 200000;
    report(lv1, "屏发送", ok,
           String("发了 1 整屏（1024 字节），用时 ") + us + " 微秒。屏不能回读，亮没亮看第二级");
  }

  // 6. 灯环：同样只能写，查的是发数据这一步正常返回、用时合理
  {
#if SIM_SKIP_RMT
    report(lv1, "灯环发送", false, "模拟器里跳过");
#else
    ring.begin();
    ring.setBrightness(core::kMaxBrightness);
    ring.clear();
    uint32_t t0 = micros();
    ring.show();
    uint32_t us = micros() - t0;
    // 12 颗 × 24 位 × 1.25 微秒 ≈ 360 微秒，再加锁存时间
    bool ok = us > 250 && us < 20000;
    report(lv1, "灯环发送", ok,
           String("发了 12 颗灯的关灯数据，用时 ") + us + " 微秒，亮度上限 " + core::kMaxBrightness +
           "/255。灯环不能回读，亮没亮看第二级");
#endif
  }

  // 7. 计时逻辑：在主控上把 99 分钟走一遍，看灯只灭不亮、到点只响一次
  {
    int checks = 0, bad = 0;
    FocusTimer f;
    f.rotate(200, 0);
    checks++; if (f.setMinutes() != core::kMaxMinutes) bad++;
    f.press(0);
    int lastLit = core::kRingLeds, beeps = 0;
    for (uint32_t t = 0; t <= 99UL * 60000UL + 1000; t += 1000) {
      f.tick(t);
      int lit = f.ringLit(t);
      checks++; if (lit > lastLit || lit < 0 || lit > core::kRingLeds) bad++;
      lastLit = lit;
      if (f.takeBeep()) beeps++;
    }
    checks++; if (beeps != 1) bad++;
    checks++; if (f.state() != core::State::Done) bad++;
    report(lv1, "计时逻辑", checks > 0 && bad == 0,
           String("查了 ") + checks + " 项，出错 " + bad + " 项");
  }

  Serial.printf("[SELFTEST] 汇总: 通过 %d 项，失败 %d 项\n", lv1.ok, lv1.fail);
  String l[4] = {String("通过 ") + lv1.ok + " 项", String("失败 ") + lv1.fail + " 项",
                 "按下旋钮 进第二级", ""};
  screenShow("第一级 完成", l, 4);
}

// ================= 第二级 / 第三级：要你配合，一直等 =================
enum class Step {
  WaitStart, L2Button, L2TurnRight, L2TurnLeft, L2Screen, L2Ring, L2Speaker, L2Done,
  L3Run, L3Confirm, AllDone
};
static Step step = Step::WaitStart;
static bool stepEntered = false;

static QuadDecoder dec(4);  // EC11 常见是转一格变化 4 次；实测不对在这里改
static Debouncer btn(20);
static int detents = 0;
static int presses = 0;
static uint32_t stepStart = 0;
static uint32_t lastAnim = 0;
static int animIdx = 0;
static FocusTimer demo;
static const uint32_t kDemoSpeed = 5;  // 第三级加速 5 倍：1 分钟 12 秒走完

static void go(Step s) { step = s; stepEntered = false; }

static void prompt(const char* title, const String& l1, const String& l2, const String& l3) {
  Serial.printf("[SELFTEST] >> %s：%s %s %s\n", title, l1.c_str(), l2.c_str(), l3.c_str());
  String l[4] = {l1, l2, l3, ""};
  screenShow(title, l, 4);
}

static void quiet() {
  noTone(PIN_SPK_PWM);
  digitalWrite(PIN_SPK_PWM, LOW);
  ringAllOff();
}

// 读串口一个字母（没有就返回 0）
static char serialKey() {
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c >= 'A' && c <= 'Z') c = c - 'A' + 'a';
    if (c == 'y' || c == 'n' || c == 's' || c == 'r') return c;
  }
  return 0;
}

static void startLevel2() {
  lv2 = Tally(); lv3 = Tally();
  Serial.println("[SELFTEST] ==== 第二级：一次只试一样（灯小亮度、喇叭短响）====");
  go(Step::L2Button);
}

static void finishItem(Tally& t, const char* name, bool ok, const String& detail, Step next) {
  quiet();
  if (ok) t.ok++; else t.fail++;
  Serial.printf("[SELFTEST] %s: %s %s\n", name, ok ? "OK" : "FAIL", detail.c_str());
  go(next);
}

void setup() {
  // 先让喇叭别响（硬件上也有 10kΩ 下拉）
  pinMode(PIN_SPK_PWM, OUTPUT);
  digitalWrite(PIN_SPK_PWM, LOW);
  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, INPUT_PULLUP);
  pinMode(PIN_ENC_SW, INPUT_PULLUP);

  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);  // 没插电脑时打印不卡住
  uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 2000) delay(10);  // 最多等电脑 2 秒
  delay(300);

  SPI.begin(PIN_OLED_CLK, -1, PIN_OLED_DIN, -1);
  oled.begin();  // 只写不读，不会卡住

  Serial.println();
  Serial.println("[SELFTEST] 桌面专注计时器 自检开始");
  level1();
  Serial.println("[SELFTEST] 第二级要你配合：按下旋钮开始（或在串口输入 y）。一直等你，不限时。");

  dec.reset(digitalRead(PIN_ENC_A), digitalRead(PIN_ENC_B));
}

void loop() {
  uint32_t now = millis();
  // 旋钮和按键每圈都读
  int d = dec.update(digitalRead(PIN_ENC_A), digitalRead(PIN_ENC_B));
  bool pressEdge = btn.update(readEncSwPressed(), now);
  char key = serialKey();
  bool yes = pressEdge || key == 'y';
  bool no = (d != 0) || key == 'n';
  bool skip = key == 's';

  if (key == 'r') { quiet(); startLevel2(); return; }

  bool entering = !stepEntered;
  if (entering) { stepEntered = true; stepStart = now; lastAnim = 0; animIdx = 0; }

  switch (step) {
    case Step::WaitStart:
      if (yes) startLevel2();
      break;

    case Step::L2Button:
      if (entering) {
        presses = 0;
        prompt("按键", "请按 3 下旋钮", "一直等你", "");
      }
      if (pressEdge) {
        presses++;
        Serial.printf("[SELFTEST] .. 按键第 %d 下\n", presses);
      }
      if (presses >= 3)
        finishItem(lv2, "旋钮按键", true,
                   String("数到 ") + presses + " 下，原始跳变 " + btn.rawEdges() + " 次（消抖后正常）",
                   Step::L2TurnRight);
      else if (skip)
        finishItem(lv2, "旋钮按键", false, String("跳过，只数到 ") + presses + " 下", Step::L2TurnRight);
      break;

    case Step::L2TurnRight:
    case Step::L2TurnLeft: {
      bool right = step == Step::L2TurnRight;
      if (entering) {
        detents = 0;
        dec.reset(digitalRead(PIN_ENC_A), digitalRead(PIN_ENC_B));
        prompt("旋钮", right ? "请向右转 10 格" : "请向左转 10 格", "慢慢转", "");
      }
      if (d != 0) {
        detents += d;
        Serial.printf("[SELFTEST] .. 旋钮 %d 格\n", detents);
        String l[4] = {right ? "向右转 10 格" : "向左转 10 格", String("现在 ") + detents + " 格", "", ""};
        screenShow("旋钮", l, 4);
      }
      int want = right ? 10 : -10;
      bool reached = right ? detents >= want : detents <= want;
      const char* name = right ? "旋钮右转" : "旋钮左转";
      Step next = right ? Step::L2TurnLeft : Step::L2Screen;
      if (reached) {
        bool ok = core::encoderTurnOk(detents, 10, dec.valid(), dec.invalid(), 50);
        finishItem(lv2, name, ok,
                   String("走了 ") + detents + " 格，正常变化 " + dec.valid() + " 次，乱跳 " + dec.invalid() +
                   " 次" + (ok ? "" : "（乱跳超过 5%，查焊点或接线）"),
                   next);
      } else if (skip) {
        finishItem(lv2, name, false, String("跳过，走到 ") + detents + " 格（方向反了的话会一直数成负的）", next);
      }
      break;
    }

    case Step::L2Screen:
      if (entering) {
        Serial.println("[SELFTEST] >> 屏：看屏上有没有一个方框和字。看到按下旋钮（y），没看到转一下旋钮（n）");
        if (oledReady) {
          oled.clearBuffer();
          oled.drawFrame(0, 0, 128, 64);
          oled.setFont(u8g2_font_wqy12_t_gb2312);
          oled.drawUTF8(8, 24, "看到方框和字");
          oled.drawUTF8(8, 44, "就按下旋钮");
          oled.sendBuffer();
        }
      }
      if (yes) finishItem(lv2, "屏显示", true, "你确认看到了方框和字（查了 1 屏）", Step::L2Ring);
      else if (no) finishItem(lv2, "屏显示", false, "你说没看到", Step::L2Ring);
      else if (skip) finishItem(lv2, "屏显示", false, "跳过", Step::L2Ring);
      break;

    case Step::L2Ring:
      if (entering) {
        prompt("灯环", "12 颗灯轮流亮", "都亮过按下", "有不亮的转一下");
#if SIM_SKIP_RMT
        Serial.println("[SELFTEST] .. 模拟器里不点灯");
#else
        ring.setBrightness(kTestBright);
#endif
      }
      if (now - lastAnim >= 250) {  // 一次只亮一颗，小亮度，一直转圈直到你回答
        lastAnim = now;
#if !SIM_SKIP_RMT
        ring.clear();
        ring.setPixelColor(animIdx, ring.Color(255, 160, 60));  // 暖白
        ring.show();
#endif
        animIdx = (animIdx + 1) % core::kRingLeds;
      }
      if (yes) finishItem(lv2, "灯环显示", true, "你确认 12 颗都亮过", Step::L2Speaker);
      else if (no) finishItem(lv2, "灯环显示", false, "你说有灯不亮（数一下第几颗，查灯环焊点和电源）", Step::L2Speaker);
      else if (skip) finishItem(lv2, "灯环显示", false, "跳过", Step::L2Speaker);
      break;

    case Step::L2Speaker:
      if (entering) prompt("喇叭", "每 3 秒响一下", "听到按下", "没听到转一下");
      if (now - lastAnim >= 3000) {
        lastAnim = now;
        tone(PIN_SPK_PWM, kBeepHz, 150);  // 短短一声
      }
      if (yes) finishItem(lv2, "喇叭", true, "你确认听到了", Step::L2Done);
      else if (no) finishItem(lv2, "喇叭", false, "你说没听到（查三极管方向和喇叭两根线）", Step::L2Done);
      else if (skip) finishItem(lv2, "喇叭", false, "跳过", Step::L2Done);
      break;

    case Step::L2Done:
      if (entering) {
        Serial.printf("[SELFTEST] 第二级汇总: 通过 %d 项，失败 %d 项\n", lv2.ok, lv2.fail);
        Serial.println("[SELFTEST] ==== 第三级：整机试走（1 分钟，加速 5 倍，12 秒走完）====");
        String l[4] = {String("第二级 通过 ") + lv2.ok, String("失败 ") + lv2.fail, "按下旋钮", "开始整机试走"};
        screenShow("第二级 完成", l, 4);
      }
      if (yes) go(Step::L3Run);
      break;

    case Step::L3Run: {
      static uint32_t base = 0;
      if (entering) {
        demo = FocusTimer();
        demo.rotate(-200, 0);  // 1 分钟
        base = now;
        demo.press(0);
#if !SIM_SKIP_RMT
        ring.setBrightness(core::kMaxBrightness);
#endif
      }
      uint32_t vt = (now - base) * kDemoSpeed;  // 加速后的“虚拟时间”
      demo.tick(vt);
      if (now - lastAnim >= 100) {
        lastAnim = now;
        int lit = demo.ringLit(vt);
#if !SIM_SKIP_RMT
        ring.clear();
        for (int i = 0; i < lit; i++) ring.setPixelColor(i, ring.Color(255, 160, 60));
        ring.show();
#endif
        if (oledReady) {
          oled.clearBuffer();
          oled.setFont(u8g2_font_logisoso32_tn);
          char buf[4];
          snprintf(buf, sizeof(buf), "%02d", demo.displayMinutes(vt));
          oled.drawStr(40, 48, buf);
          oled.setFont(u8g2_font_wqy12_t_gb2312);
          oled.drawUTF8(0, 62, (String("剩 ") + (demo.remainingMs(vt) / 1000) + " 秒  灯 " + lit).c_str());
          oled.sendBuffer();
        }
      }
      if (demo.takeBeep()) {
        tone(PIN_SPK_PWM, kBeepHz, 400);
        Serial.println("[SELFTEST] .. 到点，响一声");
        go(Step::L3Confirm);
      } else if (skip) {
        finishItem(lv3, "整机试走", false, "跳过", Step::AllDone);
      }
      break;
    }

    case Step::L3Confirm:
      if (entering) prompt("整机", "灯一格格灭了", "也听到响了?", "是按下 不是转一下");
      if (yes) finishItem(lv3, "整机试走", true, "你确认 12 颗灯依次熄灭、到点响了 1 声", Step::AllDone);
      else if (no) finishItem(lv3, "整机试走", false, "你说不对", Step::AllDone);
      else if (skip) finishItem(lv3, "整机试走", false, "跳过", Step::AllDone);
      break;

    case Step::AllDone:
      if (entering) {
        Serial.printf("[SELFTEST] 第三级汇总: 通过 %d 项，失败 %d 项\n", lv3.ok, lv3.fail);
        Serial.printf("[SELFTEST] 全部: 第一级 %d/%d，第二级 %d/%d，第三级 %d/%d。串口输入 r 可从第二级重来\n",
                      lv1.ok, lv1.ok + lv1.fail, lv2.ok, lv2.ok + lv2.fail, lv3.ok, lv3.ok + lv3.fail);
        String l[4] = {String("一级 ") + lv1.ok + "/" + (lv1.ok + lv1.fail),
                       String("二级 ") + lv2.ok + "/" + (lv2.ok + lv2.fail),
                       String("三级 ") + lv3.ok + "/" + (lv3.ok + lv3.fail), "按下重来"};
        screenShow("自检 全部完成", l, 4);
      }
      if (pressEdge) startLevel2();
      break;
  }
}
