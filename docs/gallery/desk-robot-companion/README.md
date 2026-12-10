# Desk Robot Companion

> A small robot that stands on your desk: a rounded screen for a face that blinks and makes expressions, a head that turns and nods, two little fin arms that wave, and it turns to look at you when you speak.

<p align="center"><img src="05-structure/render_hero.jpg" width="100%" alt="Desk Robot Companion"></p>

<table><tr><td width="28%" align="center"><img src="03-form/concept_a_hero.jpg" alt="Chosen form direction"><br><sub>Chosen form direction</sub></td><td width="28%" align="center"><img src="../../assets/desk-robot-companion/wiring.png" alt="Wiring"><br><sub>Wiring</sub></td><td width="18%" align="center"><img src="05-structure/turntable.gif" alt="All the way round"><br><sub>All the way round</sub></td><td width="13%" align="center"><img src="05-structure/render_exploded.jpg" alt="Structure"><br><sub>Structure</sub></td></tr></table>

7 parts, CNY 284 for one unit. 43 wires. 11 printed parts, 11.1 h of printing. 36 part pairs tested, 0 collisions. 11 firmware logic tests passing.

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
| Checks | [`checks/`](checks/) · [verification sheet](07-deliver/verification.html) · [what is not verified](07-deliver/unverified.md) |

Apache-2.0. Design package, verified by automated engineering checks.
