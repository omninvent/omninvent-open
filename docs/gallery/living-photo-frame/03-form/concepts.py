"""Living Photo Frame - three upright form concepts (step 3 sketch models).

World axes: X = width (left/right), Y = depth (front edge at y=0, back is +Y), Z = up.
Each frame body is drawn in its own "face" coordinates and then leaned back:
  x = across the face, s = up the face, n = out of the face (front face n=0, back is negative n).
All sizes in mm. Parts are placed as simple blocks at their real size.
Where a real size is unknown (board thickness, sensor lens size) an ALLOWANCE
block is used. Step 5 will replace these with measured sizes.

Run:  python concepts.py   -> writes concept_a/b/c .step and .glb next to this file.
"""
import json
import math
from pathlib import Path
from build123d import (Box, Cylinder, Polygon, Rectangle, Location, Plane, Axis,
                       Compound, Color, extrude, fillet, export_step, export_gltf)

OUT = Path(__file__).resolve().parent

# ---------------- real part sizes (from 02-plan/plan.json) ----------------
BOARD_W, BOARD_H = 76.54, 74.66      # Waveshare ESP32-S3-LCD-4 (no-touch), listing
SCREEN_T = 4.0                        # ALLOWANCE: screen glass + panel, real thickness unknown
PCB_T = 8.0                           # ALLOWANCE: board + parts behind the screen, unknown
ACTIVE = 71.0                         # 4-inch square picture is about 71.8 mm a side; window opening
PIR_W, PIR_H = 36.0, 28.0             # DFRobot Gravity PIR board, listing
PIR_DOME_R = 10.0                     # ALLOWANCE: lens dome size unknown
PIR_DOME_T = 10.0                     # ALLOWANCE
PIR_PCB_T = 8.0                       # ALLOWANCE
ACRYLIC_T = 2.0                       # thin clear front window
WALL = 2.5                            # back and side wall
FRONT = 3.0                           # front wall (holds the bevel)

# ---------------- colors ----------------
WALNUT = Color(0.36, 0.22, 0.13)
WALNUT_BACK = Color(0.27, 0.16, 0.10)
ESPRESSO = Color(0.22, 0.13, 0.08)
ESPRESSO_BASE = Color(0.15, 0.09, 0.06)
DARK_OAK = Color(0.30, 0.19, 0.11)
DARK_OAK_BACK = Color(0.20, 0.13, 0.08)
CREAM = Color(0.93, 0.90, 0.82)
CLEAR = Color(0.85, 0.90, 0.95, 0.3)
BLACK = Color(0.02, 0.02, 0.02)
PCB_GREEN = Color(0.10, 0.35, 0.15)
PIR_WHITE = Color(0.95, 0.95, 0.92)
PIR_BLUE = Color(0.15, 0.25, 0.55)
BRASS = Color(0.72, 0.56, 0.30)


