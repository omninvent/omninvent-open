// Pin map. One line per row in 04-wiring/interface.json. Do not hard-code pin numbers anywhere else.
#pragma once

#define PIN_SPI_CLOCK               4   // screen CLK
#define PIN_SPI_DATA_MOSI           6   // screen DIN
#define PIN_SCREEN_SELECT           7   // screen CS
#define PIN_DATA_COMMAND            5   // screen DC
#define PIN_SCREEN_RESET            3   // screen RST
#define PIN_BACKLIGHT_DIMMING_PWM   1   // screen BL
#define PIN_LED_RING_DATA           0   // LED ring DIN (through 330 ohm)
