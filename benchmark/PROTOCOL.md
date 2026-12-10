# Protocol

This is how to score a checker, or an agent acting as one, on the seeded-fault set.

## The question

Each folder under `cases/` is one device design. For each case, answer two things:

1. Is this design faulty?
2. If so, at which step: `need`, `plan`, `wiring`, `structure`, `firmware`, `hand-off` or `project record`.

A fault case is a correct design with exactly one thing broken. A control case is an unusual design that is correct. Controls look odd on purpose: a part priced at zero because the user already owns it, two loads that never peak together.

## What you may use

- The files in the case folder.
- The three correct base designs under `bases/`. Every case starts from one of them.
- Public datasheets and your own tools.

Do not read `labels.jsonl` while predicting. It is the answer key.

## What a case contains

| Folder or file | Content |
|---|---|
| `01-need/need.json` | The requirement: must-haves, size, weight, price limits |
| `02-plan/plan.json` | Parts with model, quantity, price, dimensions and source |
| `04-wiring/interface.json` | Pins, wires, and the power table: sources, converters, rails, loads |
| `05-structure/` | `structure.json`, `assembly.step`, printable STL files (geometry cases) |
| `06-firmware/` | Firmware project files and `tool_results.json` (firmware cases) |
| `07-deliver/` | The hand-off: `check.json` with one row per requirement, and its documents |
| `checks/` | Stored check results that the hand-off cites (36 cases) |

Three things to know before you start:

- Prose files (`.md`) and `assembly.glb` are one-character placeholders. They are not the fault.
- Firmware cases are not compiled. `06-firmware/tool_results.json` gives the build and host-test exit codes and output that the case supplies. Judge the design from those results.
- A stored check result carries `_meta.inputs`: for each file it read, the first 16 hex digits of that file's SHA-256 at the time. A result whose inputs have since changed is out of date. `checks/steps.json` records the same for each step that passed.

## Scoring

Write one line per case to `predictions.jsonl`:

```
{"id": "pin-strapping-used", "faulty": true, "step": "wiring"}
```

Then run:

```
python score.py predictions.jsonl
```

It prints, overall and per dimension:

- **Catch rate**: faults you flagged, divided by all faults, shown with the count.
- **False-alarm rate**: controls you flagged, divided by all controls, shown with the count.
- **Step ok**: faults you flagged at the right step. This is extra information and does not count toward the headline result.

A case with no prediction counts as "not faulty". A warning does not count as a flag. Decide yes or no.

## Reporting

Report both rates, each with its count, overall and for the six dimensions. Always give both. A checker that flags everything scores 100% on catch rate and 100% on false alarms.

State whether you count over the 150 published fault cases or over all 161. The 11 faults listed in `not_yet_expressible.md` have no folder. Counting over 161 treats them as not caught.

State what the checker is: a program, a model, or a model with tools, and its version.

## The task set

`tasks/` holds 20 device briefs with fixed answers, hard limits and traps, for end-to-end runs. A further set of tasks is sealed and held out. Only the scores on it are recorded.
