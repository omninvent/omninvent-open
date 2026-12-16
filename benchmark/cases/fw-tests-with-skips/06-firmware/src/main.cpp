#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include "pins.h"
#include "core.h"
static Adafruit_NeoPixel ring(12, PIN_LED_DATA, NEO_GRB + NEO_KHZ800);
static int level = 0; static bool was_down = false;
static void show() { ring.setBrightness(brightness(level)); ring.fill(ring.Color(255, 255, 255)); ring.show(); }
void setup() { pinMode(PIN_BUTTON, INPUT_PULLUP); ring.begin(); show(); }
void loop() {
  bool down = digitalRead(PIN_BUTTON) == LOW;
  if (down && !was_down) { level = next_level(level); show(); }
  was_down = down; delay(20);
}
