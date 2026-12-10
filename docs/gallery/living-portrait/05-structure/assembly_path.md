# How it goes together

Everything goes in from the back, with the frame lying face down on a soft towel. In this guide, "left" and "right" always mean the finished frame's left and right as seen from the front. With the frame face down, its left side is on your right.

The stack, front to back: gold slip, mat, screen board, back tray. Four screws on the back hold the whole stack. There are no screws on the front or sides.

## Stage 0. Print the test piece first

Print `print_test_fit.stl` (about 15 minutes) before anything else. Check:
- A brass insert presses into each 4 mm hole and sits flat.
- The distance sensor drops into the smaller square hole, and the light sensor into the longer one, with a little play and no forcing.
- An M3 flat-head screw sits flush in the countersunk hole.
- A corner of the screen board slips into the L-shaped corner with a little play.

If anything is too tight or too loose, change the matching number in `assembly.py` before printing the big pieces.

## Why so many pieces

A 3D printer can only print parts up to a certain size. Every piece here is 175 mm or less across, so it fits a common desktop printer. That's why the frame comes in 4 pieces, the gold slip in 2, the mat in 4 strips and the back tray in 2. The frame, slip and mat get glued into one piece each before anything else goes in.

## Stage 1. Frame shell (do this a day ahead)

Parts: `print_frame_bottom_short`, `print_frame_bottom_long`, `print_frame_top_short`, `print_frame_top_long`, 6 M3 brass inserts, epoxy, filler, paint.

Put on first, don't lock yet: nothing.

How to tell the 4 pieces apart: the two "long" pieces are 156 mm wide, the two "short" ones 84 mm. The bottom long piece has the 7 mm eye hole. The bottom short piece has the 3 mm eye hole in its side and the cable notch in its bottom edge. The top long piece has the keyhole on its back. The top short piece has none of these.

1. Remove the supports from the two bottom pieces. They're only inside the two sensor pockets, the cable notch and the small recesses on the back. Every one of them opens onto the back face. Cut each support block into two or three pieces with flush cutters and pull the pieces out with pliers. Don't pry against the thin wall between a pocket and the frame opening.
2. Press in all 6 brass inserts with a soldering iron, before any electronics come near the frame. There are 4 in the ear recesses (two in the bottom rail, two in the top rail) and 2 next to the sensor pockets. Press straight down until each insert sits flush. Let them cool.
3. Glue the bottom rail. Lay the two bottom pieces face down on a flat table and glue their solid end faces together with epoxy. Check that the front surfaces line up across the seam.
4. Glue the top rail the same way: top short and top long.
5. Glue the two halves together at the side seams. Keep the whole frame flat on the table and check that the 4 corners are square. Leave it to cure.
6. Fill, sand and paint the 4 front seam lines (2 in the sides, 2 in the top and bottom rails). Paint the body dark walnut, and paint the thin outer bead (the outermost 3 mm) gold.

After this stage, the seams are sealed for good.

## Stage 1b. Slip ring and mat, on the table

Parts: `print_slip_bottom`, `print_slip_top`, `print_mat_bottom`, `print_mat_top`, `print_mat_side_1`, `print_mat_side_2`, epoxy, baking paper.

1. Slip: lay both halves face down on baking paper, ends touching, and glue them into one ring. Fill and sand the two joints, then paint the ring gold.
2. Mat: lay the 4 strips face down on baking paper. The top and bottom strips run the full width. The two side strips fit between them. All four have their beveled edge toward the window. Each pair (top and bottom, side 1 and side 2) has the same shape, so either one goes either way. Put a thin line of epoxy along each joint from the back. Keep it flat while it cures.
3. Check the slip ring and the mat drop into the frame from the back without forcing. If they catch, sand the outer edge. Don't bend them in.

## Stage 2. Front stack

Parts: the glued slip ring, the glued mat, `screen_board`.

Put on first, don't lock yet: the slip has to go in before the mat. The board's plugs (USB-C power and the sensor lead) have to go in before the tray.

1. Already done: the shell, face down. Drop the gold slip ring in from the back, painted side down. It rests on the slanted inner lip all the way round. Nothing screws it in, because the mat and tray hold it.
2. Lay the mat on top, beveled window edge facing the slip.
3. On the table, plug the power cable into the board's USB-C port marked USB, and the sensor lead into its I2C header. If the board's power port turns out to face backward instead of out the side, stop here: a straight plug won't fit behind the board, and you need a right-angle USB-C adapter.
4. Lay the board screen-down on the mat, with the picture centered in the mat window. Check from the front that the window frames the picture evenly.

What gets covered here: the slip, and the front of the board.

## Stage 3. Sensors (bottom rail and left rail)

Parts: `distance_sensor`, `light_sensor`, `print_holder_distance`, `print_holder_light`, 2 M3 x 8 flat-head screws, foam tape.

Put on first, don't lock yet: each sensor's cable goes on before the sensor goes into its pocket.

