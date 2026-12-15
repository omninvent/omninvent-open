#include <Arduino.h>
#include "pins.h"
#include "core.h"
static int level = 0; static bool was_down = false;
void setup() { pinMode(PIN_LED_DATA, OUTPUT); pinMode(PIN_BUTTON, INPUT_PULLUP); }
void loop() {
  bool down = digitalRead(PIN_BUTTON) == LOW;
  if (down && !was_down) level = next_level(level);
  was_down = down; delay(20);
}
