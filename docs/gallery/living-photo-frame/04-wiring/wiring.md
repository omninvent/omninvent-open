# Wiring: Living Photo Frame

The screen board does almost everything by itself: screen, Wi-Fi, memory card, USB-C power.
You only add three things: the motion sensor, a setup button, and a small "input helper" board.

## Why the helper board?

The screen uses nearly every pin on the board's chip. The maker's pin list shows no free pin on any plug.
The one plug that is open for add-ons is the **I2C plug** (4 wires: 3.3 V, ground, data, clock).
The helper board (PCF8574 type) sits on that plug and gives the sensor and button their own inputs.
Set its address to **0x20** (all address jumpers to ground). The board already uses 0x24 and 0x51.

## Parts you need

| Part | Notes |
|---|---|
| Screen board (ESP32-S3-LCD-4) | Main board |
| Motion sensor (DFRobot SEN0018) | 5 V only |
| Input helper board, PCF8574 type | Price unknown |
| 6x6 mm push button | Behind the brass cap on the back |
| 4.7k resistor, 10k resistor | Protect the helper from the sensor's 5 V signal |
| Hookup wire in 6 colors | Orange, black, blue, yellow, red, green, white |

## Wire list

| # | From | To | Color | Length | Voltage | What it does |
|---|---|---|---|---|---|---|
| 1 | Screen board I2C plug 3V3 | Helper VCC | Orange | 100 mm | 3.3 V | Powers the helper |
| 2 | Screen board I2C plug GND | Helper GND | Black | 100 mm | 0 V | Shared ground |
| 3 | Screen board I2C plug SDA (GPIO15) | Helper SDA | Blue | 100 mm | 3.3 V | Data |
| 4 | Screen board I2C plug SCL (GPIO7) | Helper SCL | Yellow | 100 mm | 3.3 V | Clock |
| 5 | Screen board 5 V point (see below) | Sensor VCC | Red | 90 mm | 5 V | Powers the sensor |
| 6 | Screen board GND | Sensor GND | Black | 90 mm | 0 V | Sensor ground |
| 7 | Sensor OUT | 4.7k resistor | Green | 80 mm | about 4 V | "Someone is here" signal |
| 8 | Between 4.7k and 10k | Helper P0 | Green | 20 mm | about 2.7 V | Safe-level signal |
| 9 | Other end of 10k | Helper GND | Black | 20 mm | 0 V | Bottom of the divider |
| 10 | Helper P1 | Button leg 1 | White | 120 mm | 3.3 V | Button signal |
| 11 | Button leg 2 | Helper GND | Black | 120 mm | 0 V | Button ground |

Lengths include slack. Trim once the parts sit in the frame.

## Check before you wire

1. **Find the 5 V point.** The sensor needs 5 V. Look on the board's wiring diagram for the USB 5 V pad. Do not guess. Do not use the VIN terminal unless you confirm it has 5 V when the board runs on USB.
2. **Check the I2C plug.** Make sure it has 3.3 V, not 5 V, with a meter. Check which wire goes where on your board version. Older versions are wired differently.
3. **Never** connect the sensor OUT wire straight to the helper. Always go through the two resistors.

## Where things go in the frame

- Sensor: bottom border, centered under the picture, lens facing out.
- Helper board and resistors: inside the back, below the screen board.
- Button: back cover, behind the brass cap.
- USB-C: plugs straight into the screen board through the back opening.

## Power

- No battery. The frame runs from a 5 V USB-C wall charger. A 2 A charger is suggested.
- Known draw: motion sensor about 0.05 mA on standby. The button draws almost nothing.
- Unknown draw: the screen board and the helper board. The maker does not publish these numbers.
- So it is **not yet confirmed** that a 2 A charger is enough. Measure the real draw with a USB power meter, with the screen at full brightness and Wi-Fi on.
