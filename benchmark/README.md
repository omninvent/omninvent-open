# Bench

The first end-to-end benchmark for AI engineering of intelligent devices, from requirement to firmware.

This folder holds a dataset and a scoring protocol. It does not include checker code.

## What is here

| Path | Content |
|---|---|
| `cases/` | 199 device designs: 150 with exactly one seeded fault, 49 unusual but correct controls |
| `bases/` | The three correct designs every case starts from |
| `labels.jsonl` | The answer key: kind, dimension, family, step, title in English and Chinese, which files differ from the base |
| `not_yet_expressible.md` | 11 more seeded faults that have no folder, with the reason for each |
| `tasks/` | 20 public device briefs for end-to-end runs. A sealed held-out set also exists |
| `PROTOCOL.md` | How to score a checker or an agent |
| `score.py` | Reads your `predictions.jsonl`, prints the table |
| `example_predictions.jsonl` | A baseline that flags every case |

161 seeded faults in total: 150 published as folders, 11 described only.

## Run

```
python score.py example_predictions.jsonl
```

The script uses only the Python standard library. Replace the example file with your own predictions.

## Results

| System | Date | Faults caught (of 150) | Controls flagged (of 49) | Details |
|---|---|---|---|---|
| GPT-6.3 Astra, in Codex, medium reasoning, with tools | 2026-12-15 | 135 | 21 | [results/2026-12-15-gpt-6.3-astra-codex](results/2026-12-15-gpt-6.3-astra-codex/) |
| Omninvent verification stack (reference) | 2026-12-10 | 129 | 1 | below |

To add a row, run your system, score it, and open an issue with the table and your `predictions.jsonl`.

## Reference result

Omninvent's verification stack (not included in this repo): **129 of 161 seeded faults caught, 1 false alarm in 49 controls.**

| Dimension | Faults caught | Controls passed |
|---|---|---|
| Requirement coverage | 11 / 14 | 7 / 7 |
| Electrical correctness | 48 / 53 | 15 / 16 |
| Mechanical fit and assembly | 22 / 34 | 8 / 8 |
| Manufacturable and purchasable | 16 / 21 | 6 / 6 |
| Firmware | 11 / 15 | 5 / 5 |
| Honesty of the hand-off | 21 / 24 | 7 / 7 |
| **All** | **129 / 161** | **48 / 49** |

These totals count the 11 faults without a folder as not caught. Counted over the 150 published fault cases only, the same result is 129 of 150.

![Results by dimension](../docs/assets/radar.png)

The evaluation report is at `docs/report.html`.

## Licence

Apache-2.0.
