# Dial lamp

A round desk lamp the size of a coaster. A ring of 16 colour LEDs glows through a printed diffuser. Turn the knob on top to dim it. Press the knob to change colour. USB-C powered, no battery.

- Round body, 90 mm across, about 36 mm tall without the knob.
- The knob sits in the centre of the light.
- Four printed parts: base, deck, diffuser, knob.

## What was decided

| Question | Choice | Why |
|---|---|---|
| Controller | ESP32-C3-Zero board | Small, USB-C on board |
| Light | 16-LED WS2812B ring | One data wire, even glow under a diffuser |
| Input | EC11 rotary encoder with push switch | Turn and press on one shaft |
| Power | USB-C on the controller board, 5 V straight to the ring | No extra regulator |

## Not settled

- The ring and encoder sizes are estimates from listings. Measure yours and change the numbers at the top of `enclosure.py`.
- Sixteen LEDs at full white can draw close to 1 A (estimate, about 60 mA each). A USB port may give less. Cap the brightness in firmware and measure with a USB meter.
- The diffuser is a press fit. Expect to tune `FIT` for your printer.
- Nobody has built this. Treat every dimension as a first guess.
