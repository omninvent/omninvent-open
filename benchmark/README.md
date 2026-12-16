# Bench

The first end-to-end benchmark for AI engineering of intelligent devices, from requirement to firmware.

This folder holds a dataset and a scoring protocol. It does not include checker code.

## What is here

| Path | Content |
|---|---|
| `cases/` | 213 device designs: 160 with exactly one seeded fault, 53 unusual but correct controls |
| `bases/` | The three correct designs every case starts from |
| `labels.jsonl` | The answer key: kind, dimension, family, step, title in English and Chinese, which files differ from the base |
| `not_yet_expressible.md` | 11 more seeded faults that have no folder, with the reason for each |
| `tasks/` | 20 public device briefs for end-to-end runs. A sealed held-out set also exists |
| `PROTOCOL.md` | How to score a checker or an agent |
| `score.py` | Reads your `predictions.jsonl`, prints the table |
| `example_predictions.jsonl` | A baseline that flags every case |

171 seeded faults in total: 160 published as folders, 11 described only. This is Bench v1.2: v1 had 199 folders; v1.1 added 14 fit, clearance and screw cases contributed by [Matthew Edmond](https://github.com/medmond78); v1.2 makes 70 cases consistent across stages (requirement, parts, pins, wires, power, firmware and hand-off agree with each other). The planted mistakes are unchanged.

## Run

```
python score.py example_predictions.jsonl
```

The script uses only the Python standard library. Replace the example file with your own predictions.

## Results

| System | Date | Faults caught (of 160) | Controls flagged (of 53) | Details |
|---|---|---|---|---|
| GPT-6.3 Astra, in Codex, medium reasoning, with tools | 2026-12-15 | 140 | 4 | [results/2026-12-15-gpt-6.3-astra-codex](results/2026-12-15-gpt-6.3-astra-codex/) |
| Omninvent verification stack (reference) | 2026-12-15 | 134 | 2 | below |

To add a row, run your system, score it, and open an issue with the table and your `predictions.jsonl`.

## Reference result

Omninvent's verification stack (not included in this repo): **134 of 171 seeded faults caught, 2 false alarms in 53 controls.**

| Dimension | Faults caught | Controls passed |
|---|---|---|
| Requirement coverage | 11 / 14 | 7 / 7 |
| Electrical correctness | 48 / 53 | 15 / 16 |
| Mechanical fit and assembly | 27 / 44 | 11 / 12 |
| Manufacturable and purchasable | 16 / 21 | 6 / 6 |
| Firmware | 11 / 15 | 5 / 5 |
| Honesty of the hand-off | 21 / 24 | 7 / 7 |
| **All** | **134 / 171** | **51 / 53** |

These totals count the 11 faults without a folder as not caught. Counted over the 160 published fault cases only, the same result is 134 of 160. The chart below shows v1.

![Results by dimension](../docs/assets/radar.png)

The evaluation report is at `docs/report.html`.

## Licence

Apache-2.0.
