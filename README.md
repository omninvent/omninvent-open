<h1 align="center">Omninvent <sup><sub>OPEN</sub></sup></h1>
<!-- To drop the OPEN label, delete " <sup><sub>OPEN</sub></sup>" from the line above. -->
<h3 align="center">Engineering, redefined by AI.</h3>
<p align="center">From one idea to a complete intelligent device — designed, simulated, verified.</p>

<p align="center">
<img alt="License: Apache-2.0" src="https://img.shields.io/badge/License-Apache--2.0-2f8f57?style=flat"> <img alt="Devices: 9" src="https://img.shields.io/badge/Devices-9-1c1a15?style=flat"> <img alt="Benchmark: 199 cases" src="https://img.shields.io/badge/Benchmark-199_cases-1c1a15?style=flat"> <img alt="Faults caught: 129/161" src="https://img.shields.io/badge/Faults_caught-129%2F161-2f8f57?style=flat"> <img alt="Starter: Claude Code | Codex | Cursor" src="https://img.shields.io/badge/Starter-Claude_Code_%7C_Codex_%7C_Cursor-6d675a?style=flat"> <img alt="Languages: EN | 中文" src="https://img.shields.io/badge/Languages-EN_%7C_中文-6d675a?style=flat"> <img alt="PRs: welcome" src="https://img.shields.io/badge/PRs-welcome-2f8f57?style=flat">
<!-- after publishing: <img alt="Stars" src="https://img.shields.io/github/stars/OWNER/omninvent-open?style=flat"> -->
</p>

<p align="center"><a href="https://omninvent.github.io/omninvent-open/"><img src="docs/assets/film/teaser.gif" alt="Omninvent Open: one device, from a sentence to a full design package" width="100%"></a></p>
<p align="center"><a href="https://omninvent.github.io/omninvent-open/">Watch the full film, one minute, with sound</a></p>

> [!TIP]
> **More from the author**
> - **[Academic Humanizer](https://github.com/AIScientists-Dev/academic-humanizer)**: personalized editing for AI-assisted academic drafts that keeps your voice and every claim, number and citation intact.
> - **[WorldSeed](https://github.com/AIScientists-Dev/WorldSeed)**: a multi-agent world engine where AI agents live, talk, compete and ally.
>
> Follow on [YouTube](https://www.youtube.com/@MorphMindAI) and [Rednote](#follow-the-author).

<p align="center"><img src="docs/assets/anim/montage.gif" alt="Nine intelligent devices, each designed from a one-line idea" width="100%"></p>

<p align="center"><a href="README.zh-CN.md">中文</a> · <a href="https://omninvent.github.io/omninvent-open/">Site</a> · <a href="https://omninvent.github.io/omninvent-open/starter/">Starter</a> · <a href="https://omninvent.github.io/omninvent-open/report.html">Evaluation report</a></p>

A hardware product used to need a team and several months. We built a system that does the engineering. You describe the device. It designs the form, picks and prices the parts, wires them, sizes the power, models an enclosure you can print, and writes the firmware and the build guide. Each step has to pass engineering checks before the next one starts.

This repo is the open part: nine devices the system designed, a starter you can use today, and a benchmark.

## Starter: use it now

Starter is a skill folder for your coding agent. It works with Claude Code, Codex and Cursor. Tell the agent what you want to build. You get a wiring table, a parts list, an enclosure in STEP and STL, and a 3D page you can spin and pull apart.

```
cp -r starter ~/.claude/skills/omninvent-starter
pip install build123d
```

Then say: "Use the omninvent-starter skill. I want a desk clock that shows the temperature."

<table><tr><td width="50%"><img src="starter/examples/desk-thermometer/preview.jpg" alt="Desk thermometer"></td><td width="50%"><img src="starter/examples/dial-lamp/preview.jpg" alt="Dial lamp"></td></tr></table>

Both examples above are in [`starter/examples/`](starter/examples/) with all their output files. The [Starter page](https://omninvent.github.io/omninvent-open/starter/) walks through a session.

Starter is the open, lightweight path. The showcase below was produced by Omninvent's full system — coming soon. To hear when it lands, and to get new benchmark results as they come out, watch this repo (Watch → Custom → Releases).

## Showcase

Nine devices our full system designed. Each strip runs from the sentence the user typed to the finished device: idea, form, electronics, power or firmware, assembly, device.

### Desk Robot Companion

> "A small robot that stands on your desk: a rounded screen for a face that blinks and makes expressions, a head that turns and nods, two little fin arms that wave, and it turns to look at you when you speak." (translated from the Chinese original)

<a href="https://omninvent.github.io/omninvent-open/gallery/desk-robot-companion/"><img src="docs/assets/journey/desk-robot-companion.gif" alt="Desk Robot Companion: from the idea to the finished device" width="100%"></a>

7 parts · 43 wires · 11 printed parts · 11 logic tests passed · 36 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/desk-robot-companion/)

### Egg Character Speaker

> "An egg-shaped speaker for the living room or bookshelf that chats with you and switches characters, with a round screen for a face and a ring of light that dances with its voice." (translated from the Chinese original)

<a href="https://omninvent.github.io/omninvent-open/gallery/egg-character-speaker/"><img src="docs/assets/journey/egg-character-speaker.gif" alt="Egg Character Speaker: from the idea to the finished device" width="100%"></a>

4 parts · 8 wires · 8 printed parts · 8 logic tests passed · 22 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/egg-character-speaker/)

### Desk Focus Timer

> "Turn the knob on top to set the time. A small screen shows the minutes left, a ring of light slowly goes out, and it chimes softly when time is up." (translated from the Chinese original)

<a href="https://omninvent.github.io/omninvent-open/gallery/focus-timer/"><img src="docs/assets/journey/focus-timer.gif" alt="Desk Focus Timer: from the idea to the finished device" width="100%"></a>

7 parts · 22 wires · 6 printed parts · 11 logic tests passed · 18 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/focus-timer/)

### Indoor Climate Clock

> "A small clock that sits on your desk: one screen shows the time, today's weather and the room's temperature and humidity, and it sets itself over Wi-Fi." (translated from the Chinese original)

<a href="https://omninvent.github.io/omninvent-open/gallery/desk-weather-clock/"><img src="docs/assets/journey/desk-weather-clock.gif" alt="Indoor Climate Clock: from the idea to the finished device" width="100%"></a>

4 parts · 14 wires · 5 printed parts · 7 logic tests passed · 16 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/desk-weather-clock/)

