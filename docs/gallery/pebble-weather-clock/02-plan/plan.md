# Pebble Weather Clock: Plan and Route

**Verdict: we can build it.** We'll use ready-made boards in a 3D-printed pebble (Route A). The parts cost 113.68 CNY, under the 144 CNY cap. That leaves about 30 CNY for the shell, which we haven't priced yet.

## Similar products

| Product | What it does | Price |
| --- | --- | --- |
| [GeekMagic SmallTV](https://www.notebookcheck.net/This-smart-display-with-WiFi-costs-just-8.1315631.0.html) | Tiny cube with a 1.54" color screen. Shows time and weather over Wi-Fi. No rain light. | About $8 on sale. Resellers ask up to about $100. |
| [LaMetric Time](https://www.newegg.com/lametric-time-wifi-wi-fi-clock-for-smart-home/p/35A-002D-00001) | Wi-Fi pixel clock with a speaker. Shows chance of rain. Big, boxy, needs an app. | About $196-$200 |
| [Ambient Orb](https://phys.org/news/2006-03-devices-weather-at-a-glance.pdf) | Glowing frosted ball (2002) that changed color with weather data. No screen. | Unknown. No longer sold. |

Nobody else sells a pebble-shaped clock with a rain glow. The cheap screen clocks prove the electronics are simple. Our selling points are the shape and the glow.

## Key parts

| Part | Model | Qty | Price (CNY) | Size (mm) | Size from |
| --- | --- | --- | --- | --- | --- |
| Wi-Fi controller board | Waveshare ESP32-C3-Zero | 1 | 19.19 | 23.5 x 18 x ? | third-party listing |
| 1.54" color screen | Waveshare 1.54inch LCD Module (ST7789) | 1 | 49.49 | 50 x 35 x ? | Waveshare page |
| 12-LED light ring | DFRobot WS2812-12 (DFR0888-12) | 1 | 35.00 | 47 round x ? | DFRobot / DigiKey |
| Small parts (wires, screws, diffuser) | mixed | 1 | 10.00 (estimate) | - | not checked |
| **Total** | | | **113.68** | | |

The prices for the controller, screen, and ring come from our checked parts list. The 10 CNY for small parts is a guess. We haven't checked it on a store page. "?" means the thickness isn't published. We'll check it in the 3D step. The shell, the USB-C cable, and the charger are not included.

## The hard part: the blue glow

We need a soft, even glow from a smooth stone, with no bright dots and no holes.

- **LED ring under a frosted band (chosen).** Even light, any color, one data wire. It costs 35 CNY. The software must also limit brightness to keep power use low.
- **A few plain blue LEDs.** Cheap, but they show up as bright spots and need hand-soldered resistors.
- **Turn the screen blue.** Free, but it isn't a glow, and you'd miss it from across the room.

## Route: A (ready-made boards)

The widest part is the screen (50 x 35 mm). The ring is 47 mm across. The controller is small and sits behind the screen. Everything fits in about 50 x 47 mm of floor space. The pebble allows 95 x 75 x 40 mm, so we don't need a custom circuit board.

## Things to watch

- The shell has to cost about 30 CNY or less to stay under the cap.
- The glow must be dimmed in software so the clock stays under 2.5 W.
- A 1.54" screen is small for reading from 3 feet. The time will use big digits; the weather line will be smaller. A 2.0" screen costs 3.5 CNY more, but we don't know its outer size yet.
- The weather service has to give the chance of rain for the next hour. We plan to use Open-Meteo and will confirm that it does in the software step.
