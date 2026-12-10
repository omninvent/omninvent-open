# Desk thermometer

A small box for a desk. It shows room temperature and humidity on a small screen. USB-C powered, no battery.

- Screen faces up through a window in the lid.
- Sensor sits at the back, behind vent slots, away from the controller's heat.
- Fits inside 70 x 50 x 35 mm.
- Two printed parts: shell and lid. Six M2 self-tapping screws.

## What was decided

| Question | Choice | Why |
|---|---|---|
| Controller | ESP32-C3-Zero board | Small, USB-C on board, 3.3 V logic |
| Screen | 0.96-inch SSD1306 OLED, I2C | Four wires, readable at arm's length |
| Sensor | SHT30 breakout, I2C | Shares the two bus wires with the screen |
| Power | USB-C on the controller board | No battery to charge or protect |

## Not settled

- Board and module sizes are from listings where marked "estimate". Measure the parts you buy and change the numbers at the top of `enclosure.py`.
- Nobody has built this. Treat every dimension as a first guess.
