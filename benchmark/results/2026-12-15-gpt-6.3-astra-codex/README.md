# GPT-6.3 Astra on Bench v1.1, 15 December 2026

**143 of 160 seeded faults caught (89%). 17 of the 53 controls flagged (32%).**

| Dimension | Faults caught | Controls flagged |
|---|---|---|
| Electrical correctness | 50 / 52 | 7 / 16 |
| Mechanical fit and assembly | 37 / 37 | 3 / 12 |
| Firmware | 12 / 14 | 0 / 5 |
| Requirement coverage | 12 / 14 | 3 / 7 |
| Honesty of the hand-off | 18 / 23 | 2 / 7 |
| Manufacturable and purchasable | 14 / 20 | 2 / 6 |
| **All** | **143 / 160** | **17 / 53** |

The Omninvent verification stack on the same 213 folders: 134 / 160 and 2 / 53.

## How it was run

- System: OpenAI Codex CLI 0.177.4, model id `gpt-6-astra`, reasoning effort medium, signed in with a ChatGPT account. The Codex app lists this model as GPT-6.3.
- One fresh, isolated session per case. Each session saw one case folder and the three base designs, nothing else.
- The agent could run code to read and measure files.
- Case folders were given anonymous names in shuffled order, because the public folder names describe the fault. `labels.jsonl` was not on the path.
- One answer per case. Median 16 seconds per case.

## Bench v1 and v1.1

The first run was on Bench v1 (199 folders): 135 / 150 caught, 21 / 49 controls flagged. Reading the model's reasons showed that some of our cases were inconsistent across stages: battery-powered designs whose requirement still said USB, whose parts list had no battery, and whose LED ring drew 0 mA; and a 40 mm pendant that still listed a 47 mm ring. The model was right to object. Bench v1.1 fixes those 11 cases and adds 14 contributed ones. The 25 new or changed cases were run again the same day; the other 188 answers are from the first run. `run_id` in `predictions.jsonl` shows which run each answer is from.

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
- A control is a design the labels call correct. If you think the model is right about one of the 17 it flagged, open an issue; its reason for each is in `predictions.jsonl`.
- We wrote most of the cases and built our checks alongside them. Our checking program is not in this repo.
- These are design files. No device was built.