1. On the table, plug a sensor cable into each sensor. Put a small square of foam tape on each holder seat.
2. Distance sensor: slide it chip side first into the square pocket in the bottom rail, with the chip under the 7 mm eye hole. Slide its holder in behind it, with the window end first and the ear toward the frame's right (your left while it's face down). The ear only fits its recess one way, so the holder can't go in turned around. Lead the cable out through the slot on the holder's side and the notch toward the middle of the frame.
3. Light sensor: same thing, in the tall pocket in the frame's left rail, with the chip under the 3 mm hole. The holder's ear points up, toward the top of the frame. Its cable slot faces the frame opening.
4. Screw each holder in with one M3 x 8 flat-head screw into its brass insert, using a #1 Phillips or 2 mm hex driver straight down from the back. Turn until it's snug, and only make it tight in Stage 5.

These holders stay reachable from the back even after the tray goes on.

## Stage 4. Hub, cables, tray

Parts: `i2c_hub`, `print_back_tray_bottom`, `print_back_tray_top`, foam tape, 2 adhesive cable-tie mounts, 4 M3 x 8 flat-head screws.

Put on first, don't lock yet: the hub and all cables go in before the tray covers them. The bottom tray half must go in before the top half.

1. Stick the hub to the floor of the bottom tray half (the half with the cable windows) with foam tape. Plug in the lead from the board and the two sensor cables.
2. Lay the power cable along the back channel in the bottom rail, about 60 mm in from the frame's left edge, so it leaves through the notch in the bottom edge. Leave about 30 mm of slack inside, so the plug isn't pulled.
3. Lower the bottom tray half in from the back, floor up and walls down. Its two ears drop into the two recesses in the bottom rail. Watch that no cable is pinched under its rim, and that cables pass through the three windows in the rim (two at the bottom, one on the frame's left).
4. Lower the top tray half in the same way. Its sloped edge lies over the bottom half's sloped edge. Its two ears drop into the recesses in the top rail. If you try it the other way round, the bottom half won't go in. That's on purpose.
5. Drive the four M3 x 8 flat-head screws through the ears into the brass inserts, two in each rail. Keep them snug only. Don't tighten yet.

What gets covered here: the board, hub, every plug and the cable slack. The power switch on the adapter cable, the setup pinhole and all six screws stay reachable from the back.

## Stage 5. Test, then lock

1. Plug in the adapter and run the self-tests from the wiring step: the Check page shows both sensors, a hand at 30 cm reads about 300 mm, and a covered light hole reads near 0.
2. If anything fails, take out the four tray screws. Lift the top tray half first, then the bottom half. Nothing else has to come apart.
3. Only after every test passes: tighten all six screws until they're just firm. Don't over-tighten: plastic ears crack.
4. Stick the four felt pads on the back corners.
5. Hang it on one wall screw: the head is 6 to 8.5 mm across, it sticks out 5 mm from the wall, and the shank is under 4.5 mm. Set the round part of the keyhole over the head and slide the frame down about 10 mm.

## Things you can't reach once it's closed

| Item | Where | Can you get to it closed? |
| --- | --- | --- |
| Power switch | On the adapter cable, outside the frame | Yes |
| Setup pinhole | Back tray | Yes, but its place over the RESET button is a guess (see below) |
| All 6 screws | Back | Yes |
| microSD card | On the board, under the tray | No. Clips go in over Wi-Fi, so it shouldn't need to come out. Getting to it means 4 screws and lifting the tray. |
| USB-C plug on the board | Under the tray | No. Plug it in during Stage 2. |
| Battery | none | There is no battery |

## Don't

- Don't force anything. If a part meets resistance, stop and look for what's catching.
- Don't pry printed parts apart with a screwdriver. Don't knock parts in with a hammer.
- Don't over-tighten screws into brass inserts in plastic.
- Don't glue the slip ring, mat or tray into the frame. They must come out for service. (Gluing the slip halves to each other, and the mat strips to each other, is fine.)
- Don't open the power adapter or cut its cable. The cable leaves the frame through the notch as it is.

## What I'm not sure about

- The board's thickness and where its ports and RESET button are. The maker doesn't publish this. The tray's spacing and pinhole are placed for a 15 mm thick board, with plugs coming out the sides.
- The setup pinhole is placed blind. If it doesn't line up with RESET, switching the adapter off and on 3 times can do the same job, if the program counts restarts.
- Whether the sensor chips sit in the middle of their boards. If not, the eye holes won't line up.
- Where the plugs sit on the sensor boards. The holders are hollow to give a plug room, but a plug on the front of a board would hit the pocket roof.
- Whether the slip sits truly flush with the walnut at the slanted lip. That depends on how evenly the frame pieces are glued.
- How smooth the seams look after filling. The frame has 4 seam lines, the slip 2 and the mat 4. The mat seams line up with the window corners, but they will still show as fine lines up close.
- Whether the top tray half holds the bottom half's seam edge firmly enough. The seam is about 117 mm from the nearest screws. If it flexes, a strip of tape across the seam on the back will hold it.
- The weight hasn't been measured. The plastic is very roughly 450 to 650 g, and the board's weight is unknown.
