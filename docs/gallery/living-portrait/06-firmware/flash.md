# Load the self-test onto the board

You need a computer with PlatformIO installed and a USB-C data cable.

1. Plug the cable into the board's port marked **USB** (the same port the power cable uses).
2. In this `06-firmware` folder, run:

```
pio run -e esp32s3 -t upload
```

3. To read the report, move the cable to the port marked **UART** and run:

```
pio device monitor -b 115200
```

Press the board's RESET button to run the test again. You will see one line per check, ending with
`[SELFTEST] SUMMARY: N passed, M failed`. After that it prints the room light every 2 seconds.

If the upload can't find the board, hold BOOT, tap RESET, let go of BOOT, and run the upload command again.
