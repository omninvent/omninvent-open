// Pin map. One line per entry in 04-wiring/interface.json "pins", same order.
// Both sensors share one I2C bus, so the same two GPIOs appear twice.
// Do not write GPIO numbers anywhere else in the program.
#pragma once

#define PIN_I2C_DATA  8   // distance_sensor D (SDA), via I2C header + hub
#define PIN_I2C_CLOCK 9   // distance_sensor C (SCL), via I2C header + hub
#define PIN_I2C_DATA  8   // light_sensor D (SDA), same bus, hub port 2
#define PIN_I2C_CLOCK 9   // light_sensor C (SCL), same bus, hub port 2

// I2C addresses, from interface.json "bus.i2c.added"
#define ADDR_DISTANCE_SENSOR 0x29
#define ADDR_LIGHT_SENSOR    0x10
