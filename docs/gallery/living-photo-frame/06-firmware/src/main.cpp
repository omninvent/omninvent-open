// Living Photo Frame - self-test.
// Checks each part once at power-up and prints one line per check:
//   [SELFTEST] <name>: OK|FAIL <details>
// Every wait has a time limit, so a missing part never stops the test.

#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include "pins.h"
#include "frame_logic.h"

static const uint32_t I2C_TIMEOUT_MS   = 50;
static const uint32_t HUMAN_WAIT_MS    = 10000;  // time to wave a hand / press the button
static const uint32_t WIFI_SCAN_MS     = 10000;

static int passed = 0;
static int failed = 0;

static void report(const char* name, bool ok, const String& details) {
    Serial.printf("[SELFTEST] %s: %s %s\n", name, ok ? "OK" : "FAIL", details.c_str());
    if (ok) passed++; else failed++;
}

static bool i2cPresent(uint8_t addr) {
    Wire.beginTransmission(addr);
    return Wire.endTransmission() == 0;
}

// Read the add-on board's 8 inputs. Returns false if it does not answer.
static bool readExpander(uint8_t& port) {
    if (Wire.requestFrom((uint16_t)I2C_ADDR_EXPANDER, (uint8_t)1) != 1) return false;
    uint32_t t0 = millis();
    while (!Wire.available()) {
        if (millis() - t0 > I2C_TIMEOUT_MS) return false;
        delay(1);
    }
    port = Wire.read();
    return true;
}

static void checkChip() {
    uint32_t flashMB = ESP.getFlashChipSize() / (1024 * 1024);
    report("Main chip and flash", flashMB >= 16, String(ESP.getChipModel()) + ", flash " + flashMB + " MB (need 16)");
}

static void checkPsram() {
    bool ok = psramFound();
    uint32_t mb = ok ? ESP.getPsramSize() / (1024 * 1024) : 0;
    report("Video memory (PSRAM)", ok && mb >= 8, ok ? String(mb) + " MB (need 8)" : String("not found"));
}

static void checkI2cDevice(const char* name, uint8_t addr) {
    bool ok = i2cPresent(addr);
    char buf[48];
    snprintf(buf, sizeof(buf), "address 0x%02X %s", addr, ok ? "answered" : "no answer");
    report(name, ok, buf);
}

static bool checkExpander() {
    uint8_t port = 0;
    bool ok = readExpander(port);
    char buf[48];
    if (ok) snprintf(buf, sizeof(buf), "inputs read 0x%02X", port);
    else    snprintf(buf, sizeof(buf), "no answer at 0x%02X", I2C_ADDR_EXPANDER);
    report("Add-on input board", ok, buf);
    return ok;
}

// Wait for a person to do something (wave, press). Gives up after HUMAN_WAIT_MS.
static void checkMotion(bool expanderOk) {
    if (!expanderOk) { report("Motion sensor", false, "skipped, add-on board missing"); return; }
    Serial.println("[SELFTEST] Wave your hand in front of the frame (10 s)...");
    uint32_t t0 = millis();
    uint8_t port;
    while (millis() - t0 < HUMAN_WAIT_MS) {
        if (readExpander(port) &&
            core::decodeExpander(port, EXP_BIT_MOTION, EXP_BIT_SETUP_BUTTON).motion) {
            report("Motion sensor", true, String("saw motion after ") + (millis() - t0) + " ms");
            return;
        }
        delay(50);
    }
    report("Motion sensor", false, "no motion seen in 10 s (sensor may need 1 minute to warm up)");
}

static void checkButton(bool expanderOk) {
    if (!expanderOk) { report("Setup button", false, "skipped, add-on board missing"); return; }
    Serial.println("[SELFTEST] Press the setup button on the back (10 s)...");
    core::Button btn(30, 3000);
    uint32_t t0 = millis();
    uint8_t port;
    while (millis() - t0 < HUMAN_WAIT_MS) {
        if (readExpander(port)) {
            bool pressed = core::decodeExpander(port, EXP_BIT_MOTION, EXP_BIT_SETUP_BUTTON).buttonPressed;
            core::ButtonEvent ev = btn.update(millis(), pressed);
            if (ev != core::ButtonEvent::None) {
                report("Setup button", true, "press seen");
                return;
            }
        }
        delay(10);
    }
    report("Setup button", false, "no press seen in 10 s");
}

static void checkWifi() {
    WiFi.mode(WIFI_STA);
    WiFi.disconnect();
    if (WiFi.scanNetworks(true) == WIFI_SCAN_FAILED) {
        report("Wi-Fi radio", false, "scan could not start");
        return;
    }
    uint32_t t0 = millis();
    int n = WIFI_SCAN_RUNNING;
    while (millis() - t0 < WIFI_SCAN_MS) {
        n = WiFi.scanComplete();
        if (n != WIFI_SCAN_RUNNING) break;
        delay(100);
    }
    if (n == WIFI_SCAN_RUNNING) report("Wi-Fi radio", false, "scan timed out");
    else if (n < 0)            report("Wi-Fi radio", false, "scan failed");
    else if (n == 0)           report("Wi-Fi radio", false, "no networks found nearby");
    else                       report("Wi-Fi radio", true, String(n) + " networks found, strongest " + WiFi.RSSI(0) + " dBm");
    WiFi.scanDelete();
}

void setup() {
    Serial.begin(115200);
    uint32_t t0 = millis();
    while (!Serial && millis() - t0 < 2000) delay(10);  // wait for USB serial, but not forever
    delay(200);
    Serial.println();
    Serial.println("[SELFTEST] Living Photo Frame self-test starting");

    Wire.begin(PIN_I2C_DATA, PIN_I2C_CLOCK, 400000);
    Wire.setTimeOut(I2C_TIMEOUT_MS);

    checkChip();
    checkPsram();
    checkI2cDevice("Screen helper chip", I2C_ADDR_BOARD_IO);
    checkI2cDevice("Clock chip", I2C_ADDR_RTC);
    bool expOk = checkExpander();
    checkMotion(expOk);
    checkButton(expOk);
    checkWifi();

    Serial.printf("[SELFTEST] SUMMARY: %d passed, %d failed\n", passed, failed);
}

void loop() {
    delay(1000);
}
