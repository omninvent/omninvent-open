# Wiring

9 wires.

| # | From | To | Signal | Wire |
|---|---|---|---|---|
| 1 | `mcu.5V` | `ring.5V` | 5 V | 24 AWG, 70 mm, red |
| 2 | `mcu.GND` | `ring.GND` | ground | 24 AWG, 70 mm, black |
| 3 | `mcu.GPIO10` | `r1.a` | LED data | 28 AWG, 40 mm, green |
| 4 | `r1.b` | `ring.DIN` | LED data | 28 AWG, 40 mm, green |
| 5 | `mcu.GPIO4` | `encoder.A` | encoder A | 28 AWG, 60 mm, blue |
| 6 | `mcu.GPIO5` | `encoder.B` | encoder B | 28 AWG, 60 mm, yellow |
| 7 | `mcu.GND` | `encoder.C` | ground | 28 AWG, 60 mm, black |
| 8 | `mcu.GPIO6` | `encoder.SW1` | push switch | 28 AWG, 60 mm, white |
| 9 | `mcu.GND` | `encoder.SW2` | ground | 28 AWG, 60 mm, black |

## Notes

- r1 is a 330 Ohm resistor in series with the LED data line, soldered inline and covered with heat-shrink.
- Encoder A, B and the switch use the controller's internal pull-ups. Set them in firmware.
- The ring takes its 5 V from the controller board's 5 V pin, which is fed by USB. Use the thicker wire for these two.
- The ring's data input is specified for 5 V logic and the controller gives 3.3 V. This often works on short wires. If the LEDs flicker, add a level shifter.
