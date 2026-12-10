# Living Portrait: wiring table

There are only three cables in this frame: power, one sensor cable from the board to a small splitter (the "hub"), and one short cable from the hub to each sensor. No soldering.

## How to look at it

Lay the frame face down on a soft towel, top edge away from you. You are looking at the back of the screen board. Left and right are swapped compared with the front.

```
            TOP (away from you)
   +--------------------------------------+
   |   frame rail (hollow)                |
   |    +----------------------------+    |
   |    |                            |    |
   |    |   back of screen board     |    |
   |    |   (BOOT / RESET buttons,   |    |
   |    |    microSD slot, headers)  |    |
   |    |                            |    |
   |    |  [I2C header]--W2--+       |    |
   |    |                    |       |    |
   |    |               [ I2C hub ]  |    |  <- foam-taped to back panel,
   |    |                 |     |    |    |     in the gap behind the board
   |    | USB-C <-W1-+    |     |    |    |
   |    +------------|---|-----|----+    |
   |                 |   W4    W3        |
   |  bottom rail:   | [light] [dist]    |  <- in the hollow, eyes face the room
   +-----------------|--------------------+
                 power cable exits the bottom notch
            BOTTOM (toward you)
```

Positions of the header and the USB-C port on the board are not published. The sketch shows the plan from step 3. Step 5 checks them against the real board.

## Every wire

Match wires by their tag, never by color. Colors differ between sellers.

| Tag | From | To | Voltage | Length | What it does |
|---|---|---|---|---|---|
| W1 | Wall adapter USB-C plug | Board USB-C port marked **USB** (not the one marked UART) | 5 V | ~180 mm inside the frame | Powers everything |
| W2a | Board I2C header, VCC | Hub input + | 3.3 V | ~150 mm | Sensor power |
| W2b | Board I2C header, GND | Hub input − | 0 V | ~150 mm | Sensor ground |
| W2c | Board I2C header, SCL (GPIO 9) | Hub input C | 3.3 V logic | ~150 mm | Clock signal |
| W2d | Board I2C header, SDA (GPIO 8) | Hub input D | 3.3 V logic | ~150 mm | Data signal |
| W3 (a–d) | Hub output 1: + − C D | Distance sensor + − C D | 3.3 V | ~100 mm | Distance sensor, one 4-wire plug cable |
| W4 (a–d) | Hub output 2: + − C D | Light sensor + − C D | 3.3 V | ~100 mm | Light sensor, one 4-wire plug cable |

W2 is two pieces: the lead that comes with the board (board plug to Dupont pins) and a Gravity-to-Dupont cable into the hub. The board header's pin order is not published. Match each pin by the label printed next to it, then cover the joint with heat-shrink.

Wire thickness: all cables are used as supplied. Their exact gauge is not stated by the sellers.

## Ports: what is used and what stays empty

| Port on the screen board | Have | Used |
|---|---|---|
| USB-C "USB" | 1 | W1 power |
| USB-C "UART" | 1 | empty |
| I2C header | 1 | W2 (both sensors share it through the hub) |
| Sensor / ADC header | 1 | empty |
| UART, CAN, RS485 headers | 3 | empty |
| Battery socket | 1 | empty. Never plug a battery in. |
| microSD slot | 1 | the clip card |

Each ground and each power pin carries one wire. The hub is the only place wires split.

## Before closing the frame

1. Set the board's I2C level jumper to **3.3 V**.
2. Plug the microSD card in.
3. Stick the hub to the back panel with foam tape, behind the lower part of the board. Tie spare cable to the two cable-tie mounts.
4. Feed W3 and W4 through the slot in the bottom rail's inner wall to the sensors.
5. Lay W1 in the channel on the back panel and out the bottom notch.

## Power

- The switch on the adapter cable turns everything off. There is no battery, no charger and no step-down module.
- Average draw is about 470 mA. The adapter gives 3000 mA. Plenty.
- Pull the plug and it is off. Plug it back in and it starts by itself.

## Quick checks (no tools, no opening the frame)

| What | Do this | You should see |
|---|---|---|
| Both sensors connected | Open the frame's web page, go to Check | Devices 0x10 and 0x29 listed |
| Distance sensor | Hand 30 cm in front of the small round hole, 2 seconds | About 300 mm; more than 1500 mm when you move away |
| Light sensor | Fingertip over the tiny clear dot, 2 seconds | Light reading drops near 0; phone flashlight makes it jump |
| Setup pinhole | Press once | Screen goes black, portrait returns within ~10 s |
| Setup mode | Press the pinhole 3 times within 5 seconds | Frame shows its own Wi-Fi name for setup |

If the screen goes dark and clips stop after you touched the sensor cables, unplug W2 at the hub. The sensor wires share a line with the screen's backlight control, so a crushed cable can stop the screen.

## Things not yet known

- Where exactly the I2C header and the USB-C port sit on the board.
- The pin order of the board's I2C header.
- Whether the sensors ship with their 4-wire cables, and how long the board's included lead is.
- The price of the hub and the Gravity-to-Dupont cable.
- The board's current with the backlight off.
