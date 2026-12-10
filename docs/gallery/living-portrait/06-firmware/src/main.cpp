// Living Portrait - power-on self-test.
// Checks each part it can reach, prints one line per check:
//   [SELFTEST] <name>: OK|FAIL <details>
// and ends with "[SELFTEST] SUMMARY: N passed, M failed".
// Every wait has a time limit, so a missing part never stops the test.
// After the summary it keeps printing live light readings, so you can cover
// the light sensor and watch the brightness change (no time limit on that).
#include <Arduino.h>
#include <Wire.h>
#include "pins.h"
#include "portrait_core.h"

// No RMT LEDs in this product; the flag is kept for the simulator build.
#ifndef SIM_SKIP_RMT
#define SIM_SKIP_RMT 0
#endif

static const uint32_t I2C_HZ          = 100000;
static const uint16_t I2C_TIMEOUT_MS  = 50;
static const int      SCAN_ROUNDS     = 3;     // sensors can be slow to answer right after power-up
static const uint32_t SCAN_GAP_MS     = 1000;
static const int      ID_READS        = 2000;  // enough reads to catch a flaky cable
static const int      READBACK_ROUNDS = 500;

// CH422G IO expander on the board (maker's wiki): it uses fixed command addresses.
static const uint8_t CH422G_SET = 0x24;   // mode register
static const uint8_t CH422G_OUT = 0x38;   // output pins EXIO0..7

static int passed = 0, failed = 0;

static void report(const char* name, bool ok, const String& detail) {
    Serial.printf("[SELFTEST] %s: %s %s\n", name, ok ? "OK" : "FAIL", detail.c_str());
    if (ok) passed++; else failed++;
}

// ---- small I2C helpers, each with a time limit ----
static bool i2cPing(uint8_t addr) {
    Wire.beginTransmission(addr);
    return Wire.endTransmission() == 0;
}

static bool i2cWrite8(uint8_t addr, uint8_t value) {
    Wire.beginTransmission(addr);
    Wire.write(value);
    return Wire.endTransmission() == 0;
}

static bool i2cReadRegs(uint8_t addr, uint8_t reg, uint8_t* buf, uint8_t n) {
    Wire.beginTransmission(addr);
    Wire.write(reg);
    if (Wire.endTransmission(false) != 0) return false;
    if (Wire.requestFrom(addr, n) != n) return false;
    uint32_t t0 = millis();
    for (uint8_t i = 0; i < n; i++) {
        while (!Wire.available()) { if (millis() - t0 > I2C_TIMEOUT_MS) return false; }
        buf[i] = Wire.read();
    }
    return true;
}

// VEML7700 registers are 16-bit, low byte first.
static bool vemlWrite(uint8_t reg, uint16_t v) {
    Wire.beginTransmission(ADDR_LIGHT_SENSOR);
    Wire.write(reg);
    Wire.write(v & 0xFF);
    Wire.write(v >> 8);
    return Wire.endTransmission() == 0;
}

static bool vemlRead(uint8_t reg, uint16_t& v) {
    uint8_t b[2];
    if (!i2cReadRegs(ADDR_LIGHT_SENSOR, reg, b, 2)) return false;
    v = (uint16_t)b[0] | ((uint16_t)b[1] << 8);
    return true;
}

// ---- checks ----
static void checkChip() {
    uint32_t flash = ESP.getFlashChipSize();
    bool ok = flash >= 8UL * 1024 * 1024;
    report("Main chip", ok, String(ESP.getChipModel()) + ", flash " + String(flash / 1024 / 1024) +
           " MB (expect 8 MB), 1 check");
}

static bool lightFound = false, distanceFound = false;

static void checkBusScan() {
    uint8_t found[128];
    size_t n = 0;
    const uint8_t expected[] = {ADDR_DISTANCE_SENSOR, ADDR_LIGHT_SENSOR};
    int rounds = 0, missing = 2;
    for (rounds = 1; rounds <= SCAN_ROUNDS; rounds++) {
        n = 0;
        for (uint8_t a = 0x08; a <= 0x77; a++) if (i2cPing(a)) found[n++] = a;
        missing = core::missingAddresses(found, n, expected, 2);
        if (missing == 0) break;
        if (rounds < SCAN_ROUNDS) delay(SCAN_GAP_MS);
    }
    if (rounds > SCAN_ROUNDS) rounds = SCAN_ROUNDS;
    String list;
    for (size_t i = 0; i < n; i++) { char s[6]; snprintf(s, sizeof s, " 0x%02X", found[i]); list += s; }
    if (n == 0) list = " none";
    report("I2C bus scan", missing == 0,
           String("checked 112 addresses x ") + rounds + " round(s); found" + list +
           "; need 0x10 light and 0x29 distance, missing " + missing);
}

