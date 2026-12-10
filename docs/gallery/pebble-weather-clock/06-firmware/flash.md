# How to load the self-test onto the clock

Plug the controller board into your computer with a USB-C data cable, then run this from the `06-firmware` folder:

```
pio run -e esp32c3 -t upload -t monitor
```

It builds the program, copies it onto the board, and then shows the test results as they come in. Press Ctrl+C to stop watching.

If the upload says it can't find the board: hold the board's BOOT button, tap RESET, let go of BOOT, and run the command again.

What you should see is one line per check, like `[SELFTEST] Wi-Fi radio: OK found 7 networks nearby`, and at the end `[SELFTEST] SUMMARY: 8 passed, 0 failed`. The screen shows one colored row per check: green means OK, red means FAIL.

Note: PlatformIO has no board setting named exactly "ESP32-C3-Zero". We use `esp32-c3-devkitm-1`, which has the same chip and 4 MB of memory.
