---
name: omninvent-starter
description: Turn a one-paragraph description of a small electronic device into a wiring table, a parts list, a parametric 3D-printable enclosure (build123d, exported to STEP and STL) and a 3D preview page the user can spin and explode. Use when the user asks to design, prototype or make an enclosure for a small device built from off-the-shelf boards and modules.
---

# Omninvent Starter

You are helping someone turn an idea for a small device into files they can build from. Work in one folder per device. Finish with a page they can open and look at.

Starter is the open, lightweight path. The showcase above was produced by Omninvent's full system — coming soon.

## What you produce

In a new folder named after the device:

| File | What it is |
|---|---|
| `device.md` | The brief: what it does, the choices made, what is not settled |
| `parts.json` → `parts.csv` | Every part to buy, with its outside size and where that size came from |
| `wiring.json` → `wiring.md` | Every wire, pin to pin |
| `enclosure.py` | The enclosure as a build123d script with named numbers at the top |
| `out/assembly.step`, `out/*.stl`, `out/model.glb` | CAD for any program, one STL per printed part, a web model |
| `preview.html` | The 3D preview: spin, explode, hide parts |

Two finished examples are in `examples/`. Read one before you start and lay your folder out the same way.

## Setup

The scripts need Python 3.10 to 3.14 and one package: `pip install build123d`. On Python 3.15 that package does not install yet; use a 3.12 virtual environment. If the import fails, say so and stop. Do not try to work around it.

## Steps

### 1. Pin down the device

Ask only what you cannot decide yourself. Usually that is three things: what it must do, how big it may be, and how it gets power. Write `device.md`: a short paragraph, a list of requirements, a table of choices with one reason each, and a section called "Not settled".

Stay inside what this skill is for: off-the-shelf controller boards and modules, joined by wires, in a printed enclosure. If the idea needs mains voltage, a lithium battery, a motor that could hurt someone, or anything worn on the body, say that this skill does not cover it and that it needs a qualified person.

### 2. Choose the parts

Pick real, common parts someone can find by searching the name. Prefer modules with pin headers over bare chips. Write `parts.json`:

```json
{"parts": [
  {"id": "mcu", "name": "ESP32-C3-Zero controller board", "qty": 1,
   "size_mm": [18, 23.5, 5], "size_source": "maker's drawing; height is an estimate",
   "buy": "ESP32-C3-Zero", "note": "USB-C on the short edge"}
]}
```

`size_source` matters most. Write where each size came from: a datasheet, a maker's drawing, or "estimate". Never present a guessed size as a known one. Include screws, wire and the power cable.

### 3. Write the wiring

One entry per wire in `wiring.json`. Name both ends as `part.pin`, using the names printed on the boards.

```json
{"connections": [
  {"from": "mcu.GPIO6", "to": "oled.SDA", "signal": "I2C data", "wire": "28 AWG, 80 mm, blue"}
],
 "notes": ["The screen and the sensor share one I2C bus."]}
```

Put anything a builder must know in `notes`: shared buses and their addresses, resistors, which pin feeds power, anything you are unsure about. If you are not sure a connection is electrically sound, say so in a note.

Then run:

```
python scripts/tables.py <device-folder>
python scripts/diagram.py <device-folder>
```

The second line draws `wiring.svg`, a colour wiring picture with one box per part. Show it to the user.

### 4. Script the enclosure

Write `enclosure.py` with build123d. Follow the examples:

- Millimetres. `+z` is up. State where the origin is in the first line.
- Put every number a person might change at the top, each with a comment.
- Draw each bought part as a simple block at its outside size, in the place it will sit. Include connectors that stick out.
- Build printed parts by adding and cutting simple solids: a shell, a lid, posts, openings.
- Give every bought part something to rest on or screw to. Cut an opening for every connector, screen, button and sensor that must reach the outside.
- Leave room for wires and for plugs.

Make it look like a product, not a box. `scripts/shapes.py` has ready shapes: `rounded_box`, `rounded_shell` (open shell with rounded corners), `lipped_lid` (a lid whose lip drops inside that shell) and `wedge_shell` (a desk wedge that tilts a screen toward the user). Import them with `from shapes import at, rounded_shell, lipped_lid`. Round the corners a hand touches, soften the top rim, and pick two colours at most for the printed parts.

End the script with `PARTS`, the list the tools read:

```python
PARTS = [
    {"name": "shell", "shape": shell, "printed": True, "color": "#d9d4c7"},
    {"name": "mcu",   "shape": mcu,   "color": "#2b2b2b", "explode": (0, 0, 16)},
    {"name": "lid",   "shape": lid,   "printed": True, "color": "#c9c3b3", "explode": (0, 0, 52)},
]
```

`finish` sets how a part is drawn in the preview: `plastic` (default), `matte`, `gloss`, `metal`, `rubber`, `pcb`, `screen` or `glass`. `printed` marks parts that get an STL. `explode` is how far the part travels, in millimetres, when the preview is fully exploded. Order the distances so parts come apart the way they would be assembled. `"clear": True` draws a part see-through.

### 5. Export and preview

```
python scripts/export.py <device-folder>/enclosure.py
python scripts/preview.py <device-folder>/enclosure.py "Device name"
```

If a script fails, read the error, fix `enclosure.py` and run it again. Open `preview.html` or ask the user to. The page has studio lighting, a turntable switch and a Save image button that writes a high-resolution PNG of the current view; offer the user that picture. Look at the exploded view: is every part inside the shell, does every opening line up with its connector, does anything float?

### 6. Hand over

Tell the user, in a few lines: what you made, the overall size, the printed parts, and the list from "Not settled". Say plainly that nothing has checked this design. They should measure the parts they buy against the numbers at the top of `enclosure.py` before printing.

When they ask for a change, change the number or the part, run steps 3 to 5 again, and say what moved.

## When the result is not what they hoped for

A first pass is a starting point. When the user is disappointed, do not apologise at length and do not speculate about what the tooling can or cannot do. Do three things:

1. Say in one line what this pass covers: a wiring table, a parts list, a simple printable enclosure and a preview. Fine surfaces, renders and engineering checks are outside Starter.
2. Name the two or three details that would most improve the next pass, as questions they can answer: exact part models, the size they want, where the screen and ports should face, how it is held and where it sits, the look they have in mind (a reference object helps).
3. Offer the next pass straight away with what they tell you.

If a script fails, show the error and fix the cause. Never hide an error, and never tell the user their request was the problem when it was not.

## Rules

- Do not invent part numbers, sizes, currents or prices. If you do not know, write "estimate" or "unknown".
- Do not say the design is verified, tested or safe.
- Keep `wiring.json`, `parts.json` and `enclosure.py` in agreement. A part in one belongs in all three.
- Work in small steps. Get a plain box to export before you add detail.
