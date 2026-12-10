# How to build the Pebble Weather Clock

You need: a soldering iron, thin solder, a multimeter, a small Phillips screwdriver, a hot glue gun, wire cutters, and a 3D printer (or a print service).

## Before you print

Measure the thickness of the screen, the LED ring, and the controller board with calipers. The 3D model guessed 7 mm, 4 mm and 7 mm. If your numbers differ by more than 0.5 mm, the shell needs a small change first.

## Print

| Part | Material | Print it | Time |
| --- | --- | --- | --- |
| print_top | Warm white PLA or PETG | Flat top face down | about 2.5 h |
| print_base | Translucent white PETG or natural PLA | Floor down, with support | about 2.2 h |
| print_bracket | Any PLA or PETG | Flat plate down | about 0.4 h |

Times are from our slicer run. Your printer may differ.

## Build

1. **Solder on the table.** Follow the wiring table in `04-wiring/wiring.md`. Keep all boards loose and wires at full length. Cover every joint with heat-shrink.
2. **Check the stripes.** The diode stripe faces the ring. The capacitor stripe goes to ground.
3. **Run the self-test now.** Do the power-on checklist in `bringup.md` before anything goes into the shell.
4. **Ring into the base.** LEDs face down. It sits on 3 ledges. Add a dab of hot glue on each.
5. **Screen into the top.** Turn the top upside down on a soft cloth. Drop the screen in, glass side down.
6. **Controller onto the bracket.** Stick it in with foam tape. The USB-C end goes at the open end.
7. **Bracket onto the screen.** USB-C end toward the back wall. Fix it with the 2 short screws (M2 x 6).
8. **Close.** Fold the base over like a clamshell. Tuck the wires in a loose loop. Drive the 4 long screws (M2 x 16) in from the bottom.
9. **Plug in** a USB-C cable from the back and run the self-test once more.

Don't overtighten the screws. They cut their own thread in plastic and strip easily.
