"""Step 3 - three shape directions for the Pebble Weather Clock.

Each direction wraps a hollow pebble shell around the key parts, drawn as
plain blocks at their real outline size from 02-plan/plan.json.

Part thicknesses are NOT known yet (plan.json lists them as null). The
blocks below use ASSUMED thickness envelopes, marked ASSUMED. Step 5
replaces them with measured values.

Run:  python 03-form/concepts.py
Writes concept_{a,b,c}.step / .glb and form.json next to this file.
"""
import json
from pathlib import Path

from build123d import (Axis, Box, Color, Compound, Cylinder, Ellipse, GeomType,
                       Location, Pos, Rot, extrude, export_gltf, export_step,
                       fillet)

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE.parent / "02-plan" / "plan.json").read_text())
DIMS = {p["id"]: p["dims_mm"] for p in PLAN["parts"]}
LIMIT = json.loads((HERE.parent / "01-need" / "need.json").read_text())["size_limit_mm"]

# Real outline sizes from the plan (x, y). Thickness is assumed.
SCR_W, SCR_D = DIMS["lcd_154_st7789"][0], DIMS["lcd_154_st7789"][1]   # 50 x 35
RING_OD = DIMS["ws2812_ring12"][0]                                     # 47
RING_ID = 26.0                                                         # plan dims_note
MCU_L, MCU_W = DIMS["esp32_c3_zero"][0], DIMS["esp32_c3_zero"][1]     # 23.5 x 18
SCR_T = 7.0    # ASSUMED: screen module + connector on the back
RING_T = 4.0   # ASSUMED: ring PCB + LEDs
MCU_T = 7.0    # ASSUMED: board + USB-C socket + parts on both sides
WIN = 30.0     # ASSUMED: visible screen area ~28 mm square, centered on module
WALL = 2.0
EPS = 1e-3


def pebble(L, W, H, r_top, r_bot):
    """Elliptic slab with big rounded top and bottom edges."""
    s = extrude(Ellipse(L / 2, W / 2), H)
    rims = [e for e in s.edges() if e.geom_type == GeomType.ELLIPSE]
    top = max(rims, key=lambda e: e.center().Z)
    bot = min(rims, key=lambda e: e.center().Z)
    s = fillet([top], r_top)
    rims = [e for e in s.edges() if e.geom_type == GeomType.ELLIPSE]
    bot = min(rims, key=lambda e: e.center().Z)
    return fillet([bot], r_bot)


def vol(s):
    return 0.0 if s is None else sum(x.volume for x in s.solids())


def big_box(zmin=None, zmax=None, ymin=None, ymax=None):
    lo = [-500, -500, -500]
    hi = [500, 500, 500]
    if zmin is not None: lo[2] = zmin
    if zmax is not None: hi[2] = zmax
    if ymin is not None: lo[1] = ymin
    if ymax is not None: hi[1] = ymax
    return Pos((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2) * Box(
        hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])


def push(part, shell, direction, clearance=1.0, step=0.25, limit=80):
    """Slide a part along `direction` until it would touch the shell, then back off."""
    dx, dy, dz = direction
    moved = 0.0
    while moved < limit:
        trial = Pos(dx * (moved + step), dy * (moved + step), dz * (moved + step)) * part
        if vol(trial & shell) > EPS:
            break
        moved += step
    back = max(moved - clearance, 0)
    return Pos(dx * back, dy * back, dz * back) * part


def lift(part, shell, outer, step=0.25, limit=40):
    """Raise a part from the floor until it sits fully inside without touching the shell."""
    z = 0.0
    while z < limit:
        trial = Pos(0, 0, z) * part
        if vol(trial & shell) <= EPS and vol(trial - outer) <= EPS:
            return trial
        z += step
    return part