def box(x0, x1, y0, y1, z0, z1):
    return Box(x1 - x0, y1 - y0, z1 - z0).moved(
        Location(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def cyl_y(x, z, r, y0, y1):
    c = Cylinder(r, y1 - y0).rotate(Axis.X, 90)
    return c.moved(Location((x, (y0 + y1) / 2, z)))


def cyl_z(x, y, r, z0, z1):
    return Cylinder(r, z1 - z0).moved(Location((x, y, (z0 + z1) / 2)))


def try_fillet(part, r):
    try:
        return fillet(part.edges(), r)
    except Exception:
        return part


def named(shape, label, color):
    shape.label = label
    shape.color = color
    return shape


class Face:
    """Leaned-back frame coordinates. origin = front bottom edge (world)."""

    def __init__(self, lean_deg, origin=(0, 0, 0)):
        a = math.radians(lean_deg)
        self.a = a
        self.o = origin
        self.loc = Location(Plane(origin=origin, x_dir=(1, 0, 0),
                                  z_dir=(0, -math.cos(a), math.sin(a))))

    def box(self, x0, x1, s0, s1, n0, n1):
        return box(x0, x1, s0, s1, n0, n1).moved(self.loc)

    def cyl(self, x, s, r, n0, n1):
        return cyl_z(x, s, r, n0, n1).moved(self.loc)

    def bevel(self, x, s, size, depth=FRONT):
        """45-degree bevelled opening in the front face (classic frame look)."""
        pl = Plane(origin=(x, s, 0.01), x_dir=(1, 0, 0), z_dir=(0, 0, -1))
        return extrude(pl * Rectangle(size + 2 * depth, size + 2 * depth),
                       amount=depth + 0.02, taper=45).moved(self.loc)

    def world_yz(self, s, n):
        a = self.a
        return (self.o[1] + s * math.sin(a) - n * math.cos(a),
                self.o[2] + s * math.cos(a) + n * math.sin(a))


def frame_body(f, W, Hs, T, floor_z, r=3.0):
    body = try_fillet(box(-W / 2, W / 2, 0, Hs, -T, 0), r).moved(f.loc)
    return body & box(-300, 300, -300, 300, floor_z, 300)


def frame_cavity(f, W, Hs, T, s0=7.0):
    return f.box(-W / 2 + WALL, W / 2 - WALL, s0, Hs - WALL, -T + WALL, -FRONT)


def split_face(f, shell, n_split):
    front = f.box(-400, 400, -400, 400, n_split, 400)
    return shell & front, shell - front


def leg(f, T, x0, x1, s_att, foot_y, toe_h=6.0):
    """Built-in foot: a plate from the back of the frame down to the desk."""
    a = f.a
    y_top, z_top = f.world_yz(s_att, -T + 1.5)
    y_bot = f.o[1] + (T - 1.5) / math.cos(a) + (f.o[2] - f.o[2]) * math.tan(a)
    pts = [(y_bot, f.o[2]), (foot_y, f.o[2]), (foot_y, f.o[2] + toe_h), (y_top, z_top)]
    pl = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(pl * Polygon(*pts, align=None), amount=x1 - x0)


def stack(f, b_s0, n_front, label_board="ESP32-S3 board (allowance block)"):
    """Clear window, screen and board behind the front wall. n_front = back face of whatever is in front."""
    n_a1 = n_front - 0.2
    n_a0 = n_a1 - ACRYLIC_T
    n_s1 = n_a0 - 0.2
    acr = f.box(-40, 40, b_s0 - 1.5, b_s0 + BOARD_H + 1.84, n_a0, n_a1)
    scr = f.box(-BOARD_W / 2, BOARD_W / 2, b_s0, b_s0 + BOARD_H, n_s1 - SCREEN_T, n_s1)
    pcb = f.box(-BOARD_W / 2, BOARD_W / 2, b_s0, b_s0 + BOARD_H,
                n_s1 - SCREEN_T - PCB_T, n_s1 - SCREEN_T)
    return [named(acr, "front window (clear acrylic)", CLEAR),
            named(scr, "4-inch screen", BLACK),
            named(pcb, label_board, PCB_GREEN)], n_s1 - SCREEN_T - PCB_T


def pir(f, x, s, n_front):
    dome = f.cyl(x, s, PIR_DOME_R, n_front - PIR_DOME_T, n_front)
    n_b = n_front - PIR_DOME_T
    pcb = f.box(x - PIR_W / 2, x + PIR_W / 2, s - PIR_H / 2, s + PIR_H / 2, n_b - PIR_PCB_T, n_b)
    return [named(dome, "motion sensor lens", PIR_WHITE),
            named(pcb, "motion sensor board", PIR_BLUE)]


def back_openings(f, T, usb_x, usb_s, vent_s, vent_x=(-25, 15), n_vents=4):
    cuts = [f.box(usb_x - 6, usb_x + 6, usb_s - 3.5, usb_s + 3.5, -T - 1, -T + WALL + 0.5)]  # USB-C
    for i in range(n_vents):
        s = vent_s + i * 6
        cuts.append(f.box(vent_x[0], vent_x[1], s, s + 2.5, -T - 1, -T + WALL + 0.5))
    return cuts


# =====================================================================
# A - "Classic Easel": walnut frame, 12-degree lean, wide bevelled border,
#     sensor eye centered in the bottom border, one easel leg on the back.
# =====================================================================
def concept_a():
    LEAN, W, Hs, T = 12, 124.0, 128.0, 21.5
    f = Face(LEAN)
    b_s0 = 40.0
    sc = b_s0 + BOARD_H / 2
    pir_s = 22.0
    shell = frame_body(f, W, Hs, T, 0.0) + leg(f, T, -12, 12, 62, 47.0)
    cuts = [frame_cavity(f, W, Hs, T),
            f.box(-ACTIVE / 2, ACTIVE / 2, sc - ACTIVE / 2, sc + ACTIVE / 2, -FRONT - 0.01, 1),
            f.bevel(0, sc, ACTIVE),
            f.cyl(0, pir_s, PIR_DOME_R + 0.5, -FRONT - 0.01, 1),
            f.cyl(40, Hs - 8, 3.5, -T - 1, -T + WALL + 0.5)]          # setup button hole (back)
    cuts += back_openings(f, T, usb_x=30, usb_s=18, vent_s=55)
    for c in cuts:
        shell = shell - c
    front, back = split_face(f, shell, -11.0)
    parts = [named(front, "front frame (walnut-look)", WALNUT),
             named(back, "back cover with easel leg", WALNUT_BACK)]
    st, _ = stack(f, b_s0, -FRONT)
    parts += st
    parts += pir(f, 0, pir_s, -0.5)
    parts.append(named(f.cyl(40, Hs - 8, 3.0, -T - 1.5, -T + 4), "setup button cap", BRASS))
    return parts, "Classic Easel"


# =====================================================================
# B - "Mantel Plinth": a slimmer frame leaning 8 degrees, set on a wide
#     solid base. The sensor eye looks out of the base front.
# =====================================================================
def concept_b():
    PW, PD, PH = 140.0, 46.0, 34.0
    LEAN, W, Hs, T = 8, 100.0, 94.0, 21.0
    f = Face(LEAN, origin=(0, 8.0, PH))
    b_s0 = 10.0
    sc = b_s0 + BOARD_H / 2
    # frame
    shell = frame_body(f, W, Hs, T, PH, r=2.5)
    cuts = [frame_cavity(f, W, Hs, T, s0=6.0),
            f.box(-ACTIVE / 2, ACTIVE / 2, sc - ACTIVE / 2, sc + ACTIVE / 2, -FRONT - 0.01, 1),
            f.bevel(0, sc, ACTIVE)]
    for i in range(3):                                               # vents, back of frame
        s = 40 + i * 6
        cuts.append(f.box(-25, 25, s, s + 2.5, -T - 1, -T + WALL + 0.5))
    for c in cuts:
        shell = shell - c
    ffront, fback = split_face(f, shell, -11.0)
    # plinth (the built-in foot)
    base = try_fillet(box(-PW / 2, PW / 2, 0, PD, 0, PH), 4.0)
    pir_z = PH / 2
    bcuts = [box(-PW / 2 + WALL, PW / 2 - WALL, WALL, PD - WALL, WALL, PH - WALL),
             cyl_y(0, pir_z, PIR_DOME_R + 0.5, -1, WALL + 0.01),     # sensor eye (front)
             box(30, 42, PD - WALL - 0.5, PD + 1, 9, 15.5),          # USB-C opening (back)
             cyl_z(56, 24, 3.5, PH - WALL - 0.5, PH + 1),            # setup button hole (top)
             box(-12, 12, 12, 26, PH - WALL - 0.5, PH + 0.01)]       # wire pass-through into frame
    for i in range(6):                                               # decorative grooves, front
        x = 18 + i * 6
        bcuts.append(box(x, x + 2.0, -1, 1.0, 8, PH - 8))
        bcuts.append(box(-x - 2.0, -x, -1, 1.0, 8, PH - 8))
    for c in bcuts:
        base = base - c
    base_top = base & box(-300, 300, -300, 300, 4.0, 300)
    base_plate = base - box(-300, 300, -300, 300, 4.0, 300)
    parts = [named(ffront, "front frame (espresso-look)", ESPRESSO),
             named(fback, "frame back cover", ESPRESSO),
             named(base_top, "base (built-in foot)", ESPRESSO_BASE),
             named(base_plate, "base bottom plate", ESPRESSO_BASE)]
    st, _ = stack(f, b_s0, -FRONT)
    parts += st
    dome = cyl_y(0, pir_z, PIR_DOME_R, 0.5, 0.5 + PIR_DOME_T)
    ppcb = box(-PIR_W / 2, PIR_W / 2, 0.5 + PIR_DOME_T, 0.5 + PIR_DOME_T + PIR_PCB_T,
               pir_z - PIR_H / 2, pir_z + PIR_H / 2)
    parts += [named(dome, "motion sensor lens", PIR_WHITE),
              named(ppcb, "motion sensor board", PIR_BLUE),
              named(cyl_z(56, 24, 3.0, PH - 6, PH + 1.5), "setup button cap", BRASS)]
    return parts, "Mantel Plinth"


# =====================================================================
# C - "Gallery Mat": wide dark-oak frame, 10-degree lean, a cream photo
#     mat recessed inside it. Sensor eye sits in the mat under the picture.
#     Two side legs on the back.
# =====================================================================
def concept_c():
    LEAN, W, Hs, T = 10, 140.0, 130.0, 23.0
    f = Face(LEAN)
    b_s0 = 41.0
    sc = b_s0 + BOARD_H / 2
    pir_s = 25.0
    BORDER = 14.0
    MAT_T = 1.9
    shell = (frame_body(f, W, Hs, T, 0.0)
             + leg(f, T, -W / 2 + 6, -W / 2 + 14, 66, 47.0)
             + leg(f, T, W / 2 - 14, W / 2 - 6, 66, 47.0))
    cuts = [frame_cavity(f, W, Hs, T),
            f.box(-W / 2 + BORDER, W / 2 - BORDER, BORDER, Hs - BORDER, -FRONT - 0.01, 1),
            f.cyl(-50, Hs - 8, 3.5, -T - 1, -T + WALL + 0.5)]       # setup button hole (back)
    # bevel on the big mat opening
    pl = Plane(origin=(0, Hs / 2, 0.01), x_dir=(1, 0, 0), z_dir=(0, 0, -1))
    cuts.append(extrude(pl * Rectangle(W - 2 * BORDER + 4, Hs - 2 * BORDER + 4),
                        amount=2.02, taper=45).moved(f.loc))
    cuts += back_openings(f, T, usb_x=-30, usb_s=18, vent_s=55, vent_x=(-20, 30))
    for c in cuts:
        shell = shell - c
    front, back = split_face(f, shell, -12.0)
    mat = f.box(-W / 2 + WALL + 1, W / 2 - WALL - 1, 8, Hs - WALL - 1, -FRONT - MAT_T - 0.1, -FRONT - 0.1)
    mat = mat - f.box(-ACTIVE / 2, ACTIVE / 2, sc - ACTIVE / 2, sc + ACTIVE / 2, -10, 1)
    mat = mat - f.cyl(0, pir_s, PIR_DOME_R + 0.5, -10, 1)
    parts = [named(front, "front frame (dark oak-look)", DARK_OAK),
             named(back, "back cover with two legs", DARK_OAK_BACK),
             named(mat, "photo mat (cream)", CREAM)]
    st, _ = stack(f, b_s0, -FRONT - MAT_T - 0.1)
    parts += st
    parts += pir(f, 0, pir_s, -2.0)
    parts.append(named(f.cyl(-50, Hs - 8, 3.0, -T - 1.5, -T + 4), "setup button cap", BRASS))
    return parts, "Gallery Mat"


def main():
    out = {}
    for cid, fn in (("a", concept_a), ("b", concept_b), ("c", concept_c)):
        parts, name = fn()
        asm = Compound(children=parts)
        asm.label = f"concept_{cid}"
        export_step(asm, str(OUT / f"concept_{cid}.step"))
        export_gltf(asm, str(OUT / f"concept_{cid}.glb"), binary=True)
        bb = asm.bounding_box()
        out[cid] = {"name": name, "size_mm": [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)],
                    "min": [round(v, 1) for v in tuple(bb.min)]}
        print(cid, out[cid])
    (OUT / "_sizes.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
