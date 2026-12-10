# Living Portrait: plan and route

**Bottom line:** We can build it with ready-made boards (route A), and the listed parts come to 432 CNY (about $60), exactly the budget. Two things are still open. The frame plastic and paint are not priced yet, so the real total will go a little over unless we swap a part. And we haven't yet tested whether the video looks smooth on this board.

## What's already out there

| Product | How it works | Price |
| --- | --- | --- |
| [Homture Magic Frame, 10.1-inch](https://www.androidcentral.com/accessories/smart-home/homture-magic-frame) | Its app turns still photos into short moving clips. A motion sensor starts the movement when someone is near. Needs its phone app. | $139.99 at launch, seen at $79.99 |
| [Generic 9-inch frame with motion sensor](https://www.walmart.com/c/kp/frame-motion) | A plain digital frame that wakes up when someone walks by. | $89.98 |
| [Harry Potter Magic Photo and Video Printer](https://thenextweb.com/news/this-printer-lets-you-make-harry-potter-style-moving-pictures) | Prints photos that seem to move when viewed through its app. Not a frame. | $149.99 |
| [DIY Harry Potter Moving Portrait](https://instructables.com/Moving-Portrait-Project) | Home-built project. We couldn't read the page, so the details are unknown. | unknown |

None of these combine a real-looking ornate frame, an idle clip that comes alive only when you walk up, and uploads from a web page with no app. That's the gap your product fills.

## The hard part: smooth video on a 7-inch screen

| Option | Good | Bad |
| --- | --- | --- |
| **A. All-in-one 7-inch ESP32-S3 screen board** (chosen) | One board, screen included, 165 CNY. Starts fast. Nothing breaks if the plug is pulled. Also runs the upload page. | Can't play phone videos directly. The upload page converts each clip in your phone's browser first. Smoothness not tested yet. |
| B. Small Linux computer plus a separate screen | Plays phone videos smoothly with no conversion. | At least 367 CNY for those two parts alone, so well over budget. Raspberry Pi Zero 2 W is out of stock. Slower to start. |
| C. Mostly still, with a short fade | Very easy. | The person doesn't really move. It misses the point, so it's here only for comparison. |

We chose A. If the first video test looks too choppy, B is the fallback, and it will cost more.

## Route: A (ready-made boards)

The biggest part is the screen board, 164 × 97 mm. Turned upright inside a 240 × 300 mm frame, that leaves about 70 mm of moulding on each side, and about 68 mm top and bottom. The two small sensors hide behind the moulding. There's no battery. The board's thickness isn't stated by the maker, so we'll check the 50 mm depth against their drawing in the next step.

## Parts

| Part | Model | Qty | Price (CNY) | Size (mm) | Where the size came from |
| --- | --- | --- | --- | --- | --- |
| 7-inch screen with Wi-Fi board built in | [Waveshare ESP32-S3-LCD-7](https://spotpear.cn/shop/ESP32-S3N8R8-7inch-LCD-Display-TouchScreen-800x480-LVGL-CAN-Sensor-RS485.html) (no touch) | 1 | 165 | 164 × 97 × ? | maker's wiki |
| Laser distance sensor | [DFRobot VL53L0X](https://www.dfrobot.com.cn/goods-1643.html) | 1 | 99 | 22 × 20 × ? | parts library |
| Light sensor | [DFRobot VEML7700](https://www.dfrobot.com.cn/goods-1430.html) | 1 | 68 | 30 × 22 × ? | shop page |
| microSD card, 8 GB | [SanDisk Class10](https://spotpear.cn/index/product/detail/id/80.html) | 1 | 64 | unknown | — |
| USB-C wall adapter, 5 V 3 A, US plug | [spotpear PI4-Type-C-5V-3A-US](https://spotpear.cn/index/product/detail/id/77.html) | 1 | 16 | unknown | — |
| Small parts (cables, screws, hanger, clips) | estimate | 1 | 20 | — | rough estimate, not a quote |
| **Total** | | | **432** | | budget is 432 |

**Not priced yet:** printing plastic for the frame and the dark-wood and gold paint. We couldn't read a Chinese shop price for these.

## If the total needs to come down

- Cheaper light sensor (DFRobot DFR0026, 20 CNY). Saves 48 CNY, if the board has a free analog input.
- Motion (PIR) sensor instead of the laser sensor (25 CNY). Saves 74 CNY, but the portrait would also wake when someone just crosses the room.
- No-brand microSD card. Likely cheaper, but we couldn't see a price.

## Still to prove

- That the video looks smooth on this board. Test this first.
- That the phone's browser can convert and upload clips.
- That the laser sensor sees people in dark clothes at 1.5 m.
- That the board's thickness fits the 50 mm frame depth.
