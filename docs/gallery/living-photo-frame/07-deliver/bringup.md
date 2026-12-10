# First Power-Up Checklist

Do this on the bench, before the parts go into the case. Go in order. Stop if any step fails.

## 1. Look (power off)

- [ ] No solder blobs bridging pins on the input board.
- [ ] No bare wire ends touching each other.
- [ ] Sensor OUT goes through the 4.7k resistor, **not** straight to the input board.
- [ ] Red sensor wire goes to the board's 5 V point. Orange input-board wire goes to 3.3 V.

## 2. Check for shorts (power off)

Set the multimeter to beep (continuity) or resistance.

- [ ] Board USB 5 V point to ground: **no beep**. Should read well above 100 ohms.
- [ ] I2C plug 3.3 V to ground: **no beep**.
- [ ] Sensor VCC to sensor GND: **no beep**.

If anything beeps, find the short before you go on.

## 3. First power: USB only

- [ ] Plug the board into a computer or a 5 V USB charger. Use a USB power meter in line if you have one.
- [ ] Watch for smoke, a hot smell, or a part getting hot. Unplug at once if so.
- [ ] Note the current on the meter (expect well under 2 A).

## 4. Measure voltages (before loading the program)

| Where | Expect |
|---|---|
| Board 5 V point to ground | 4.75-5.25 V |
| I2C plug 3.3 V to ground | 3.2-3.4 V (must **not** be 5 V) |
| Input board VCC to ground | 3.2-3.4 V |
| Input board P0 to ground, someone moving in front | about 2.7 V (never above 3.6 V) |
| Input board P0 to ground, room still | about 0 V |

## 5. Load the program and run the self-test

- [ ] Run `pio run -e esp32s3 -t upload -t monitor` in `06-firmware` (see `flash.md`).
- [ ] Wait about 1 minute after power-up so the motion sensor settles.
- [ ] Wave a hand when asked. Press the setup button when asked.
- [ ] All 8 `[SELFTEST]` lines say OK.

## Battery

This frame has no battery. If you ever add one, a lithium battery is always the last thing you connect, after all checks above pass.
