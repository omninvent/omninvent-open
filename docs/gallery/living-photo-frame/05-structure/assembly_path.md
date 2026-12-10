# How it goes together

The frame is three printed parts plus the bought parts:

- **print_front_frame**: the walnut-look front with the bevelled picture window, side walls, four screw posts, and pockets for the window, screen board and motion sensor.
- **print_back_cover**: a flat back plate. It has a lip that drops inside the front frame, small posts that press the boards forward, the USB-C socket hole, the setup button hole and vent slots.
- **print_easel_leg**: the built-in foot. It screws onto the back cover from the inside.

Everything goes in from the back, with the front frame lying face down on a soft cloth.

## Printing

| Part | Lies on the printer | Size on the printer (mm) |
|---|---|---|
| print_front_frame | front face down | 124 x 128 x 19 |
| print_back_cover | outside face down | 124 x 124 x 6.5 |
| print_easel_leg | on its side | 25 x 57 x 16 |

No supports needed. The only overhangs are the 45-degree bevel around the picture and two small screw holes in the leg.

## Order

1. **Clear window.** Peel the film off the inside face only. Drop the 76.5 x 74.7 mm acrylic into its pocket behind the picture opening. It rests against the front wall.
2. **Screen board.** Lower it screen-down onto the window, into the same pocket. The pocket gives 0.25 mm of play on each side. Before you do this, plug the microSD card in and connect the I2C plug wires and the 5 V / ground wires for the sensor. Once the board is in, its edges are hard to reach.
3. **Motion sensor.** Push its lens into the round hole under the picture, from the inside, so the lens sits in the hole. The board drops between the two side ribs.
4. **Helper board (PCF8574) and resistors.** Solder the 4.7k / 10k divider and the button wires onto the helper first, on the bench. Then set it in the open space to the right of the sensor (seen from the back). A dab of hot glue or foam tape on the back cover holds it.
5. **Back cover, outside work first.**
   - Screw the easel leg on: two M2 x 8 screws from the inside of the cover into the leg.
   - Push the USB-C socket into its holder from the inside, with its mouth in the slot. Glue it.
   - Push the setup button into its square holder, plunger out through the hole. Glue it.
6. **Plug in power.** Plug the short USB-C extension's right-angle end into the board. Run its cable down the open strip on the left side.
7. **Close.** Fold the cover over. The lip drops inside the walls, with 0.25 mm of gap. Check that no wire sits under the lip or a post. Drive four M2 x 8 screws into the corner posts. Snug, not tight; it's plastic.

## What I checked, and what I'm not sure about

- **Checked:** the workbench clash check found no part touching or overlapping another. Height is 125 mm (limit 130), depth 47.4 mm (limit 50), width 124 mm (limit 150).
- **Not sure: the board's thickness.** 12 mm is reserved for the screen and board together. If the real board is thicker, the posts on the back cover will hit it and the cover won't close. If it's thinner, the board can rattle; add a 1 mm foam pad on each post.
- **Not sure: where the board's USB-C port is.** The plan assumes it's on an edge, with a right-angle plug going sideways into the side gap (about 17 mm wide on the left). If the port points straight back, there is only about 1.6 mm behind the board. A plug won't fit, and the case would need to get deeper.
- **Not sure: the board's microSD slot.** The card is drawn behind the board, near the bottom. If the slot is on an edge that faces a rib, the rib may need a notch. Clips arrive over Wi-Fi, so you rarely touch the card, but changing it means opening the back.
- **Not sure: the wires reach.** There is open space on both sides of the board (about 17 mm) and around the sensor for wires. But the board's I2C plug and 5 V point locations are unknown, so the wire paths are only a guess. Use the wire lengths from the wiring step (80-120 mm) and leave slack.
- **Not sure: sensor and helper board sizes.** Space is reserved, but their real sizes and screw holes are unknown. That's why they're glued or held by ribs, not screwed.
- **Not sure: the USB-C socket.** Panel-mount sockets come in many shapes. The holder fits a 12 x 7 mm body. Check the real socket before printing.
- **Heat.** Four vent slots sit behind the board. How warm the board gets inside a closed case was not tested.
- Measure the board, sensor, helper board and USB-C socket before printing. Then change the sizes at the top of `assembly.py` and run it again.