static void checkExpander() {
    // Set expander pins to output, then all high: backlight on, LCD/touch out of
    // reset, SD card not selected. All of these are the normal resting state.
    int acks = 0, done = 0;
    const int tries = 200;
    for (int i = 0; i < tries; i++) {
        bool a = i2cWrite8(CH422G_SET, 0x01);
        bool b = i2cWrite8(CH422G_OUT, 0xFF);
        done++;
        if (a && b) acks++;
        if (done - acks > 20) break;   // clearly not there
    }
    report("IO expander (screen light, SD select)", done > 0 && acks == tries,
           String(acks) + " of " + done + " write pairs answered (expect " + tries +
           "); the screen should now glow with no picture");
}

static void checkDistance() {
    core::CommStats s; core::commReset(s);
    for (int i = 0; i < ID_READS; i++) {
        uint8_t id[2] = {0, 0};
        bool r = i2cReadRegs(ADDR_DISTANCE_SENSOR, 0xC0, id, 2);
        core::commRecord(s, r, id[0] == 0xEE && id[1] == 0xAA);   // VL53L0X model ID
        if (s.noReply > 20) break;   // clearly not there, don't wait 2000 timeouts
    }
    distanceFound = core::commPassed(s);
    report("Distance sensor ID", distanceFound,
           String(s.ok) + " of " + s.total + " ID reads right (expect 0xEE 0xAA), " +
           s.wrongValue + " wrong, " + s.noReply + " no reply");
}

static void checkLight() {
    // Write two different settings and read each back. A good cable returns exactly
    // what was written; a bad one shows mismatches.
    core::CommStats s; core::commReset(s);
    const uint16_t testCfg = 0x1800;   // gain x1/4, still a normal setting
    for (int i = 0; i < READBACK_ROUNDS; i++) {
        uint16_t want = (i & 1) ? core::VEML7700_CONFIG : testCfg;
        uint16_t got = 0xFFFF;
        bool r = vemlWrite(0x00, want) && vemlRead(0x00, got);
        core::commRecord(s, r, got == want);
        if (s.noReply > 20) break;
    }
    vemlWrite(0x00, core::VEML7700_CONFIG);   // leave it on the setting we use
    lightFound = core::commPassed(s);
    report("Light sensor settings", lightFound,
           String(s.ok) + " of " + s.total + " write/read-back pairs matched, " +
           s.wrongValue + " wrong, " + s.noReply + " no reply");
}

static core::Dimmer dimmer(core::defaultDimmer());

static void checkDimmingChain() {
    if (!lightFound) { report("Night dimming chain", false, "0 readings, light sensor not working"); return; }
    delay(120);   // one 100 ms measurement must finish after power-on
    int good = 0, reads = 10;
    float lux = 0;
    for (int i = 0; i < reads; i++) {
        uint16_t raw;
        if (vemlRead(0x04, raw)) { good++; lux = core::veml7700Lux(raw); }
        delay(110);
    }
    int pct = dimmer.update(lux);
    report("Night dimming chain", good == reads,
           String(good) + " of " + reads + " light readings; room " + String(lux, 1) +
           " lux -> screen " + pct + "%");
}

void setup() {
    Serial.begin(115200);
    uint32_t t0 = millis();
    while (!Serial && millis() - t0 < 2000) delay(10);
    delay(500);
    Serial.println();
    Serial.println("Living Portrait self-test");

    Wire.begin(PIN_I2C_DATA, PIN_I2C_CLOCK, I2C_HZ);
    Wire.setTimeOut(I2C_TIMEOUT_MS);

    Serial.println("--- Level 1: talk to each part, nothing moves ---");
    checkChip();
    checkBusScan();
    checkExpander();
    checkDistance();
    checkLight();

    Serial.println("--- Level 2: move one part gently --- none in this product (nothing moves)");

    Serial.println("--- Level 3: whole frame ---");
    checkDimmingChain();

    Serial.printf("[SELFTEST] SUMMARY: %d passed, %d failed\n", passed, failed);
    Serial.println("Live light readings follow. Cover the light hole with a finger to see it drop.");
}

void loop() {
    static uint32_t last = 0;
    if (millis() - last < 2000) { delay(20); return; }
    last = millis();
    uint16_t raw;
    if (vemlRead(0x04, raw)) {
        float lux = core::veml7700Lux(raw);
        Serial.printf("[LIVE] light %.1f lux -> screen %d%%\n", lux, dimmer.update(lux));
    } else {
        vemlWrite(0x00, core::VEML7700_CONFIG);   // retry: sensor may have been re-plugged
        Serial.println("[LIVE] light sensor not answering, retrying");
    }
}
