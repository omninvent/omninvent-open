# Pebble Weather Clock: wiring table

Three boards, 15 wires, three tiny extra parts. Use thin silicone wire (26-28 AWG) and solder every joint. Cover bare joints with heat-shrink.

Before you solder, check the printed labels on each board. We could not open the makers' pin pages, so the labels below are the usual ones, not checked against your exact boards.

## Parts

| Short name | Part |
| --- | --- |
| Controller | Waveshare ESP32-C3-Zero |
| Screen | Waveshare 1.54 inch LCD module (ST7789) |
| Ring | DFRobot 12-LED ring (WS2812) |
| Diode | 1N4007 diode |
| Resistor | 330 ohm resistor |
| Capacitor | 100 uF, 10 V capacitor |

## Controller to screen (8 wires, about 80 mm each)

| # | From (controller) | To (screen) | Color | What it carries |
| --- | --- | --- | --- | --- |
| 1 | 3V3 | VCC | orange | 3.3 V power |
| 2 | GND | GND | black | Ground |
| 3 | GPIO4 | CLK | yellow | Data clock |
| 4 | GPIO6 | DIN | blue | Picture data |
| 5 | GPIO7 | CS | green | "Listen now" signal |
| 6 | GPIO5 | DC | white | Pixels or command |
| 7 | GPIO3 | RST | gray | Restart the screen |
| 8 | GPIO1 | BL | purple | Backlight brightness |

## Controller to LED ring (with the three extra parts)

| # | From | To | Color | Length | What it carries |
| --- | --- | --- | --- | --- | --- |
| 9 | Controller 5V | Diode, plain end (A) | red | 60 mm | 5 V power |
| 10 | Diode, striped end (K) | Ring VCC | red | 40 mm | About 4.2 V power |
| 11 | Controller GND | Ring GND | black | 100 mm | Ground |
| 12 | Controller GPIO0 | Resistor, either leg | brown | 60 mm | LED color data |
| 13 | Resistor, other leg | Ring DIN | brown | 40 mm | LED color data |
| 14 | Capacitor + leg | Ring VCC | red | 10 mm | Smoothing |
| 15 | Capacitor - leg (striped side) | Ring GND | black | 10 mm | Smoothing |

Put the capacitor right at the ring's power pads. If the ring has both DIN and DOUT pads, use DIN. DOUT is for chaining more rings.

## Watch out

- The diode has a stripe. The stripe end faces the ring. Backwards, the ring gets no power.
- The capacitor has a stripe for its minus leg. Backwards, it can pop.
- Do not swap 5V and 3V3. 5 V into the screen's logic or the controller's 3V3 pin can kill it.
- The USB-C port on the controller is the only power input. Plug it in only after all wires are checked.

## Power at a glance

About 0.76 W on average and about 2.24 W at the worst moment, under the 2.5 W limit. This only holds if the software keeps the ring at 25% brightness or less. Any 5 V / 1 A phone charger is enough.
