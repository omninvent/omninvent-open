# First power-on checklist

Do this on the table, before the boards go into the shell. Go in order. Stop at the first thing that looks wrong.

## 1. Look (power off)

- [ ] Every joint is shiny and smooth. No blobs touching a neighbor pad.
- [ ] No bare wire is touching another bare wire.
- [ ] The diode stripe faces the LED ring.
- [ ] The capacitor stripe (minus) goes to ground.
- [ ] The red wire goes to the controller's **5V** pad, and the orange wire to **3V3**. Not swapped.

## 2. Measure for shorts (power off)

Set the multimeter to the beep (continuity) mode.

- [ ] Controller 5V to GND: no beep.
- [ ] Controller 3V3 to GND: no beep.
- [ ] Ring VCC to GND: no steady beep. A short chirp is the capacitor charging and is fine.

If anything beeps steadily, find the short before going on.

## 3. First power from USB

This clock has no battery. Power always comes from USB-C. For the first time, use a computer port, not a fast charger.

- [ ] Plug the USB-C cable into the controller. If you have a USB power meter, put it in line.
- [ ] Nothing gets warm in the first 30 seconds. If something does, unplug right away.
- [ ] Measure voltage: controller 5V pad to GND reads about 4.8 to 5.2 V.
- [ ] Controller 3V3 pad to GND reads about 3.2 to 3.4 V.
- [ ] Ring VCC to GND reads about 4.0 to 4.5 V (the diode takes off about 0.7 V).

## 4. Load the self-test (only after step 3 passes)

- [ ] Follow `06-firmware/flash.md`: `pio run -e esp32c3 -t upload -t monitor`.
- [ ] The screen flashes red, green, blue, white.
- [ ] All 12 LEDs change color together.
- [ ] Then the blue does one slow breath (dim, bright, dim over about 4 seconds) with no flicker, and the LEDs turn off.
- [ ] The summary line says `8 passed, 0 failed`.
- [ ] With the rain blue on, the power meter reads under 0.5 A (2.5 W).

## 5. Only then

Put everything into the shell (`assembly.md`, step 4 on) and run the self-test once more.

## 6. Lithium battery goes last

- [ ] This clock has no lithium battery, so there is nothing to connect here.
- [ ] If you ever add one later, connect the lithium battery last: only after steps 1 to 5 all pass, with USB unplugged, and red to + only.
