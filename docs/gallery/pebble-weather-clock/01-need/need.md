# Pebble Weather Clock: what we're building

**In one line:** A palm-sized, pebble-shaped desk clock that shows the time and today's weather, and glows soft blue when rain is coming within the hour.

**Who it's for:** People in the US who want a calm, good-looking desk gadget. Setup is just joining Wi-Fi from your phone.

## Must have
1. A small color screen shows the time and today's weather (icon, temperature, high/low). You can read it from about 3 feet away.
2. A soft blue glow turns on when rain is likely in the next 60 minutes. It turns off when the chance passes.
3. It gets the time and weather over home Wi-Fi on its own. You set it up once from your phone.
4. A smooth pebble shape about the size of your palm. No sharp edges, no screws showing on top.
5. Powered by a USB-C cable only. No battery.

## Limits every later step must meet
| Limit | Value | Where it comes from |
|---|---|---|
| Selling price | $60 max (about 432 CNY) | You said "around $60". We used 7.2 CNY per dollar. |
| Parts budget | 144 CNY (about $20) | Price ÷ 3. The rest pays for assembly, packaging, shipping, and profit. |
| Size | 95 × 75 × 40 mm max (about 3.7 × 3 × 1.6 in) | "About the size of my palm." |
| Weight | 200 g max (about 7 oz) | Heavy enough not to slide around. |
| Power | USB-C, 5 V, under 2.5 W | Any phone charger works. No battery. |

## Not in this version
- Battery or running unplugged
- Alarm, sound, or speaker
- Touch screen or voice control
- A phone app (setup uses a simple web page instead)
- Multi-day forecast
- Waterproofing or outdoor use
- Store-ready safety certification (FCC, UL)

## What we chose for you
Nobody was around to ask, so we picked the most common option for each gap. All ten choices are in `decisions.json`. The big ones: $60 is the top price. Palm size means 95 × 75 × 40 mm. The glow turns on at a 50% or higher chance of rain in the next hour. Time is 12-hour and temperature is Fahrenheit. Weather comes from a free service that needs no account.
