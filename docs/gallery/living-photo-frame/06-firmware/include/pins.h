// Pin map. One line per entry in 04-wiring/interface.json "pins".
// Use these names everywhere. Do not type GPIO numbers anywhere else.
#pragma once

#define PIN_I2C_DATA   15  // I2C data  -> add-on board SDA (shared bus: 0x24 helper chip, 0x51 clock chip, 0x20 add-on)
#define PIN_I2C_CLOCK   7  // I2C clock -> add-on board SCL (400 kHz)

// Add-on board (PCF8574 type) inputs, from interface.json "expander_pins".
// These are bit numbers on the add-on board, not GPIO numbers.
#define EXP_BIT_MOTION        0  // P0: motion sensor, high = someone there
#define EXP_BIT_SETUP_BUTTON  1  // P1: setup button, low = pressed

// I2C addresses named in interface.json notes.
#define I2C_ADDR_EXPANDER   0x20  // add-on input board
#define I2C_ADDR_BOARD_IO   0x24  // board's own helper chip (screen side)
#define I2C_ADDR_RTC        0x51  // board's own clock chip
