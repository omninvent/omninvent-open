# GPT-6.3 Astra on Bench, 15 December 2026

**135 of 150 seeded faults caught (90%). 21 of the 49 controls flagged as faulty (43%).** Bench v1, 199 cases.

| Dimension | Faults caught | Controls flagged |
|---|---|---|
| Electrical correctness | 51 / 52 | 9 / 16 |
| Mechanical fit and assembly | 27 / 27 | 3 / 8 |
| Firmware | 12 / 14 | 0 / 5 |
| Requirement coverage | 12 / 14 | 4 / 7 |
| Honesty of the hand-off | 19 / 23 | 3 / 7 |
| Manufacturable and purchasable | 14 / 20 | 2 / 6 |
| **All** | **135 / 150** | **21 / 49** |

For comparison, the Omninvent reference result on the same 199 folders is 129 / 150 and 1 / 49.

## How it was run

- System: OpenAI Codex CLI 0.177.4, model id `gpt-6-astra`, reasoning effort medium, signed in with a ChatGPT account. The Codex app lists this model as GPT-6.3.
- One fresh, isolated session per case. Each session saw one case folder and the three base designs, nothing else.
- The agent could run code to read and measure files.
- Case folders were renamed `c001` to `c199` in shuffled order, because the public folder names describe the fault. `labels.jsonl` was not on the path.
- One run per case. No retries were needed. Median 16 seconds per case.
- Commit of the cases: `7ff1b7b`.

## Files

| File | Content |
|---|---|
| `predictions.jsonl` | All 199 answers with the model's one-sentence reason. `run_id` is the anonymous name the model saw |
| `TASK.md` | The exact instructions each session received |
| `run.py` | The runner |

Score it yourself: `python benchmark/score.py benchmark/results/2026-12-15-gpt-6.3-astra-codex/predictions.jsonl`

## Read this before quoting the numbers

- It is one run at medium reasoning effort. A second run will differ by a few cases.
- The instructions do not include Omninvent's house rules. Several of the 15 missed faults break a house rule the model was never told, such as "the parts budget is a third of the price" or "at least three host-side tests". A system that knows the rules should do better on those.
- A control is a design our labels call correct. A control changes one stage of a base design, and the other stages are not always updated to match. On a first read, the model's objection to at least three of the 21 flagged controls is fair: `need-tall-thin` (a 47 mm ring in a 40 mm envelope), `pw-battery-runtime-right` and `pw-battery-runtime-null` (battery-only power when the requirement says USB). So 21 of 49 is an upper bound on its false alarms. We are reviewing all 21 and will publish the outcome here. The model's reason for each is in `predictions.jsonl`.
- We wrote the cases and built our checks alongside them. The reference row has a home advantage.
- The Omninvent reference result comes from a checking program that is not in this repo.
- These are design files. No device was built.
