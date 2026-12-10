# What Has Not Been Checked Yet

The workbench checked the case fit (no parts collide), that the case prints, and the program's logic on a computer. Everything below needs the real parts.

| What | Why it's unknown | How to test when parts arrive |
|---|---|---|
| Video plays smoothly | The video player program is not written yet. Frame rate is untested. | Once written, play a 10-second clip. Count frames per second shown on the computer. Aim for 15 or more. |
| Upload from a phone with no app | The web page and clip shrinking are not written yet. | Join the frame's page from an iPhone and an Android phone. Upload a 10-second clip. Time it and check it plays. |
| Screen board thickness and port spots | Not published. The case assumes 12 mm, USB-C on an edge. | Measure with calipers before printing. Update `assembly.py` if different. |
| Total parts cost | Input board, USB-C extension, button and resistors have no checked price. | Add the real prices from your order. It is already over the 213 CNY limit. |
| Power draw / 2 A charger is enough | The board maker does not publish current. | USB power meter in line, screen full bright, Wi-Fi uploading. Should stay under 2 A. |
| Weight under 350 g | Screen board weight not published. | Weigh the finished frame on a kitchen scale. |
| microSD card works, clip count | Card slot not in the self-test. | Copy 40 clips onto the card. Check the frame plays each one. |
| Motion sensor range and screen off | Logic passes on the computer only. | Walk past from 1, 3 and 5 m. Leave the room for 5 minutes and check the screen goes dark. |
| I2C plug is 3.3 V, board 5 V point | Board versions differ. | Measure with a multimeter (see `bringup.md`). |
| Heat inside the closed case | Not tested. | Run 1 hour with the back on. The case should feel only warm. |
| Frame stands steady | Not printed yet. | Stand it on a desk and tap the top corner. It should not tip. |
| Wires reach their spots | I2C plug and 5 V point locations unknown. | Lay out parts in the printed case before soldering. |
| Selling price under $90 | No price set. By the one-third rule the parts cost points to about $97 or more. | Your call when you set the price. |
