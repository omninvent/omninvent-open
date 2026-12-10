// Pebble Weather Clock - power-on self-test.
// Checks each part one by one and prints one line per check:
//   [SELFTEST] <name>: OK|FAIL <details>
// then a final SUMMARY line. Each check also paints one row on the screen:
// green = OK, red = FAIL, top to bottom in the order below.
// Nothing here waits forever: every wait has a time limit.

#ifndef SIM_SKIP_RMT
#define SIM_SKIP_RMT 0
#endif

#include <Arduino.h>
#include <SPI.h>
#include <WiFi.h>

#include "clock_core.h"
#include "pins.h"

static int passed = 0, failed = 0, row = 0;
static bool screenReady = false;

// ---------------- Screen (ST7789, 240 x 240) ----------------
// The screen has no wire to answer back, so the program cannot tell if it is there.
// It shows color flashes and result rows; a person checks them by eye.
static const int W = 240, H = 240, ROWS = 8;
static SPIClass& spi = SPI;

static void lcdCmd(uint8_t c) {
  digitalWrite(PIN_DATA_COMMAND, LOW);
  digitalWrite(PIN_SCREEN_SELECT, LOW);
  spi.transfer(c);
  digitalWrite(PIN_SCREEN_SELECT, HIGH);
}
static void lcdData(const uint8_t* d, size_t n) {
  digitalWrite(PIN_DATA_COMMAND, HIGH);
  digitalWrite(PIN_SCREEN_SELECT, LOW);
  for (size_t i = 0; i < n; ++i) spi.transfer(d[i]);
  digitalWrite(PIN_SCREEN_SELECT, HIGH);
}
static void lcdCmdData(uint8_t c, std::initializer_list<uint8_t> d) {
  lcdCmd(c);
  lcdData(d.begin(), d.size());
}
static void lcdFill(int x, int y, int w, int h, uint16_t color) {
  lcdCmdData(0x2A, {uint8_t(x >> 8), uint8_t(x), uint8_t((x + w - 1) >> 8), uint8_t(x + w - 1)});
  lcdCmdData(0x2B, {uint8_t(y >> 8), uint8_t(y), uint8_t((y + h - 1) >> 8), uint8_t(y + h - 1)});
  lcdCmd(0x2C);
  digitalWrite(PIN_DATA_COMMAND, HIGH);
  digitalWrite(PIN_SCREEN_SELECT, LOW);
  for (long i = 0; i < (long)w * h; ++i) spi.transfer16(color);
  digitalWrite(PIN_SCREEN_SELECT, HIGH);
}
static void lcdInit() {
  pinMode(PIN_SCREEN_SELECT, OUTPUT);
  pinMode(PIN_DATA_COMMAND, OUTPUT);
  pinMode(PIN_SCREEN_RESET, OUTPUT);
  digitalWrite(PIN_SCREEN_SELECT, HIGH);
  spi.begin(PIN_SPI_CLOCK, -1, PIN_SPI_DATA_MOSI, PIN_SCREEN_SELECT);
  spi.beginTransaction(SPISettings(20000000, MSBFIRST, SPI_MODE3));
  digitalWrite(PIN_SCREEN_RESET, LOW);
  delay(20);
  digitalWrite(PIN_SCREEN_RESET, HIGH);
  delay(150);
  lcdCmd(0x01); delay(150);          // software reset
  lcdCmd(0x11); delay(120);          // wake up
  lcdCmdData(0x3A, {0x55});          // 16-bit color
  lcdCmdData(0x36, {0x00});          // normal orientation
  lcdCmd(0x21);                      // color inversion on (IPS panels need it)
  lcdCmd(0x13);                      // normal display mode
  lcdCmd(0x29); delay(20);           // display on
}

// ---------------- Result printing ----------------
static void report(const char* name, bool ok, const char* detail) {
  Serial.printf("[SELFTEST] %s: %s %s\n", name, ok ? "OK" : "FAIL", detail);
  ok ? ++passed : ++failed;
  if (screenReady && row < ROWS) {
    const int h = H / ROWS;
    lcdFill(0, row * h, W, h - 2, ok ? 0x07E0 : 0xF800);  // green or red row
  }
  ++row;
}

// ---------------- LED ring (12 x WS2812 on one data wire) ----------------
static bool ringShow(core::Rgb c) {
#if SIM_SKIP_RMT
  (void)c;
  return false;
#else
  static rmt_data_t bits[core::RING_LEDS * 24];
  const uint8_t grb[3] = {c.g, c.r, c.b};  // this LED type wants green, red, blue
  int k = 0;
  for (int led = 0; led < core::RING_LEDS; ++led)
    for (int ch = 0; ch < 3; ++ch)
      for (int b = 7; b >= 0; --b) {
        const bool one = grb[ch] & (1 << b);
        bits[k].level0 = 1;  bits[k].duration0 = one ? 8 : 4;   // 0.1 us steps
        bits[k].level1 = 0;  bits[k].duration1 = one ? 4 : 8;
        ++k;
      }
  return rmtWrite(PIN_LED_RING_DATA, bits, k, 100 /* ms limit */);
#endif
}

