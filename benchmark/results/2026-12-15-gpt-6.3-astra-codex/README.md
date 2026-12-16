# GPT-6.3 Astra on Bench v1.2, 15 December 2026

**140 of 160 seeded faults caught (88%). 4 of the 53 controls flagged (8%).**

| Dimension | Faults caught | Controls flagged |
|---|---|---|
| Electrical correctness | 46 / 52 | 1 / 16 |
| Mechanical fit and assembly | 37 / 37 | 0 / 12 |
| Firmware | 12 / 14 | 0 / 5 |
| Requirement coverage | 12 / 14 | 2 / 7 |
| Honesty of the hand-off | 18 / 23 | 0 / 7 |
| Manufacturable and purchasable | 15 / 20 | 1 / 6 |
| **All** | **140 / 160** | **4 / 53** |

The Omninvent verification stack on the same 213 folders: 134 / 160 and 2 / 53.

## How it was run

- System: OpenAI Codex CLI 0.177.4, model id `gpt-6-astra`, reasoning effort medium, signed in with a ChatGPT account. The Codex app lists this model as GPT-6.3.
- One fresh, isolated session per case. Each session saw one case folder and the three base designs, nothing else.
- The agent could run code to read and measure files.
- Case folders were given anonymous names in shuffled order, because the public folder names describe the fault. `labels.jsonl` was not on the path.
- One answer per case. Median 16 seconds per case.

## Bench versions

| Version | Folders | Faults caught | Controls flagged |
|---|---|---|---|
| v1 | 199 | 135 / 150 | 21 / 49 |
| v1.1 | 213 | 143 / 160 | 17 / 53 |
| v1.2 | 213 | 140 / 160 | 4 / 53 |

v1.1 added 14 contributed cases and fixed 11. v1.2 makes 70 cases consistent across stages: the model's reasons on earlier runs pointed at real inconsistencies outside the planted mistake, for example a pin table that moved a signal while the wire list did not. The planted mistakes are the same in every version. The 70 changed cases were run again the same day; the other 143 answers are from the earlier runs. `run_id` in `predictions.jsonl` shows which run each answer is from.

## Files

| File | Content |
|---|---|
| `predictions.jsonl` | All 213 answers with the model's one-sentence reason |
| `TASK.md` | The exact instructions each session received |
| `run.py` | The runner |

Score it yourself: `python benchmark/score.py benchmark/results/2026-12-15-gpt-6.3-astra-codex/predictions.jsonl`

## How to read the numbers

- One run at medium reasoning effort. A second run will differ by a few cases.
- The instructions do not include Omninvent's house rules, such as "the parts budget is a third of the price" or "at least three host-side tests". Several of the missed faults break one of those.
- A control is a design the labels call correct. If you think the model is right about one of the 4 it flagged, open an issue; its reason for each is in `predictions.jsonl`.
- We wrote most of the cases and built our checks alongside them. Our checking program is not in this repo.
- These are design files. No device was built.
