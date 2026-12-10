# How to load the program

1. Install PlatformIO (free) on your computer.
2. Plug the frame's board into your computer with a USB-C data cable.
3. In the `06-firmware` folder, run this one command:

```
pio run -e esp32s3 -t upload -t monitor
```

It builds the program, loads it onto the board, and then shows the self-test results.
Each line starts with `[SELFTEST]`. The last line says how many checks passed and failed.
When it asks, wave your hand in front of the frame, then press the setup button. You have 10 seconds for each.

If the upload can't find the board: hold the board's BOOT button, tap RESET, let go of BOOT, then run the command again.
Press `Ctrl+C` to close the results window.

To run the logic tests on your computer (no board needed):

```
pio test -e native
```
