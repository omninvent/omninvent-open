# First power-up checklist

Do every step in order. Tick each box. If one fails, stop and fix it before going on.

This product has no battery. Never plug anything into the board's small battery socket.

## A. Before any power (on the desk, outside the frame)

- [ ] Look over the screen board, both sensor boards and the hub in good light. Look for bent pins, cracked parts, and solder that bridges two pins.
- [ ] Wiggle each header pin gently. A loose pin means a bad solder joint. Don't use that board.
- [ ] Set the board's I2C level jumper to **3.3 V**. Check it twice.
- [ ] Tag the wires W1 to W4 (see `04-wiring/wiring.md`). Match wires by their printed pin labels (+, -, C, D), never by color.
- [ ] Multimeter on the continuity (beep) setting, nothing plugged in:
  - [ ] Board I2C header: VCC to GND must **not** beep.
  - [ ] Hub: + to - must not beep.
  - [ ] Each sensor board: + to - must not beep.
- [ ] Find out which way the adapter's switch is ON. With the adapter plugged into the wall and nothing else on the cable, plug the cable into a USB-C power meter (in tools list). Flip the switch: the position that shows about 5 V is ON. Mark it with tape. Don't open the adapter or cut its cable.

## B. First power, from a computer, sensors unplugged

- [ ] Plug only the board into a computer with a USB-C data cable, port marked **USB**. No sensors yet.
- [ ] Nothing gets hot within 1 minute (touch the back of the board lightly). Any hot spot or smell: unplug at once.
- [ ] Measure DC volts on the board's I2C header: VCC to GND reads about 3.3 V (3.2 to 3.4). If it reads near 5 V, unplug and fix the jumper.

## C. Sensors, one at a time

- [ ] Unplug. Connect the hub, then the distance sensor only. Plug back in. Measure hub + to - : about 3.3 V.
- [ ] Unplug. Add the light sensor. Plug back in. Measure again.

## D. Load the self-test

- [ ] Only now load the program: follow `06-firmware/flash.md`.
- [ ] Read the report on the **UART** port. Expect the results listed in `06-firmware/selftest.json`: chip OK, both addresses 0x10 and 0x29 found, 2000 of 2000 distance ID reads, 500 of 500 light reads.
- [ ] The screen glows evenly (no picture yet, that's expected).
- [ ] Cover the light sensor with a fingertip. The live light lines drop near 0.
- [ ] Switch to the 5 V 3 A adapter (switch ON). Run the self-test again. Same results.

## E. Again after it goes into the frame

Desk results don't count once it's closed up. After assembly, with the tray screws only snug:

- [ ] Run the self-test again. Both sensors still found. Cables can get pinched under the tray.
- [ ] Light sensor: it now looks out through the 3 mm hole in the **left rail** (not the bottom rail, as the wiring sheet says). Cover that hole: reading drops near 0.
- [ ] Distance sensor, once the full program is loaded: hand at 30 cm in front of the 7 mm hole reads about 300 mm. No hand reads over 1500 mm. Stand at 1 m and 1.5 m in dark clothes and check it still sees you.
- [ ] Wi-Fi (full program): open the upload page from your phone with the frame hung in its real spot.
- [ ] Leave it on for 1 hour. Feel the back tray. It should be warm at most.
- [ ] If the screen goes dark after you touched the sensor cables, unplug the hub. A pinched sensor cable can freeze the screen too.
