"""Step 5 - printable shell for the Pebble Weather Clock (shape C, "Tilted Stone").

Pieces (all 3D printed):
  print_base     translucent lower cup: floor, LED ring seat, 4 screw bosses, locating rim
  print_top      tilted pebble top with screen window, screen pocket, USB-C hole, 4 bosses
  print_bracket  bar that holds the screen in its pocket, with a pocket for the controller

Bought parts use their ids from 02-plan/plan.json. Their outline sizes come from the plan;
thicknesses are ASSUMED (no source gives them), same values as step 3.

Run:  python 05-structure/assembly.py
Writes assembly.step, assembly.glb, print_*.stl, structure.json next to this file.
"""
import json
from pathlib import Path

from build123d import (Box, Color, Compound, Cylinder, Ellipse, GeomType, Pos, Rot,
                       export_gltf, export_step, export_stl, extrude, fillet)

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE.parent / "02-plan" / "plan.json").read_text())
DIMS = {p["id"]: p["dims_mm"] for p in PLAN["parts"]}

# ---- bought parts -------------------------------------------------------------
SCR_W, SCR_D = DIMS["lcd_154_st7789"][:2]      # 50 x 35 (plan, listing)
RING_OD = DIMS["ws2812_ring12"][0]             # 47 (plan, listing)
RING_ID = 26.0                                 # plan dims_note
MCU_L, MCU_W = DIMS["esp32_c3_zero"][:2]       # 23.5 x 18 (plan, listing)
SCR_T, RING_T, MCU_T = 7.0, 4.0, 7.0           # ASSUMED thickness envelopes
WIN = 30.0                                     # window; visible area is 27.72 mm (library note)

# ---- shell --------------------------------------------------------------------
L, W, H, RT, RB = 92.0, 70.0, 30.0, 12.0, 6.0  # pebble from step 3, concept C
TILT, FOOT_C = 14.0, 7.0
WALL = 2.0
GAP = 0.3          # clearance between parts that fit together
B_SEAM = 12.0      # base / top seam height (world z)
EPS = 1e-3


def pebble(l, w, h, rt, rb):
    s = extrude(Ellipse(l / 2, w / 2), h)
    rims = [e for e in s.edges() if e.geom_type == GeomType.ELLIPSE]
    s = fillet([max(rims, key=lambda e: e.center().Z)], rt)
    rims = [e for e in s.edges() if e.geom_type == GeomType.ELLIPSE]
    return fillet([min(rims, key=lambda e: e.center().Z)], rb)


def slab(z0, z1):
    return Pos(0, 0, (z0 + z1) / 2) * Box(400, 400, z1 - z0)


def vol(s):
    return 0.0 if s is None else sum(x.volume for x in s.solids())


def one(s):
    sol = s.solids()
    sol = sorted(sol, key=lambda x: -x.volume)
    assert sol, "empty"
    if len(sol) > 1:
        print("  note: dropping slivers", [round(x.volume, 3) for x in sol[1:]])
    return sol[0]


tf = Rot(TILT, 0, 0)
_raw = tf * pebble(L, W, H, RT, RB)
_bb = _raw.bounding_box()
Z0 = _bb.min.Z + FOOT_C
SHIFT = Pos(0, -(_bb.min.Y + _bb.max.Y) / 2, -Z0)
T = SHIFT * tf                       # pebble-local frame -> world


def cavity(d):
    """Inside of the shell, shrunk by d mm (roughly an inward offset)."""
    k = WALL + d
    return T * (Pos(0, 0, k) * pebble(L - 2 * k, W - 2 * k, H - 2 * k, RT - k, max(RB - k, 1.0)))


outer = (SHIFT * _raw) & slab(0, 200)
shell = outer - (cavity(0) & slab(WALL, 200))      # walls + 2 mm flat floor

# ---- pebble-local layout of the screen stack (z up = out of the tilted top) ---
ROOF = H - WALL                                    # inner roof, local z 28
scr_z1 = ROOF - GAP
scr_z0 = scr_z1 - SCR_T
screen = T * (Pos(0, 0, (scr_z0 + scr_z1) / 2) * Box(SCR_W, SCR_D, SCR_T))
window = T * (Pos(0, 0, ROOF + 4) * Box(WIN, WIN, 10))

# screen pocket hanging from the roof
fx, fy = SCR_W / 2 + GAP, SCR_D / 2 + GAP
fence = (Pos(0, 0, (ROOF - 6 + ROOF + 0.5) / 2) * (Box(2 * fx + 3.2, 2 * fy + 3.2, 6.5)
                                                    - Box(2 * fx, 2 * fy, 6.5)))