### Desk Air Beacon

> "A palm-sized desk piece that measures CO2, temperature and humidity, shows the readings on a small screen, and turns its light ring from green to orange when it is time to open a window." (translated from the Chinese original)

<a href="https://omninvent.github.io/omninvent-open/gallery/air-beacon/"><img src="docs/assets/journey/air-beacon.gif" alt="Desk Air Beacon: from the idea to the finished device" width="100%"></a>

7 parts · 20 wires · 6 printed parts · 7 logic tests passed · 15 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/air-beacon/)

### Rain Pebble

> "A palm-sized, pebble-shaped desk clock that shows the time and today's weather, and glows soft blue when rain is coming within the hour."

<a href="https://omninvent.github.io/omninvent-open/gallery/pebble-weather-clock/"><img src="docs/assets/journey/pebble-weather-clock.gif" alt="Rain Pebble: from the idea to the finished device" width="100%"></a>

4 parts · 15 wires · 3 printed parts · 8 logic tests passed · 11 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/pebble-weather-clock/)

### Lyric Lightbox

> "A palm-sized clear box: your phone plays music over Bluetooth, the box plays it out loud, the screen scrolls the lyrics and the light follows the music." (translated from the Chinese original)

<a href="https://omninvent.github.io/omninvent-open/gallery/lyric-lightbox/"><img src="docs/assets/journey/lyric-lightbox.gif" alt="Lyric Lightbox: from the idea to the finished device" width="100%"></a>

8 parts · 25 wires · 5 printed parts · 5 logic tests passed · 25 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/lyric-lightbox/)

### Wall Portrait

> "A wall-hung portrait frame with a hidden 7-inch screen. The person in the picture stays almost still, then moves when someone walks up, and the picture dims at night."

<a href="https://omninvent.github.io/omninvent-open/gallery/living-portrait/"><img src="docs/assets/journey/living-portrait.gif" alt="Wall Portrait: from the idea to the finished device" width="100%"></a>