def make_body(L, W, H, rt, rb, tf, foot_cut):
    """Outer and inner (cavity) solids, placed by transform tf, flat foot at z=0."""
    outer = tf * pebble(L, W, H, rt, rb)
    inner = tf * (Pos(0, 0, WALL) * pebble(L - 2 * WALL, W - 2 * WALL, H - 2 * WALL,
                                            rt - WALL, max(rb - WALL, 1.0)))
    z0 = outer.bounding_box().min.Z + foot_cut
    outer = Pos(0, 0, -z0) * (outer & big_box(zmin=z0))
    inner = Pos(0, 0, -z0) * inner
    shell = outer - (inner & big_box(zmin=WALL))   # walls + a 2 mm flat floor
    return outer, inner, shell


def concept_a():
    """River Stone: low pebble, screen on top, glow band at the foot lights the desk."""
    outer, inner, shell = make_body(92, 72, 34, 14, 6, Location(), 0)
    top_in = inner.bounding_box().max.Z
    screen = Pos(0, 0, top_in - 0.5 - SCR_T / 2) * Box(SCR_W, SCR_D, SCR_T)
    ring = Pos(0, 0, WALL + 0.5 + RING_T / 2) * (Cylinder(RING_OD / 2, RING_T) - Cylinder(RING_ID / 2, RING_T))
    mcu = Pos(0, 0, 10 + MCU_T / 2) * Box(MCU_W, MCU_L, MCU_T)
    mcu = push(mcu, shell, (0, 1, 0))
    window = Pos(0, 0, top_in + 10) * Box(WIN, WIN, 20)
    return dict(outer=outer, shell=shell, screen=screen, ring=ring, mcu=mcu,
                window=window, band=(3.0, 9.0), band_axis="z", vents="floor")


def concept_b():
    """Standing Stone: pebble on its edge, screen faces you, frosted back glows on the wall."""
    tf = Rot(90, 0, 0)       # local +Z (top) -> -Y (front)
    outer, inner, shell = make_body(88, 72, 36, 12, 10, tf, 6)
    bb = outer.bounding_box()
    c = Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, 0)
    outer, inner, shell = c * outer, c * inner, c * shell
    ib = inner.bounding_box()
    zc = (WALL + outer.bounding_box().max.Z) / 2 + 4
    screen = Pos(0, 0, zc) * Box(SCR_W, SCR_T, SCR_D)
    screen = push(screen, shell, (0, -1, 0), clearance=0.5)
    ring = Pos(0, 0, zc) * Rot(90, 0, 0) * (Cylinder(RING_OD / 2, RING_T) - Cylinder(RING_ID / 2, RING_T))
    ring = push(ring, shell, (0, 1, 0))
    mcu = Pos(0, 0, WALL + 0.5 + MCU_T / 2) * Box(MCU_W, MCU_L, MCU_T)
    mcu = push(mcu, shell, (0, 1, 0))
    seam_y = ring.bounding_box().min.Y - 1.0
    sb = screen.bounding_box()
    window = Pos(0, sb.min.Y - 10, zc) * Box(WIN, 20, WIN)
    return dict(outer=outer, shell=shell, screen=screen, ring=ring, mcu=mcu,
                window=window, band=(seam_y, None), band_axis="y", vents="floor")


