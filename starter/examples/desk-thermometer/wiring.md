# Wiring

8 wires.

| # | From | To | Signal | Wire |
|---|---|---|---|---|
| 1 | `mcu.3V3` | `oled.VCC` | 3.3 V | 28 AWG, 80 mm, red |
| 2 | `mcu.GND` | `oled.GND` | ground | 28 AWG, 80 mm, black |
| 3 | `mcu.GPIO6` | `oled.SDA` | I2C data | 28 AWG, 80 mm, blue |
| 4 | `mcu.GPIO7` | `oled.SCL` | I2C clock | 28 AWG, 80 mm, yellow |
| 5 | `mcu.3V3` | `sht30.VIN` | 3.3 V | 28 AWG, 60 mm, red |
| 6 | `mcu.GND` | `sht30.GND` | ground | 28 AWG, 60 mm, black |
| 7 | `mcu.GPIO6` | `sht30.SDA` | I2C data | 28 AWG, 60 mm, blue |
| 8 | `mcu.GPIO7` | `sht30.SCL` | I2C clock | 28 AWG, 60 mm, yellow |

## Notes

- The screen and the sensor share one I2C bus. Usual addresses: screen 0x3C, sensor 0x44. Confirm on the parts you buy.
- Most breakouts carry their own pull-up resistors on SDA and SCL. If neither of yours does, add 4.7 kOhm from each line to 3.3 V.
- Power comes in through the USB-C socket on the controller board.
