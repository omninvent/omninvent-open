# How to Build the Living Photo Frame

## Before you start

- **Measure first.** Measure the screen board (thickness, where the USB-C port and card slot are), the motion sensor, the input board and the USB-C socket. If they differ from the sizes at the top of `05-structure/assembly.py`, change them and make new print files.
- Tools: soldering iron, small screwdriver, hot glue gun, multimeter, wire strippers.
- You also need a 5 V / 2 A USB phone charger (not in the parts list).

## 1. Print the case

| Part | Lay it on the printer | Time (about) |
|---|---|---|
| print_front_frame.stl | front face down | 4 h |
| print_back_cover.stl | outside face down | 3 h |
| print_easel_leg.stl | on its side | 20 min |

Dark brown or wood-fill PLA, 0.2 mm layers, 15-20% infill, no supports.

## 2. Wire on the bench

Follow the wire table in `04-wiring/wiring.md`.

1. Set the input board's address jumpers all to ground (address 0x20).
2. Solder the 4.7k and 10k resistors on the input board: sensor OUT → 4.7k → P0, and P0 → 10k → ground.
3. Solder the button wires: P1 to one leg, ground to the other.
4. Connect the input board to the screen board's I2C plug (3.3 V, ground, SDA, SCL).
5. Find the board's USB 5 V point on its wiring diagram. Only then connect the sensor's 5 V and ground wires.
6. Do the bring-up checks in `bringup.md` now, before anything goes into the case.

## 3. Put it together

Lay the front frame face down on a soft cloth.

1. Peel the film off the inside of the acrylic window. Drop it into the pocket behind the picture opening.
2. Put the microSD card in the board. Lower the board screen-down onto the window.
3. Push the sensor lens into the round hole under the picture, from the inside.
4. Set the input board to the right of the sensor (seen from the back). Hold it with a dab of hot glue.
5. On the back cover: screw on the easel leg with two M2 x 8 screws from the inside. Glue the USB-C socket and the button into their holders.
6. Plug the USB-C extension's right-angle end into the board. Run the cable down the left side.
7. Fold the cover on. Check no wire is pinched. Drive four M2 x 8 screws into the corners. Snug, not tight.

## 4. Load the program

See `06-firmware/flash.md`. Right now the program is a self-test only. It does not play video yet.