POST_X, POST_R = fx + 1.6 + 2.5, 2.5
plate_z1 = scr_z0 - 0.2
plate_z0 = plate_z1 - 2.0
posts = None
for sx in (-1, 1):
    p = Pos(sx * POST_X, 0, (plate_z1 + ROOF + 0.5) / 2) * Cylinder(POST_R, ROOF + 0.5 - plate_z1)
    p = p - Pos(sx * POST_X, 0, plate_z1 + 4.5) * Cylinder(0.8, 9)      # M2 self-tap pilot
    posts = p if posts is None else posts + p
pocket_local = fence + posts

# bracket: bar across the screen back + tongue carrying the controller
MCU_Y1 = 31.0
MCU_Y0 = MCU_Y1 - MCU_L
mcu_z1 = plate_z0 - GAP
mcu_z0 = mcu_z1 - MCU_T
bar = Pos(0, 0, (plate_z0 + plate_z1) / 2) * Box(2 * (POST_X + 3), 8, 2)
tongue_y0, tongue_y1 = -4.0, 30.5
tongue = Pos(0, (tongue_y0 + tongue_y1) / 2, (plate_z0 + plate_z1) / 2) * Box(23, tongue_y1 - tongue_y0, 2)
wz0 = mcu_z0 + 1.0
walls = None
for sx in (-1, 1):
    w_ = Pos(sx * (MCU_W / 2 + GAP + 0.8), (MCU_Y0 - GAP - 1.6 + tongue_y1) / 2, (wz0 + plate_z0) / 2) * \
        Box(1.6, tongue_y1 - (MCU_Y0 - GAP - 1.6), plate_z0 - wz0)
    walls = w_ if walls is None else walls + w_
walls = walls + Pos(0, MCU_Y0 - GAP - 0.8, (wz0 + plate_z0) / 2) * Box(MCU_W + 2 * GAP + 3.2, 1.6, plate_z0 - wz0)
bracket_local = bar + tongue + walls
for sx in (-1, 1):
    bracket_local = bracket_local - Pos(sx * POST_X, 0, (plate_z0 + plate_z1) / 2) * Cylinder(1.1, 3)
bracket = T * bracket_local

mcu = T * (Pos(0, (MCU_Y0 + MCU_Y1) / 2, (mcu_z0 + mcu_z1) / 2) * Box(MCU_W, MCU_L, MCU_T))
# USB-C opening through the back wall, in line with the controller's USB end (ASSUMED centered)
usb_hole = T * (Pos(0, MCU_Y1 + 6, (mcu_z0 + mcu_z1) / 2) * Box(12.5, 12, 7.5))

# ---- ring in the base, LEDs facing DOWN so the glow goes out through the base ----
RING_Y = -5.0
RING_Z0 = 7.0                     # bottom of the ring envelope (LED faces)
ring = Pos(0, RING_Y, RING_Z0 + RING_T / 2) * (Cylinder(RING_OD / 2, RING_T) - Cylinder(RING_ID / 2, RING_T))
seat = None
import math
for i in range(3):
    a = math.radians(90 + 120 * i)
    cx, cy = 22.5 * math.cos(a), RING_Y + 22.5 * math.sin(a)          # ledge under the ring's outer edge
    st = (Pos(cx, cy, RING_Z0 / 2) * Cylinder(1.2, RING_Z0)) & outer
    a2 = a + math.radians(60)
    px, py = (RING_OD / 2 + GAP + 1.0) * math.cos(a2), RING_Y + (RING_OD / 2 + GAP + 1.0) * math.sin(a2)
    pg = (Pos(px, py, (RING_Z0 + 2.5) / 2) * Cylinder(1.0, RING_Z0 + 2.5)) & outer   # side peg, centers the ring
    seat = st + pg if seat is None else seat + st + pg

# ---- screw bosses (world vertical, screws go in from the bottom) -----------------
BOSSES = [(-33.0, -9.0), (33.0, -9.0), (-33.0, 12.0), (33.0, 12.0)]
BOSS_R = 3.0
base_boss = top_boss = None
head_holes = None
for x, y in BOSSES:
    under = (outer & (Pos(x, y, 20) * Cylinder(2.4, 40))).bounding_box().min.Z
    z_head = under + 3.0                                                     # flat seat for the screw head
    bb_ = (Pos(x, y, B_SEAM / 2) * Cylinder(BOSS_R, B_SEAM)) & outer
    hh = Pos(x, y, (z_head - 5) / 2) * Cylinder(2.2, z_head + 5) + Pos(x, y, B_SEAM / 2) * Cylinder(1.2, B_SEAM + 1)
    tb_ = (Pos(x, y, B_SEAM + 15) * Cylinder(BOSS_R, 30)) & outer
    tb_ = tb_ - Pos(x, y, B_SEAM + 4.5) * Cylinder(0.8, 9)                  # M2 self-tap pilot
    base_boss = bb_ if base_boss is None else base_boss + bb_
    top_boss = tb_ if top_boss is None else top_boss + tb_
    head_holes = hh if head_holes is None else head_holes + hh

