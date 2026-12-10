# Template: E-ink weather display

[中文](README.zh-CN.md)

A 7.5-inch e-paper panel that refreshes the weather every half hour and runs for months on one battery. Omninvent takes a proven open design and re-engineers it into your own device. The electronics and the firmware stay as they are. The case and the stand are yours.

Built on [esp32-weather-epd](https://github.com/lmarzen/esp32-weather-epd) (GPL-3.0), pinned at commit c78ad15 (2026-07-22).

## You can change

The case and stand, the screen angle, battery size, city, refresh interval, units, fonts, and a manual refresh button.

## Kept fixed for reliability

A FireBeetle 2 ESP32-E board, a 7.5-inch 800×480 panel, a DESPI-C02 adapter and a BME280 sensor. Eleven pins. The screen layout and the power-saving logic.

## Change with care

Colour panels, a BME680 sensor, cutting the low-power pad, changing the layout.

Two things to know before you build. The firmware is GPL-3.0. Building one for yourself carries no obligation, but if you sell or give away the device or the firmware, the complete source must go with it. You also need your own account with the weather service the firmware calls, and one of its endpoints needs a subscription with a card on file (free under 1000 calls a day).

## Out of scope

Other panel sizes, other controller boards, a Chinese-language interface.

## Status

This is a template definition. No finished device has been built from it. The folder holds the definition only and contains no firmware or CAD files.

The same definition, for programs, is in [`template.json`](template.json).
