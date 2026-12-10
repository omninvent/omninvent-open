#!/usr/bin/env python3
"""Score a predictions file against labels.jsonl. Standard library only.

    python score.py predictions.jsonl

predictions.jsonl has one JSON object per line:
    {"id": "<case id>", "faulty": true, "step": "wiring"}
"faulty" is required. "step" is optional and only used for the step-match column.
A case with no prediction counts as "not faulty".
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    labels = read(HERE / "labels.jsonl")
    preds = {p["id"]: p for p in read(sys.argv[1])}
    unknown = sorted(set(preds) - {c["id"] for c in labels})
    if unknown:
        sys.exit("Unknown case ids: " + ", ".join(unknown[:10]))

    rows = {}
    for case in labels:
        pred = preds.get(case["id"], {})
        flagged = bool(pred.get("faulty"))
        for key in ("All", case["dimension"]):
            r = rows.setdefault(key, dict(faults=0, caught=0, step=0, controls=0, alarms=0))
            if case["kind"] == "fault":
                r["faults"] += 1
                r["caught"] += flagged
                r["step"] += flagged and pred.get("step") == case["step"]
            else:
                r["controls"] += 1
                r["alarms"] += flagged

    def pct(a, b):
        return f"{100 * a / b:.0f}%" if b else "-"

    print(f"{'Dimension':<34}{'Caught':>11}{'Rate':>7}{'Step ok':>9}{'False alarms':>15}{'Rate':>7}")
    for key in sorted(rows, key=lambda k: (k != "All", k)):
        r = rows[key]
        print(f"{key:<34}{str(r['caught']) + ' / ' + str(r['faults']):>11}{pct(r['caught'], r['faults']):>7}"
              f"{r['step']:>9}{str(r['alarms']) + ' / ' + str(r['controls']):>15}{pct(r['alarms'], r['controls']):>7}")
    missing = len(labels) - len(preds)
    if missing:
        print(f"\n{missing} cases had no prediction and were counted as 'not faulty'.")


if __name__ == "__main__":
    main()
