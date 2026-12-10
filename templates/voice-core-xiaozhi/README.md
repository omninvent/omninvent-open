# Template: Conversational voice core

[中文](README.zh-CN.md)

A small device you can talk to. Omninvent takes a proven open design and re-engineers it into your own device. The electronics and the firmware stay as they are. The enclosure and the character are yours.

Built on [xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) (MIT), pinned at release v2.6.0 (4de00ae, 2026-11-13).

## You can change

The whole enclosure, where each part sits, the speaker's shape, three optional buttons, and the character's name, voice and personality.

## Kept fixed for reliability

Five parts: an ESP32-S3-DevKitC-1 N16R8 board, an INMP441 microphone, a MAX98357A amplifier, an 8 Ω 3 W speaker and a 0.96-inch SSD1306 screen. Ten pins. The prebuilt firmware image, flashed unmodified.

## Change with care

Swapping the screen, a 4 Ω speaker, adding a battery, another microphone.

## Out of scope

Changing the fixed pins, sensors the firmware does not know, metal enclosures, naming your product after the firmware.

## Status

This is a template definition. No finished device has been built from it. The folder holds the definition only and contains no firmware or CAD files.

The same definition, for programs, is in [`template.json`](template.json).