6 parts · 13 wires · 15 printed parts · 10 logic tests passed · 33 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/living-portrait/)

### Desk Photo Frame

> "An upright desk frame that plays short silent video loops of your family on a 4-inch color screen, wakes when someone walks by, and gets new clips from your phone over Wi-Fi with no app."

<a href="https://omninvent.github.io/omninvent-open/gallery/living-photo-frame/"><img src="docs/assets/journey/living-photo-frame.gif" alt="Desk Photo Frame: from the idea to the finished device" width="100%"></a>

4 parts · 11 wires · 3 printed parts · 6 logic tests passed · 24 part pairs checked, 0 collisions · [Open the engineering dossier →](https://omninvent.github.io/omninvent-open/gallery/living-photo-frame/)

Each folder has the requirement, the priced parts, three form studies, the wiring, the power numbers, the CAD, the firmware, the build guide and the check results. These are design packages, verified by automated engineering checks. Each has its own verification sheet.

## Bench

**The first end-to-end benchmark for AI engineering of intelligent devices, from requirement to firmware.**

| 6 | 20 | 161 | 49 | 199 |
|:-:|:-:|:-:|:-:|:-:|
| scored dimensions | public tasks, plus a sealed held-out set | seeded faults | correct controls | case folders |

It follows a device through every stage of its design and asks one question at each: would a mistake here be caught?

<p align="center"><img src="docs/assets/bench/pipeline.png" alt="The stages of a device design and the cases at each stage" width="100%"></p>

**How a case is made.** Take a correct design. Change one thing so that it is wrong. Keep the label.

<p align="center"><img src="docs/assets/bench/case.png" alt="A correct design, one seeded fault, the label, and what a checker answers" width="100%"></p>

**What is covered.** One tile per case. Filled tiles are designs with a seeded fault. Outlined tiles are controls: designs that look odd and are correct. Controls are there because a checker that rejects everything would catch every fault and still be useless.

<p align="center"><img src="docs/assets/bench/coverage.png" alt="Coverage grid: one tile per case, by dimension" width="100%"></p>

**Reference result.** Omninvent's verification stack, which is not in this repo, catches 129 of the 161 faults and blocks 1 of the 49 correct designs.

<p align="center"><img src="docs/assets/radar.png" alt="Reference result by dimension" width="70%"></p>
<p align="center"><img src="docs/assets/bench/families.png" alt="Reference result by fault family" width="100%"></p>

**Submit a result.** Write one line per case, score it, and open an issue with the table.

```
echo '{"id": "pw-ldo-overloaded", "faulty": true, "step": "wiring"}' >> predictions.jsonl
python benchmark/score.py predictions.jsonl
```

The cases and the rules are in [`benchmark/`](benchmark/). The [evaluation report](https://omninvent.github.io/omninvent-open/report.html) has the full write-up and follows one task from start to finish.

## Templates

A template is a starting point built on an open design that many people already use. You pick one and change the enclosure, the layout, the character and the add-ons. The parts that make it work reliably stay fixed.

| Template | Built on | Status |
|---|---|---|
| [Conversational voice core](templates/voice-core-xiaozhi/) | xiaozhi-esp32 | spec ready |
| [Walking mini quadruped](templates/quadruped-sesame/) | Sesame Robot | spec ready |
| [E-ink weather display](templates/eink-weather/) | esp32-weather-epd | spec ready |
| [SO-ARM101 companion kit](templates/so-arm101-companion/) | SO-ARM100 | spec ready |

"Spec ready" means the template is fully specified. No finished device made from it is in the showcase yet.

**Add your own template.** This is where we most want help. If you know an open design that works, write it down as a template: fill in one `template.json`, add a short README, open a pull request. The fields and the checklist are in [`templates/README.md`](templates/README.md).

## Run the site locally

```
python3 -m http.server -d docs 4310
```

## Follow the author

[YouTube @MorphMindAI](https://www.youtube.com/@MorphMindAI) · Rednote: scan the code below.

<img src="docs/assets/rednote-qr.jpg" alt="Rednote QR code" width="180">

## Contact

Questions and ideas: open an issue. Anything else: support@omninvent.ai

## Licence

Apache-2.0 for the code and our own designs. Third-party notices are in [`NOTICE`](NOTICE).

More soon.

