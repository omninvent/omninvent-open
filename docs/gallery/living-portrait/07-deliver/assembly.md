# Build guide: Living Portrait

The full step-by-step is in `05-structure/assembly_path.md`. This page is the short version, plus print settings and checks.

## 1. Print

Our slicing is only an estimate. Re-slice every file with your own printer's normal settings before you print.

| Order | File | Face down | Supports | Time (est.) |
| --- | --- | --- | --- | --- |
| 1 | print_test_fit | Flat side | No | 15 min |
| 2 | print_holder_distance | Sensor seat (window end) | No* | 18 min |
| 2 | print_holder_light | Sensor seat (window end) | No* | 20 min |
| 2 | print_frame_bottom_long | Back (wall side) | Yes, build plate only | 2 h 39 min |
| 2 | print_frame_bottom_short | Back (wall side) | Yes, build plate only | 2 h 3 min |
| 3 | print_frame_top_long | Back (wall side) | No | 2 h 37 min |
| 3 | print_frame_top_short | Back (wall side) | No | 1 h 55 min |
| 3 | print_slip_top, print_slip_bottom | Flat back | No | 27 min each |
| 3 | print_mat_top, _bottom, _side_1, _side_2 | Back, bevel up | No | 18-19 min each |
| 3 | print_back_tray_bottom | Back panel, walls up | No | 1 h 50 min |
| 3 | print_back_tray_top | Back panel, walls up | No | 1 h 47 min |

*The slicer flagged a small overhang on both holders. If your slicer shows the same, turn on supports from the build plate.

**print_frame_bottom_long:** one wall is 0.7 mm thick, a bit thin for a 0.4 mm nozzle. Turn on thin-wall detection and check the layer preview. If the wall is missing or broken, print this piece with a 0.25 or 0.3 mm nozzle.

Total: about 16 hours. Colors: frame, tray in dark brown or black PLA; holders black; mat ivory matte; slip any color (painted gold).

Why this order: the test piece checks your printer's fit first. Order 2 holds the pieces with tight fits (sensor pockets, brass insert holes). Print order 3 only after the order-2 pieces fit.

## 2. Check each piece as it comes off

- Write its name on masking tape and stick it on right away. Several pieces look alike.
- Hold it next to the 3D preview (`05-structure/render_exploded.jpg`). Check every hole: eye holes (7 mm and 3 mm), keyhole, cable notch, 6 insert holes, 4 countersunk tray holes.
- Clean all support out of the sensor pockets and cable notch. Leftover support blocks the sensor's view.
- A load-bearing piece (frame, tray, holders) missing a hole: reprint it. Don't drill it yourself.

## 3. Test-fit piece first

Using `print_test_fit`: a brass insert presses in flat; each sensor drops into its square with a little play; an M3 flat-head screw sits flush; a board corner slips into the L-corner. If anything is off, adjust `05-structure/assembly.py` before printing the rest.

## 4. Assemble (summary)

1. Frame: remove supports, press in the 6 brass inserts with a soldering iron, glue the 4 frame pieces with epoxy, fill, sand, paint walnut with a gold outer bead.
2. Glue the 2 slip halves into a ring and paint it gold. Glue the 4 mat strips into one flat mat.
3. Do the desk test in `bringup.md` before anything goes into the frame.
4. Frame face down on a towel: slip ring, then mat, then the board (power and sensor plugs in first).
5. Sensors into their pockets (distance in the bottom rail, light in the left rail), holders on, screws snug.
6. Hub on the bottom tray half with foam tape. Power cable along the back channel and out the bottom notch.
7. Bottom tray half first, then top half. Four screws snug.
8. Run the "in the frame" checks in `bringup.md`. Then tighten all 6 screws just firm, and stick on the felt pads.

Never glue the slip, mat or tray into the frame. They must come out for service.

## 5. Hang

Wall screw head 6 to 8.5 mm across, sticking out 5 mm. Put the round part of the keyhole over it and slide down about 10 mm.