# locating rim on the base: sticks up 1.5 mm into the top and keeps the two halves lined up
rim = (((cavity(GAP) - cavity(GAP + 1.2)) & slab(B_SEAM - 2.0, B_SEAM + 1.5))
       + ((cavity(-0.5) - cavity(GAP + 1.2)) & slab(B_SEAM - 2.0, B_SEAM)))     # lower half fuses into the wall

# ---- pieces ----------------------------------------------------------------------
base = one(((shell & slab(0, B_SEAM)) + seat + base_boss + rim) - head_holes)
top = ((shell & slab(B_SEAM, 200)) - window - usb_hole) + (T * pocket_local) + top_boss
for x, y in BOSSES:
    top = top - Pos(x, y, B_SEAM + 4.5) * Cylinder(0.8, 9)
top = one(top - window)
bracket = one(bracket)

PRINTED = {"print_base": base, "print_top": top, "print_bracket": bracket}
BOUGHT = {"lcd_154_st7789": screen, "ws2812_ring12": ring, "esp32_c3_zero": mcu}


def self_check():
    names = list(PRINTED) + list(BOUGHT)
    allp = {**PRINTED, **BOUGHT}
    bad = []
    for i, n in enumerate(names):
        if vol(allp[n] - outer) > 1.0:
            bad.append(f"{n} sticks out by {vol(allp[n] - outer):.1f} mm3")
        for m in names[i + 1:]:
            v = vol(allp[n] & allp[m])
            if v > 0.05:
                bad.append(f"{n} x {m}: {v:.2f} mm3")
    return bad


# print orientation: big flat face down
def on_bed(s):
    z = s.bounding_box().min.Z
    return Pos(0, 0, -z) * s


PRINT_POSE = {
    "print_base": on_bed(base),
    "print_top": on_bed(Rot(180, 0, 0) * (Rot(-TILT, 0, 0) * top)),     # flat top face on the bed
    "print_bracket": on_bed(Rot(180, 0, 0) * bracket_local),           # plate on the bed, walls up
}

COLORS = {
    "print_base": ("glass", (0.90, 0.94, 1.00)),
    "print_top": ("plastic", (0.93, 0.92, 0.89)),
    "print_bracket": ("plastic", (0.20, 0.20, 0.22)),
    "lcd_154_st7789": ("screen", (0.02, 0.02, 0.03)),
    "ws2812_ring12": ("led", (0.25, 0.45, 1.00)),
    "esp32_c3_zero": ("pcb", (0.10, 0.20, 0.45)),
}


def main():
    problems = self_check()
    print("self check:", problems or "no overlaps")
    children = []
    for n, s in {**PRINTED, **BOUGHT}.items():
        s.label = n
        s.color = Color(*COLORS[n][1], 0.6 if n == "print_base" else 1.0)
        children.append(s)
    asm = Compound(children=children, label="pebble_weather_clock")
    export_step(asm, str(HERE / "assembly.step"))
    export_gltf(asm, str(HERE / "assembly.glb"), binary=True, linear_deflection=0.1, angular_deflection=0.2)
    for n, s in PRINT_POSE.items():
        export_stl(s, str(HERE / f"{n}.stl"))
    (HERE / "materials.json").write_text(json.dumps(
        {n: {"kind": k, "color": list(c)} for n, (k, c) in COLORS.items()}, indent=2))

    bb = outer.bounding_box()
    size = [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]
    vols = {n: round(vol(s) / 1000, 1) for n, s in PRINTED.items()}
    structure = {
        "size_mm": size,
        "printed_parts": [
            {"name": "print_top", "material": "PLA or PETG, warm white", "volume_cm3": vols["print_top"],
             "print_pose": "Flat top face down on the bed. The window side faces the bed."},
            {"name": "print_base", "material": "Translucent white PETG or 'natural' PLA, so the blue glow shows",
             "volume_cm3": vols["print_base"],
             "print_pose": "Floor down. The raised back underside needs support underneath."},
            {"name": "print_bracket", "material": "PLA or PETG, any color", "volume_cm3": vols["print_bracket"],
             "print_pose": "Flat plate down, pocket walls up."},
        ],
        "fasteners": [
            {"spec": "M2 x 16 mm pan-head self-tapping screw (closes the shell from the bottom)", "qty": 4},
            {"spec": "M2 x 6 mm pan-head self-tapping screw (holds the screen bracket)", "qty": 2},
            {"spec": "Double-sided foam tape, about 1 mm thick (controller and screen back)", "qty": 1},
        ],
        "clearance_mm": GAP,
        "wall_mm": WALL,
        "assumed": ("Part thicknesses are assumed: screen 7 mm, LED ring 4 mm, controller 7 mm. "
                    "USB-C socket assumed centered on the controller's short end. "
                    "Screen's visible area assumed centered on the module."),
        "self_check": problems,
    }
    (HERE / "structure.json").write_text(json.dumps(structure, indent=2))
    print("size", size, "printed cm3", vols)


if __name__ == "__main__":
    main()
