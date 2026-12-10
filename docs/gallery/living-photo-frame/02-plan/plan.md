# Living Photo Frame: Plan and Route

## Bottom line
**Can be built, with conditions.** One ready-made board with a built-in 4-inch screen does almost everything. Parts come to about **228 CNY, over the 213 CNY limit by about 15 CNY.** You decide whether to accept that or cut something (see below).

## What's out there already
| Product | How it works | Price |
|---|---|---|
| [Aluratek 10" motion-sensor frame](https://www.quill.com/aluratek-10-desktop-digital-photo-frame-motion-sensor-4gb-built-memory-admsf310f/cbs/52373115.html) | Big frame that wakes when you walk by. You load photos by card or USB. | About $50-$53 |
| [Homture 10.1" AI frame](https://www.newegg.com/homture-hfrm-ai10-digital-photo-frames/p/12B-011T-00001) | Wi-Fi frame with a presence sensor. Turns photos into short animations. | $139.99 |
| [J-Frame](https://github.com/jasonlash/j-frame) (open source) | Hobby "video polaroid". Its web page shrinks a phone video and uploads it to the frame. 3.2" screen. | Not sold |
| [Qualia S3 fireplace](https://www.digikey.in/en/maker/projects/qualia-s3-fireplace/c42ad1052d1242b19c80eee1549ed5ee) | Same kind of chip as ours looping a video from a memory card. | Tutorial only |

Nobody we found sells a small 4-inch desk frame that plays video, wakes on motion, and takes clips from a phone with no app. That's the gap.

## The hard part: smooth video on a tiny, cheap chip
Phone videos are big files. A small chip can't play them directly.

1. **Chosen: small screen board plays pre-shrunk clips.** When you upload, the frame's web page shrinks the clip right on your phone, then sends it. The frame just plays it back. Cheap, starts in a second, no app.
   *Cost:* square 480x480 picture, short clips, frame rate not tested yet (hobby projects report about 15-20 per second). Long clips may shrink slowly on old phones.
2. **Tiny Linux computer (Raspberry Pi Zero 2 W).** Smoothest video, takes any file. But it's out of stock in both shops checked, one lists it at 360 CNY (over the whole budget), and it takes 20-30 seconds to boot.
3. **Flip-book of still pictures.** Easy, but choppy. Doesn't meet "smooth". Not recommended.

## Parts
| Part | Model | Qty | CNY | Size (mm) | Size from |
|---|---|---|---|---|---|
| Brain + 4" screen + card slot | Waveshare ESP32-S3-LCD-4 (480x480, USB-C) | 1 | 146.45 | 76.5 x 74.7 x ? | shop page |
| Motion sensor | DFRobot Gravity PIR | 1 | 25 | 36 x 28 x ? | parts library |
| Memory card 16-32 GB | brand not chosen | 1 | 25 (estimate) | 15 x 11 x 1 | standard size |
| Supplies: USB-C cable, 3D-printed wood-look shell, clear front, wires, screws | mixed | 1 | 32 (estimate) | — | — |
| **Total** | | | **228.45** | | |

Links: [main board](https://www.spotpear.cn/shop/ESP32-S3N16R8-4inch-LCD-Captive-TouchScreen-Display-LVGL-HMI-480x480-TVBOX.html), [motion sensor](https://www.dfrobot.com.cn/goods-286.html). Board thickness is unknown. The shop page shows one price for both the touch and no-touch versions.

## Route: A (ready-made boards)
The frame stands upright: 150 mm wide, 130 mm tall, 50 mm deep.
- **Front:** the screen board is 76.5 mm wide and 74.7 mm tall. That leaves about 36 mm of border on each side and about 55 mm in height for the border and the foot.
- **Sensor:** the motion sensor (36 x 28 mm) fits in the border, facing the room.
- **Depth:** the board's thickness isn't published. A screen board like this is much thinner than 50 mm, so there is room for the board, wires and a leaning foot. We'll confirm once a board is measured.

No battery, no custom circuit board.

## Over the limit: 228.45 vs 213 CNY
Ways to get under. You choose:
- **Drop the USB-C cable** (save ~10). Still ~218, slightly over. The owner uses their own cable.
- **Use a bare, unbranded motion sensor** (save ~15-20, price not verified). Same job, less tested. With the cable cut, likely under the limit.
- **Use a 3.5-inch screen board instead** (save ~27). Under the limit, but the screen is smaller and wide, not the 4 inches you wanted.

## Still unsure
- Video frame rate on this board isn't tested yet.
- The screen uses most of the board's pins. The spare pin for the motion sensor needs checking on the board's wiring diagram.
- Board thickness is unknown. It must be measured before the case is final.
- How much power the board draws wasn't checked. A 5 V / 2 A phone charger should be plenty, but that's not confirmed.
- Memory card, cable and shell prices are estimates.