def concept_c():
    """Tilted Stone: low pebble with its top leaning 14 deg toward you, glow band at the foot."""
    tilt = 14
    FOOT_C = 7
    tf = Rot(tilt, 0, 0)
    outer, inner, shell = make_body(92, 70, 30, 12, 6, tf, FOOT_C)
    bb = outer.bounding_box()
    c = Pos(0, -(bb.min.Y + bb.max.Y) / 2, 0)
    outer, inner, shell = c * outer, c * inner, c * shell
    # Screen sits just under the tilted top: build in the pebble's own frame, then tilt.
    loc_top = 30 - WALL
    probe = Pos(0, 0, 0) * Box(SCR_W, SCR_D, SCR_T)
    screen_local = Pos(0, 0, loc_top - 0.5 - SCR_T / 2) * probe
    # same transform the shell got: rotate, then the same shifts
    z0 = (tf * pebble(92, 70, 30, 12, 6)).bounding_box().min.Z + FOOT_C
    shift = Pos(0, -(bb.min.Y + bb.max.Y) / 2, -z0)
    screen = shift * (tf * screen_local)
    window = shift * (tf * (Pos(0, 0, loc_top + 10) * Box(WIN, WIN, 20)))
    ring = Pos(0, 0, WALL + 0.5 + RING_T / 2) * (Cylinder(RING_OD / 2, RING_T) - Cylinder(RING_ID / 2, RING_T))
    ring = lift(ring, shell, outer)
    rb = ring.bounding_box()
    mcu = Pos(0, 0, rb.max.Z + 1 + MCU_T / 2) * Box(MCU_W, MCU_L, MCU_T)
    mcu = push(mcu, shell, (0, 1, 0))
    return dict(outer=outer, shell=shell, screen=screen, ring=ring, mcu=mcu,
                window=window, band=(max(rb.min.Z - 3, 1.0), rb.max.Z + 3), band_axis="z", vents="floor")


def finish(d):
    """Split the shell into pieces and cut the openings."""
    shell = d["shell"]
    a, b = d["band"]
    if d["band_axis"] == "z":
        band_region = big_box(zmin=a, zmax=b)
        base = shell & big_box(zmax=a)
        top = shell & big_box(zmin=b)
    else:  # frosted back cap behind seam_y
        band_region = big_box(ymin=a)
        base = None
        top = shell & big_box(ymax=a)
    band = shell & band_region

    # Screen window with a clear lens filling it.
    lens = top & d["window"]
    top = top - d["window"]

    # USB-C opening at the back end of the controller (socket assumed on the +Y end).
    mb = d["mcu"].bounding_box()
    usb = Pos((mb.min.X + mb.max.X) / 2, mb.max.Y + 10, (mb.min.Z + mb.max.Z) / 2) * Box(12, 20, 7)
    # Reset pinhole beside it (exact spot set in step 5).
    pin = Pos((mb.min.X + mb.max.X) / 2 + 12, mb.max.Y + 10, (mb.min.Z + mb.max.Z) / 2) * Rot(90, 0, 0) * Cylinder(0.9, 20)
    # Three short vent slots in the floor, inside the ring's hole.
    vents = Compound([Pos(x, 0, 1) * Box(1.6, 12, 4) for x in (-5, 0, 5)])
    pieces = {"top": top, "band": band, "lens": lens}
    if base is not None:
        pieces["base"] = base
    for k in list(pieces):
        if k == "lens":
            continue
        s = pieces[k]
        s = s - usb - pin
        if d["vents"] == "floor":
            s = s - vents
        pieces[k] = s
    return pieces


COLORS = {
    "a": {"top": (0.36, 0.38, 0.37, 1.0), "base": (0.36, 0.38, 0.37, 1.0)},   # slate gray
    "b": {"top": (0.86, 0.80, 0.70, 1.0)},                                     # sand
    "c": {"top": (0.93, 0.92, 0.89, 1.0), "base": (0.93, 0.92, 0.89, 1.0)},   # warm white
}
COMMON = {
    "band": (0.92, 0.95, 1.0, 0.3),    # frosted, see-through
    "lens": (0.85, 0.90, 0.95, 0.3),   # clear window
    "screen": (0.02, 0.02, 0.02, 1.0),
    "ring": (0.10, 0.10, 0.12, 1.0),
    "mcu": (0.10, 0.20, 0.45, 1.0),
}
NAMES = {"a": "River Stone", "b": "Standing Stone", "c": "Tilted Stone"}
NOTES = {
    "a": "Low pebble lying flat. Screen on top under a clear window. A frosted band at the foot "
         "lets the blue glow spill onto the desk. Easy to print; screen is read at an angle from 3 feet.",
    "b": "Pebble standing on its edge. Screen faces you straight on, best for reading from 3 feet. "
         "The back half is frosted, so rain lights up the wall behind it. Needs weight low so it does not tip. "
         "It stands 66 mm tall: it fits the 95 x 75 x 40 mm size only with that box turned on its side. "
         "If 40 mm is meant as the max height, B is 26 mm too tall.",
    "c": "Low pebble with the top leaned 14 degrees toward you. Easier to read than A, still sits like a stone. "
         "Same desk glow as A. Slightly harder to print because the top is tilted.",
}


