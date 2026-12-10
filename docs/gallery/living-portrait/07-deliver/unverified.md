# What has not been proven yet

Nothing here has been built or powered. Each item says how strong the evidence is today, and how to test it once you have the parts.

## Level 1: true only on the 3D model

| Item | How to test with real parts |
| --- | --- |
| Overall size 240 x 49.8 x 300 mm | Measure the glued, painted frame with a ruler. |
| No parts clash, every part has a way in | Assemble once without glue on the slip, mat and tray. Nothing should need forcing. |
| Keyhole holds the frame | Hang it on the wall screw for a day. Check the keyhole for cracks or sag. |
| Frame hangs straight and flat | Hang it and check with a level. |
| Weight under 1,200 g | Weigh it on a kitchen scale. Plastic is estimated at 450-650 g; the board's weight is unknown. |
| Seams invisible from the front | Look at it from 1 m and 30 cm in daylight after filling and painting. Mat and slip seams will likely show as fine lines up close. |

## Level 2: local fit or gap calculated, not tried

| Item | How to test with real parts |
| --- | --- |
| Screen board thickness (assumed 15 mm; 13-16 mm fits) | Measure the real board with calipers before printing the tray. |
| Board's USB-C plug fits behind the board | Lay the board in the tray with the plug in. If the port faces the wall, buy a right-angle USB-C adapter (price unknown). |
| Setup pinhole lines up with RESET | Lay the tray over the board and look through the hole. |
| Sensor chips line up with the eye holes (about 1.5 mm margin) | Look through each eye hole from the front with the sensor in place. |
| Sensor plugs fit inside the holders | Plug the cable in and seat the holder. It should go in without pressure. |
| I2C hub fits under the board (modeled 32 x 22 x 10 mm) | Measure the real hub. Up to about 60 x 25 mm fits. |
| 0.7 mm wall on print_frame_bottom_long (print check says under the 0.8 mm minimum) | Check the slicer's layer preview, then look at the printed piece. A broken or missing wall means reprint with a finer nozzle. |
| Fits of 0.25-0.3 mm per side | Print `print_test_fit` first. Your printer may run tighter or looser. |
| Top tray half holds the seam edge firmly | Press on the back seam. If it flexes, put a strip of tape across it. |

## Level 3: logic tested on a computer only

| Item | How to test with real parts |
| --- | --- |
| Wakes only when someone is close, then goes back to idle (10 of 10 logic tests pass) | Walk up to the hung frame from 3 m. It should move at about 1.5 m, not before. Try dark clothes. |
| Dims when dark, turns backlight off in full dark | Turn off the room lights at night. The picture should darken, then go black. |

## Level 4: needs power and real parts, not tested at all

| Item | How to test with real parts |
| --- | --- |
| Smooth video on this board | Play a real converted clip first, before building the frame. If it looks choppy, the fallback is a small Linux board plus screen, which costs 367 CNY or more. |
| The video player and upload page | Not written yet. They come with the full program. |
| Converting phone videos in the phone's browser | Upload a clip from an iPhone and an Android phone. |
| Wi-Fi through the frame | Open the upload page from your phone with the frame hung in place. |
| microSD card read and write | Upload 5 clips, unplug power mid-upload once, plug back in. Old clips should still play. |
| Distance sensor reading through a 7 mm hole (reflections) | Hand at 30 cm reads about 300 mm; empty room reads over 1500 mm. |
| Self-test on the real board | Run `06-firmware/selftest.json` checks (see `bringup.md`). The chip simulator could not run this chip. |
| Peak current and heat | USB-C power meter during video playback; feel the back tray after 1 hour. |

## Cost

The priced parts already equal the 432 CNY limit. The I2C hub, one cable, filament, paint, epoxy, filler, felt and foam tape have no price yet. Filament and paint can't be free, so the total is over the limit. By how much is unknown. This is marked as a fail. You have not said whether going over is OK.
