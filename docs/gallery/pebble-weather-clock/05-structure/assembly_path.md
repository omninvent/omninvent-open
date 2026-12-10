# How it goes together

The clock is three printed pieces plus three bought boards.

- **print_top**: the tilted warm-white top. It has the screen window, a pocket that holds the screen, the USB-C hole at the back, and 4 screw posts inside.
- **print_base**: the lower cup, printed in see-through white plastic. It holds the LED ring and glows blue when rain is coming.
- **print_bracket**: a small bar. It holds the screen in its pocket and carries the controller board underneath.
- Screws: 4 × M2 × 16 mm close the shell from the bottom. 2 × M2 × 6 mm hold the bracket. No screws show on top.

## Order

1. **Solder first, outside the shell.** Solder all wires (step 4) with every board on the table. Leave the wires at full length (60 to 100 mm). The diode, resistor and capacitor sit inline on the wires, covered in heat-shrink.
2. **Ring into the base.** Put the ring in from above, LEDs facing down. It rests on 3 small ledges at its outer edge, and 3 pegs keep it centered. Add a dab of hot glue on each ledge.
3. **Screen into the top.** Turn the top upside down on a soft cloth. Drop the screen in, glass side down, into the pocket behind the window.
4. **Controller onto the bracket.** Stick the controller into the bracket's pocket with foam tape, USB-C end at the open end of the pocket.
5. **Bracket onto the screen.** Put the bracket straight down onto the back of the screen, USB-C end toward the back wall. Screw it to the 2 posts with the M2 × 6 screws. The USB-C socket now lines up with the hole in the back wall.
6. **Close.** Fold the base over the top like a clamshell; the wires form a loose loop. The rim on the base slips 1.5 mm inside the top so the halves line up. Drive the 4 M2 × 16 screws in from the bottom.
7. **Test.** Plug in a USB-C cable from the back.

## What I am not sure about

- **Part thicknesses are guesses.** No source gives the thickness of the screen (7 mm assumed), the ring (4 mm) or the controller (7 mm). If the real screen is thinner, it will rattle; add foam tape. If it is thicker, the bracket will not close. Measure all three before printing.
- **Ring ledge height.** The ring is modeled as a 4 mm block. In real life the ledges must touch the ring's board, not its LEDs. Adjust `RING_Z0` once the real ring is measured.
- **USB-C reach.** The socket sits about 3.5 mm behind the back wall's inside face (5.5 mm from the outside). The hole is 12.5 × 7.5 mm so a normal plug body can go in. A very fat plug may not reach. I could not check this; test with your cable.
- **Where the USB-C socket and screen picture sit on their boards.** I assumed both are centered. If the screen's picture is off-center, the window must move.
- **Screen header.** The screen's cable connector is on the back, location unknown. The bracket crosses only the middle of the screen to leave both ends free, but the plug could still hit a pocket wall.
- **Wire room.** The wires are not modeled. There is about 2 mm between the ring and the controller, and open space at the front. I think a loose loop of thin silicone wire fits, but this is not checked.
- **Self-tapping screws in plastic.** They hold well for a few open-close cycles. If you will open it often, use M2 heat-set inserts instead (same hole positions; make the pilot holes 3.2 mm).
- **Glow evenness.** The LEDs shine down onto 2 mm of see-through plastic. You may see 12 bright dots from below. From the side it should look soft, but this is not tested.
- **Base print needs support.** The back of the base curves up off the desk. That underside (about 21 cm²) needs support while printing. The slicer confirmed this. Support marks end up on the bottom, where nobody looks.