def check(pieces, parts, outer):
    """Every part inside the outer skin, touching no shell piece and no other part."""
    problems = []
    shell_list = [(k, v) for k, v in pieces.items()]
    names = list(parts)
    for n in names:
        p = parts[n]
        out = vol(p - outer)
        if out > EPS:
            problems.append(f"{n} sticks out of the shell by {out:.1f} mm3")
        for k, s in shell_list:
            v = vol(p & s)
            if v > EPS:
                problems.append(f"{n} hits {k} ({v:.1f} mm3)")
    for i, n in enumerate(names):
        for m in names[i + 1:]:
            v = vol(parts[n] & parts[m])
            if v > EPS:
                problems.append(f"{n} hits {m} ({v:.1f} mm3)")
    return problems


def main():
    concepts = []
    for cid, fn in (("a", concept_a), ("b", concept_b), ("c", concept_c)):
        d = fn()
        pieces = finish(d)
        parts = {"screen": d["screen"], "ring": d["ring"], "mcu": d["mcu"]}
        problems = check(pieces, parts, d["outer"])
        bb = d["outer"].bounding_box()
        size = [round(bb.max.X - bb.min.X, 1), round(bb.max.Y - bb.min.Y, 1), round(bb.max.Z - bb.min.Z, 1)]
        in_limit = sorted(size) <= sorted(LIMIT) and all(s <= l for s, l in zip(sorted(size), sorted(LIMIT)))

        children = []
        label_map = {"top": "shell_top", "base": "shell_base", "band": "glow_band_frosted",
                     "lens": "screen_window_clear", "screen": "screen_1in54", "ring": "led_ring_12",
                     "mcu": "esp32_c3_zero"}
        for k, s in list(pieces.items()) + list(parts.items()):
            if s is None or vol(s) <= EPS:
                continue
            s = Compound(s.solids()) if not hasattr(s, "solids") or len(s.solids()) != 1 else s.solids()[0]
            s.label = label_map[k]
            s.color = Color(*(COLORS[cid].get(k) or COMMON.get(k) or COLORS[cid]["top"]))
            children.append(s)
        asm = Compound(children=children, label=f"concept_{cid}")
        export_step(asm, str(HERE / f"concept_{cid}.step"))
        export_gltf(asm, str(HERE / f"concept_{cid}.glb"), binary=True,
                    linear_deflection=0.1, angular_deflection=0.2)
        concepts.append({
            "id": cid, "name": NAMES[cid], "size_mm": size,
            "note": NOTES[cid] + (" Fit problems: " + "; ".join(problems) if problems else "")
                    + ("" if in_limit else f" Over the {LIMIT} mm size limit."),
            "fits": not problems and in_limit,
        })
        print(cid, NAMES[cid], size, "fits" if not problems else problems, "in size limit" if in_limit else "OVER size limit")

    form = {
        "concepts": concepts,
        "chosen": "c",
        "assumed": ("Part thicknesses are not known yet. Blocks use assumed thickness: screen "
                    f"{SCR_T} mm, LED ring {RING_T} mm, controller {MCU_T} mm. Screen window is an "
                    f"assumed {WIN} mm square, centered. USB-C socket assumed on the controller's short end."),
    }
    (HERE / "form.json").write_text(json.dumps(form, indent=2))


if __name__ == "__main__":
    main()
