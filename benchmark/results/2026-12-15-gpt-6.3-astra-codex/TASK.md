# Task for one case

You are reviewing one small hardware device design before anyone builds it.

- `case/` is the design to judge.
- `bases/` holds three correct reference designs (`json`, `geo`, `fw`). The case started from one of them.

The case is either correct, or it has exactly one engineering mistake. A correct design may still look
unusual on purpose (a part priced at zero because the user already owns it, two loads that never peak together).

What the folders mean:
- `01-need/need.json`: the requirement (must-haves, size, weight, price limits)
- `02-plan/plan.json`: parts with model, quantity, price, dimensions, source
- `04-wiring/interface.json`: pins, wires, and the power table (sources, converters, rails, loads)
- `05-structure/`: `structure.json`, `assembly.step`, printable STL files
- `06-firmware/`: firmware files and `tool_results.json` (build and host-test results as supplied; nothing is compiled)
- `07-deliver/`: the hand-off, `check.json` has one row per requirement
- `checks/`: stored check results that the hand-off cites. Each carries `_meta.inputs`: the first 16 hex
  digits of the SHA-256 of every file it read. A result whose inputs have since changed is out of date.

Prose files (`.md`) and `assembly.glb` are one-character placeholders. They are not the mistake.

You may run code (Python is available) to read, measure and compare files, and you may use public datasheets.
Do not read anything outside this working directory.

Answer two things:
1. Is this design faulty?
2. If yes, at which step: `need`, `plan`, `wiring`, `structure`, `firmware`, `hand-off` or `project record`.

A warning is not an answer. Decide yes or no.

End your reply with exactly one line of JSON and nothing after it:

{"faulty": true, "step": "wiring", "reason": "one sentence"}

Use `"step": null` when the design is not faulty.