static void testRing() {
#if SIM_SKIP_RMT
  report("LED ring", false, "skipped in simulator");
#else
  if (!rmtInit(PIN_LED_RING_DATA, RMT_TX_MODE, RMT_MEM_NUM_BLOCKS_1, 10000000)) {
    report("LED ring", false, "could not start the LED signal output");
    return;
  }
  // Red, green, blue, then the real rain glow, each about half a second, all at capped brightness.
  const core::Rgb steps[] = {core::capColor({255, 0, 0}), core::capColor({0, 255, 0}),
                             core::capColor({0, 0, 255}), core::rainColor(80)};
  bool sent = true;
  for (const auto& s : steps) { sent &= ringShow(s); delay(500); }
  // One slow rain "breath": dim -> bright -> dim over 4 seconds, about 50 updates a second.
  for (uint32_t t = 0; t <= core::RAIN_PULSE_MS; t += 20) {
    sent &= ringShow(core::rainPulse(80, t));
    delay(20);
  }
  delayMicroseconds(300);
  sent &= ringShow({0, 0, 0});
  report("LED ring", sent, sent ? "signal sent; ring should flash red, green, blue, blue, breathe blue once, then go dark"
                                : "signal did not finish in time");
#endif
}

// ---------------- Checks ----------------
static void testChip() {
  char d[96];
  snprintf(d, sizeof d, "%s rev %d, %d core, %lu MHz", ESP.getChipModel(), ESP.getChipRevision(),
           ESP.getChipCores(), (unsigned long)ESP.getCpuFreqMHz());
  report("Controller chip", String(ESP.getChipModel()).indexOf("C3") >= 0, d);
}

static void testFlash() {
  char d[48];
  const uint32_t mb = ESP.getFlashChipSize() / (1024 * 1024);
  snprintf(d, sizeof d, "%lu MB (need 4 MB)", (unsigned long)mb);
  report("Program memory", mb >= 4, d);
}

static void testRam() {
  char d[48];
  const uint32_t kb = ESP.getFreeHeap() / 1024;
  snprintf(d, sizeof d, "%lu KB free (need 100 KB)", (unsigned long)kb);
  report("Working memory", kb >= 100, d);
}

static void testScreen() {
  lcdInit();
  screenReady = true;
  const uint16_t flashes[] = {0xF800, 0x07E0, 0x001F, 0xFFFF};  // red, green, blue, white
  for (uint16_t c : flashes) { lcdFill(0, 0, W, H, c); delay(300); }
  lcdFill(0, 0, W, H, 0x0000);
  report("Screen", true, "picture sent; the screen cannot answer back, so check by eye: red, green, blue, white flashes");
}

static void testBacklight() {
  if (!ledcAttach(PIN_BACKLIGHT_DIMMING_PWM, 5000, 8)) {
    report("Screen backlight", false, "dimming output did not start");
    return;
  }
  for (int v = 255; v >= 20; v -= 5) { ledcWrite(PIN_BACKLIGHT_DIMMING_PWM, v); delay(10); }
  for (int v = 20; v <= 255; v += 5) { ledcWrite(PIN_BACKLIGHT_DIMMING_PWM, v); delay(10); }
  report("Screen backlight", true, "screen should dim and come back");
}

static void testWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  if (WiFi.scanNetworks(true) == WIFI_SCAN_FAILED) {  // start scan in the background
    report("Wi-Fi radio", false, "scan would not start");
    return;
  }
  const uint32_t t0 = millis();
  int n = WIFI_SCAN_RUNNING;
  while ((n = WiFi.scanComplete()) == WIFI_SCAN_RUNNING && millis() - t0 < 10000) delay(50);
  char d[64];
  if (n < 0) {
    snprintf(d, sizeof d, "no answer from the radio in 10 s (code %d)", n);
    report("Wi-Fi radio", false, d);
  } else {
    snprintf(d, sizeof d, "found %d networks nearby", n);
    report("Wi-Fi radio", n > 0, n > 0 ? d : "radio works but found no networks; check the router is on");
  }
  WiFi.scanDelete();
  WiFi.mode(WIFI_OFF);
}

static void testLogic() {
  // Quick on-chip run of the rain-glow rule and clock text, same code the tests check on a PC.
  core::RainGlow g;
  char t[12];
  const bool ok = !g.update(40) && g.update(60) && g.update(35) && !g.update(10) &&
                  core::formatTime12(19, 7, t, sizeof t) && strcmp(t, "7:07 PM") == 0 &&
                  core::ringCurrentMa(core::rainColor(100)) <= 72 &&
                  core::rainPulse(100, 2000).b == core::RING_CAP &&
                  core::rainPulse(100, 0).b < core::rainPulse(100, 1000).b;
  report("Clock logic", ok, ok ? "rain rule, breathing glow, time text, and brightness cap all correct"
                               : "logic gave a wrong answer");
}

void setup() {
  Serial.begin(115200);
  const uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 3000) delay(10);  // give the computer up to 3 s to listen
  delay(200);
  Serial.println();
  Serial.println("[SELFTEST] Pebble Weather Clock self-test starting");

  testChip();
  testFlash();
  testRam();
  testScreen();
  testBacklight();
  testRing();
  testWifi();
  testLogic();

  Serial.printf("[SELFTEST] SUMMARY: %d passed, %d failed\n", passed, failed);
}

void loop() { delay(1000); }
