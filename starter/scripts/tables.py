"""Turn wiring.json and parts.json into files people read.

    python scripts/tables.py path/to/device-folder

Reads   wiring.json   {"connections": [{"from": "mcu.GPIO6", "to": "oled.SDA", "signal": "I2C data", "wire": "28 AWG, 80 mm"}], "notes": [...]}
        parts.json    {"parts": [{"id": "mcu", "name": "...", "qty": 1, "size_mm": [23.5, 18, 5], "size_source": "datasheet", "buy": "search words", "note": ""}]}
Writes  wiring.md     a table, one row per wire
        parts.csv     a shopping list a spreadsheet can open

It only changes the format. It does not judge whether the wiring is right.
"""
import csv, json, sys
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1])
    wiring = json.loads((d / "wiring.json").read_text(encoding="utf-8"))
    parts = json.loads((d / "parts.json").read_text(encoding="utf-8"))["parts"]
    rows = wiring["connections"]
    md = ["# Wiring", "", f"{len(rows)} wires.", "", "| # | From | To | Signal | Wire |", "|---|---|---|---|---|"]
    md += [f"| {i} | `{r['from']}` | `{r['to']}` | {r.get('signal', '')} | {r.get('wire', '')} |" for i, r in enumerate(rows, 1)]
    if wiring.get("notes"):
        md += ["", "## Notes", ""] + [f"- {n}" for n in wiring["notes"]]
    (d / "wiring.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    with open(d / "parts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "qty", "size_mm", "size_source", "buy", "note"])
        for p in parts:
            w.writerow([p["id"], p["name"], p.get("qty", 1), " x ".join(str(v) for v in p.get("size_mm", [])),
                        p.get("size_source", ""), p.get("buy", ""), p.get("note", "")])
    print(f"wiring.md ({len(rows)} wires), parts.csv ({len(parts)} parts)")


if __name__ == "__main__":
    main()
