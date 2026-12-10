"""Draw wiring.json as a picture: one box per part, one coloured line per wire.

    python scripts/diagram.py path/to/device-folder

Reads   wiring.json, parts.json
Writes  wiring.svg   opens in any browser; drop it into a README or a slide

Power is red, ground is dark, every other signal gets its own colour.
It only draws what the file says. It does not judge whether the wiring is right.
"""
import json, re, sys
from html import escape
from pathlib import Path

INK, MUT, LINE, BG, PANEL = "#1c1a15", "#6d675a", "#cfc9b9", "#ece9e0", "#f7f5ee"
POWER, GROUND = "#c8553d", "#1c1a15"
SIGNALS = ["#2f6fb0", "#2f8f57", "#c08a1e", "#7a4fa3", "#1f8a8a", "#b0486f", "#5a6b2f", "#3d4fb0"]
ROW, HEAD, BOX_W, GAP_X, GAP_Y, PAD = 24, 40, 230, 190, 28, 40


def colour(conn, seen):
    text = f"{conn['from']} {conn['to']} {conn.get('signal', '')}".lower()
    if re.search(r"\bgnd\b|ground", text):
        return GROUND
    if re.search(r"\b(3v3|5v|vcc|vin|vbus|vbat|\d(\.\d)? ?v)\b|power", text):
        return POWER
    key = conn.get("signal") or conn["from"]
    return seen.setdefault(key, SIGNALS[len(seen) % len(SIGNALS)])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1])
    conns = json.loads((d / "wiring.json").read_text(encoding="utf-8"))["connections"]
    names = {p["id"]: p["name"] for p in json.loads((d / "parts.json").read_text(encoding="utf-8"))["parts"]}

    pins, degree = {}, {}                      # part -> its pins in the order they first appear; part -> wire count
    for c in conns:
        for end in (c["from"], c["to"]):
            part, _, pin = end.partition(".")
            pins.setdefault(part, [])
            if pin not in pins[part]:
                pins[part].append(pin)
            degree[part] = degree.get(part, 0) + 1
    hub = max(degree, key=degree.get)          # the part with the most wires sits in the middle
    others = sorted((p for p in pins if p != hub), key=lambda p: -degree[p])
    cols = {"left": others[1::2], "mid": [hub], "right": others[0::2]}
    side = {p: s for s, ps in cols.items() for p in ps}

    height = lambda p: HEAD + ROW * len(pins[p]) + 10
    col_h = {s: sum(height(p) for p in ps) + GAP_Y * (len(ps) - 1) for s, ps in cols.items() if ps}
    total_h = max(col_h.values())
    x_of = {"left": PAD, "mid": PAD + BOX_W + GAP_X, "right": PAD + 2 * (BOX_W + GAP_X)}
    if not cols["left"]:
        x_of = {"mid": PAD, "right": PAD + BOX_W + GAP_X}
    width = max(x_of.values()) + BOX_W + PAD
    top = 70

    box = {}
    for s, ps in cols.items():
        y = top + (total_h - col_h.get(s, 0)) / 2
        for p in ps:
            box[p] = (x_of[s], y)
            y += height(p) + GAP_Y

    def anchor(end, toward):
        """Where a wire leaves this pin: on the side of the box that faces the other part."""
        part, _, pin = end.partition(".")
        x, y = box[part]
        yy = y + HEAD + ROW * pins[part].index(pin) + ROW / 2
        if side[part] == "left" or (side[part] == "mid" and toward == "right"):
            return x + BOX_W, yy, 1
        if side[part] == "right" or side[part] == "mid":
            return x, yy, -1

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {top + total_h + 70:.0f}" '
           f'font-family="\'IBM Plex Mono\',ui-monospace,Menlo,monospace">',
           f'<rect width="100%" height="100%" fill="{BG}"/>',
           f'<text x="{PAD}" y="38" font-size="13" letter-spacing="1.5" fill="{MUT}">WIRING · {len(conns)} WIRES · {len(pins)} PARTS</text>']
    seen, wires = {}, []
    for c in conns:
        a, b = c["from"].split(".")[0], c["to"].split(".")[0]
        x1, y1, d1 = anchor(c["from"], side[b])
        x2, y2, d2 = anchor(c["to"], side[a])
        bend = max(60, abs(x2 - x1) * 0.45) if side[a] != side[b] else 70
        col = colour(c, seen)
        wires.append(f'<path d="M{x1:.0f},{y1:.0f} C{x1 + d1 * bend:.0f},{y1:.0f} {x2 + d2 * bend:.0f},{y2:.0f} {x2:.0f},{y2:.0f}" '
                     f'fill="none" stroke="{col}" stroke-width="2.4" stroke-linecap="round" opacity=".92">'
                     f'<title>{escape(c["from"])} to {escape(c["to"])}: {escape(c.get("signal", ""))}</title></path>'
                     f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="3.6" fill="{col}"/><circle cx="{x2:.0f}" cy="{y2:.0f}" r="3.6" fill="{col}"/>')
    signal_of = {}
    for c in conns:
        for end in (c["from"], c["to"]):
            signal_of.setdefault(end, c.get("signal", ""))
    for p, (x, y) in box.items():
        title = names.get(p, p)
        title = title if len(title) <= 28 else title[:27] + "…"
        out.append(f'<rect x="{x}" y="{y:.0f}" width="{BOX_W}" height="{height(p)}" rx="8" fill="{PANEL}" stroke="{INK if p == hub else LINE}" stroke-width="{1.6 if p == hub else 1.2}"/>'
                   f'<text x="{x + 14}" y="{y + 18:.0f}" font-size="12" font-weight="600" fill="{INK}" font-family="\'IBM Plex Sans\',system-ui,sans-serif">{escape(title)}</text>'
                   f'<text x="{x + 14}" y="{y + 32:.0f}" font-size="10" fill="{MUT}">{escape(p)}</text>')
        for i, pin in enumerate(pins[p]):
            yy = y + HEAD + ROW * i + ROW / 2 + 4
            note = "" if p == hub else signal_of.get(f"{p}.{pin}", "")
            out.append(f'<text x="{x + 14}" y="{yy:.0f}" font-size="12" fill="{INK}">{escape(pin)}</text>'
                       + (f'<text x="{x + BOX_W - 14}" y="{yy:.0f}" font-size="10" fill="{MUT}" text-anchor="end">{escape(note[:22])}</text>' if note else ""))
    out += wires
    ly = top + total_h + 42
    legend = [("power", POWER), ("ground", GROUND)] + [(k, v) for k, v in seen.items()]
    lx = PAD
    for label, col in legend:
        label = label[:20]
        if lx + 40 + 7 * len(label) > width - PAD:
            break
        out.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 22}" y2="{ly}" stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>'
                   f'<text x="{lx + 30}" y="{ly + 4}" font-size="11" fill="{MUT}">{escape(label)}</text>')
        lx += 48 + 7 * len(label)
    out.append("</svg>")
    (d / "wiring.svg").write_text("\n".join(out), encoding="utf-8")
    print(f"wiring.svg: {len(conns)} wires, {len(pins)} parts")


if __name__ == "__main__":
    main()
