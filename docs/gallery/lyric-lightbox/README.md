# Lyric Lightbox

> A palm-sized clear box: your phone plays music over Bluetooth, the box plays it out loud, the screen scrolls the lyrics and the light follows the music.

<p align="center"><img src="05-structure/render_hero.jpg" width="100%" alt="Lyric Lightbox"></p>

<table><tr><td width="28%" align="center"><img src="03-form/concept_a_hero.jpg" alt="Chosen form direction"><br><sub>Chosen form direction</sub></td><td width="28%" align="center"><img src="../../assets/lyric-lightbox/wiring.png" alt="Wiring"><br><sub>Wiring</sub></td><td width="18%" align="center"><img src="05-structure/render_dark.jpg" alt="In the dark"><br><sub>In the dark</sub></td><td width="13%" align="center"><img src="05-structure/render_exploded.jpg" alt="Structure"><br><sub>Structure</sub></td></tr></table>

8 parts, CNY 319 for one unit. 25 wires. 5 printed parts, 16.5 h of printing. 25 part pairs tested, 0 collisions. 5 firmware logic tests passing.

The full case study is in [`index.html`](index.html). It has the wiring and power diagrams, the assembly replay and the check results.

| | |
|---|---|
| Need | [`01-need/`](01-need/) |
| Plan and priced parts | [`02-plan/plan.md`](02-plan/plan.md) · [`bom.csv`](07-deliver/bom.csv) |
| Form concepts | [`03-form/`](03-form/) |
| Wiring and pin map | [`04-wiring/wiring.md`](04-wiring/wiring.md) · [`interface.json`](04-wiring/interface.json) |
| Structure | [`assembly.step`](05-structure/assembly.step) · printable STL in [`05-structure/`](05-structure/) |
| Firmware | [`06-firmware/`](06-firmware/) (PlatformIO) |
| Build | [`assembly.md`](07-deliver/assembly.md) · [`bringup.md`](07-deliver/bringup.md) |
| Checks | [`checks/`](checks/) · [verification sheet](07-deliver/check.json) · [what is not verified](07-deliver/unverified.md) |
| Custom board | [`08-pcb-first-run/`](08-pcb-first-run/) (routed for the first run of this idea) |

Apache-2.0. Design package, verified by automated engineering checks.
