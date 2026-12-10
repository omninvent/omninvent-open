# Omninvent Starter

Describe a device to your coding agent. Get back a wiring table, a parts list, a printable enclosure, and a 3D page you can spin and explode.

<table><tr>
<td width="50%"><a href="examples/desk-thermometer/"><img src="examples/desk-thermometer/preview.jpg" alt="Desk thermometer, exploded"></a></td>
<td width="50%"><a href="examples/dial-lamp/"><img src="examples/dial-lamp/preview.jpg" alt="Dial lamp, exploded"></a></td>
</tr>
<tr>
<td colspan="2"><img src="examples/dial-lamp/wiring.svg" alt="Dial lamp wiring diagram"></td>
</tr></table>

## Quickstart

```
cp -r starter ~/.claude/skills/omninvent-starter
pip install build123d
```

Then tell your agent: *"Use the omninvent-starter skill. I want a desk clock that shows the temperature."*

That is the Claude Code path. With Codex, Cursor or any other agent, keep the folder anywhere in your project and say: *"Read starter/SKILL.md and follow it."*

## What you get

| File | |
|---|---|
| `device.md` | The brief, the choices, and what is not settled |
| `parts.csv` | The shopping list, with the size of each part and where that size came from |
| `wiring.md` | Every wire, pin to pin |
| `wiring.svg` | The same wiring as a colour diagram |
| `enclosure.py` | The enclosure as a short build123d script. Change a number, run it again |
| `out/assembly.step` | The whole model, for any CAD program |
| `out/*.stl` | One file per printed part, for your slicer |
| `preview.html` | Double-click it. Drag to spin. Slide to explode |

## See it before you run it

Two finished examples, with all their output files:

- [`examples/desk-thermometer/`](examples/desk-thermometer/): a USB-powered box with a small screen and a temperature sensor. Two printed parts.
- [`examples/dial-lamp/`](examples/dial-lamp/): a round lamp with a 16-LED ring and a knob in the middle. Four printed parts.

Open either `preview.html`.

## The scripts

There are three small scripts in `scripts/`. Your agent runs them. You can too.

```
python scripts/tables.py  examples/dial-lamp                 # wiring.json, parts.json -> wiring.md, parts.csv
python scripts/diagram.py examples/dial-lamp                 # wiring.json -> wiring.svg
python scripts/export.py  examples/dial-lamp/enclosure.py    # -> out/assembly.step, out/*.stl, out/model.glb
python scripts/preview.py examples/dial-lamp/enclosure.py    # -> preview.html
```

`preview.html` loads three.js from a CDN, so it needs a network connection the first time.

## What it is not

Starter is the open, lightweight path. The showcase above was produced by Omninvent's full system — coming soon.

Nothing checks a design made with Starter, so you have to. Measure the parts you buy. Read the wiring twice. Print a test piece before the real one.

Apache-2.0.
