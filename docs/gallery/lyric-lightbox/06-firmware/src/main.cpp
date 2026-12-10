// 歌词光盒 · 经典 ESP32 自检程序
// 上电后依次检查：芯片和内存、功放（放一声“嘀”）、和屏幕板的串口、彩灯环。
// 结果从 USB 串口打印，同时发给屏幕板显示（屏幕板那边的程序收到 "S|..." 就显示）。
// 每个等外设的地方都有超时，外设不在也会往下走，最后打印汇总。

#ifndef SIM_SKIP_RMT
#define SIM_SKIP_RMT 0
#endif

#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include <ESP_I2S.h>
#include <math.h>

#include "core.h"
#include "pins.h"

static const int LED_COUNT = 12;
static const uint8_t LED_MAX_BRIGHTNESS = 63;  // 25%，见 04-wiring 的电流估算
static const uint32_t LINK_TIMEOUT_MS = 1000;

static Adafruit_NeoPixel ring(LED_COUNT, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);
static int passCount = 0;
static int failCount = 0;

// 打印一项结果，并尽量发给屏幕板（发送缓冲不够就不发，免得卡住）
static void report(const char* name, bool ok, const String& detail) {
  String line = String("[SELFTEST] ") + name + ": " + (ok ? "OK" : "FAIL") + " " + detail;
  Serial.println(line);
  if (ok) ++passCount; else ++failCount;
  String msg = String("S|") + line.substring(11) + "\n";
  if (Serial2.availableForWrite() >= (int)msg.length()) Serial2.print(msg);
}

static void checkChip() {
  uint32_t heap = ESP.getFreeHeap();
  bool ok = heap >= 100000;  // 经典蓝牙收歌至少要留这么多内存
  report("主控芯片", ok,
         String(ESP.getChipModel()) + " 版本" + ESP.getChipRevision() + "，空闲内存 " + heap / 1024 + "KB");
}

static void checkAmp() {
  I2SClass i2s;
  i2s.setPins(PIN_I2S_BCLK, PIN_I2S_LRC, PIN_I2S_DIN);
  i2s.setTimeout(100);  // 每次写最多等 100 毫秒，功放不在也不会卡住
  if (!i2s.begin(I2S_MODE_STD, 44100, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO)) {
    report("功放", false, "声音接口启动失败");
    return;
  }
  // 放 0.3 秒 1kHz 的小声“嘀”。功放不回话，只能确认数据发出去了，响没响要靠耳朵。
  const int N = 256;
  int16_t buf[N * 2];
  int16_t levelBuf[N];
  size_t sent = 0, want = 0;
  int t = 0;
  for (int block = 0; block < 52 && sent == want; ++block) {
    for (int i = 0; i < N; ++i, ++t) {
      int16_t v = (int16_t)(3000 * sinf(2.0f * PI * 1000.0f * t / 44100.0f));
      buf[2 * i] = buf[2 * i + 1] = levelBuf[i] = v;
    }
    sent += i2s.write((const uint8_t*)buf, sizeof(buf));
    want += sizeof(buf);
  }
  i2s.end();
  uint32_t level = core::averageLevel(levelBuf, N);
  if (sent == want)
    report("功放", true, String("已放 0.3 秒“嘀”声（音量值 ") + level + "），请听喇叭有没有响");
  else
    report("功放", false, String("声音数据发不出去，发了 ") + sent + "/" + want + " 字节");
}

static void checkScreenLink() {
  Serial2.begin(115200, SERIAL_8N1, PIN_UART2_RX, PIN_UART2_TX);
  while (Serial2.available()) Serial2.read();
  Serial2.print("PING\n");
  String line;
  uint32_t start = millis();
  while (millis() - start < LINK_TIMEOUT_MS) {
    while (Serial2.available()) {
      char c = (char)Serial2.read();
      if (c == '\n') {
        if (core::parseCmd(line.c_str()) == core::Cmd::Pong) {
          report("屏幕板连接", true, String("收到回应，用时 ") + (millis() - start) + "ms");
          return;
        }
        line = "";
      } else {
        line += c;
      }
    }
    delay(5);
  }
  report("屏幕板连接", false, String(LINK_TIMEOUT_MS) + "ms 内没收到回应（屏幕板没上电、没烧程序，或黄橙两根线接反）");
}

static void checkRing() {
#if SIM_SKIP_RMT
  report("彩灯环", false, "模拟器里跳过");
#else
  ring.begin();
  ring.setBrightness(LED_MAX_BRIGHTNESS);
  const uint32_t colors[] = {ring.Color(255, 0, 0), ring.Color(0, 255, 0), ring.Color(0, 0, 255)};
  for (uint32_t c : colors) {
    ring.fill(c);
    ring.show();
    delay(300);
  }
  ring.clear();
  ring.show();
  // 灯环不回话，程序只能确认数据发出去了
  report("彩灯环", true, "已依次亮红、绿、蓝，请看 12 颗灯是不是都亮了、颜色对不对");
#endif
}

void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println();
  Serial.println("[SELFTEST] 开始：歌词光盒 声音板");

  checkChip();
  checkScreenLink();  // 先开串口，后面的结果也能发给屏幕显示
  checkAmp();
  checkRing();

  String sum = String("[SELFTEST] 汇总: 通过 ") + passCount + " 项，失败 " + failCount + " 项";
  Serial.println(sum);
  String msg = "S|" + sum.substring(11) + "\n";
  if (Serial2.availableForWrite() >= (int)msg.length()) Serial2.print(msg);
}

void loop() {
  delay(1000);
}
