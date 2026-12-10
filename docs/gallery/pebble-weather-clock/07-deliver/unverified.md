# What we have not checked yet

Everything here was checked on a computer only. Nothing has been built. These are the open items, and how to test each one once the parts arrive.

## Not built yet

| What | Why it matters | How to close it |
| --- | --- | --- |
| The real clock program: Wi-Fi setup page, time sync, weather download, clock face | Three of the five must-haves depend on it. Only a self-test exists today. | Next software step. Then leave the clock on for a day and compare with a weather app. |
| Next-hour rain chance from Open-Meteo | The blue glow depends on it. | Open the service's forecast in a browser and confirm it gives a rain chance by hour (or 15 minutes) for your town. |

## Guesses to measure

| What | Our guess | How to test |
| --- | --- | --- |
| Thickness of screen, ring, controller | 7, 4, 7 mm | Calipers, before printing. |
| Pin labels on all three boards | Usual Waveshare and DFRobot labels | Read the printed labels before soldering. |
| Power use | 2.24 W worst case, limit 2.5 W | USB power meter, rain blue on, Wi-Fi busy. |
| Weight | unknown (no board weights published) | Kitchen scale. Limit is 200 g. |
| Total parts cost | 113.68 CNY known; shell, diode, resistor, capacitor unpriced | Get real quotes. Limit is 144 CNY. |

## Things to look at and try

| What | How to test |
| --- | --- |
| Screen readable from 3 feet | Stand 3 feet away. Can you read the time and temperature? |
| Glow looks soft, not 12 dots | Turn on rain blue in a dim room. Look from the side and from above. |
| Breathing looks calm and smooth | Watch the self-test breath. It should take about 4 seconds, never go dark, and show no steps or flicker at the dim end. If the dim end looks steppy, raise the low point from 15%. |
| USB-C plug reaches the socket | Try your own cable through the back hole. |
| Screen picture lines up with the window | Look at the edges after closing. The window assumes a centered picture. |
| Wires fit when closed | Close the shell. Nothing should pinch or push the screen. |
| Self-tapping screws hold | Open and close it 3 times. If a post strips, switch to M2 heat-set inserts. |
| Self-test on the real chip | The chip simulator doesn't support this board, so the first real run is on your desk. |
