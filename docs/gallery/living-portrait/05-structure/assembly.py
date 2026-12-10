"""Living Portrait - step 5 structure (direction A, Classic Gilt).

Run:  python assembly.py   -> assembly.step, assembly.glb, print_*.stl, _build_info.json

Axes (frame hanging on the wall):
  X = width  (0..240, left to right as you face the front)
  Y = depth  (0 = wall, grows toward the viewer, max 50)
  Z = height (0 = bottom edge, 300 = top edge)
"u" in a rail profile = distance in from the outer edge of the frame.

Stack, front to back:
  gold slip (y 36..46)  ->  mat (34.4..36)  ->  screen board (19..34)
  ->  back tray (panel 1.5..4.5, rim up to 34.3), screwed into the frame with 4 ears.
Every printed piece must fit the slicer's plate: about 190 mm is the most it accepts
(checked: a 190 mm square slices, a 195 mm square does not). So:
  frame  -> 4 pieces glued at z = 150 and x = 84 (seams in solid blocks)
  slip   -> 2 halves glued at z = 150
  mat    -> 4 strips cut along the window lines, glued flat into one mat
  tray   -> 2 halves meeting on a sloped seam, each screwed down with 2 ears
"""
import json
from pathlib import Path

from build123d import (
    Align, Axis, Box, Color, Compound, Cone, Cylinder, Kind, Plane, Polyline, Pos,
    Rectangle, Rot, Vector, chamfer, export_gltf, export_step, export_stl, extrude,
    fillet, make_face, offset,
)

HERE = Path(__file__).resolve().parent
MIN = (Align.CENTER, Align.CENTER, Align.MIN)

FRAME_W, FRAME_H = 240.0, 300.0
SEAM_Z = 150.0
SEAM_X = 84.0                   # second frame seam, in the top and bottom rails (clear of sensor, keyhole, notch)
REB = 33.0                      # rebate (opening at the back) starts 33 mm in from the outer edge

# ---- bought parts (02-plan/plan.json); thicknesses are ASSUMED envelopes, see structure.json
BOARD_W, BOARD_H, BOARD_T = 97.0, 164.0, 15.0     # screen_board upright; thickness not published
ACTIVE_W, ACTIVE_H = 85.9, 154.2                  # 7" 800x480 active area, assumed centred
TOF_X, TOF_Z, SENS_T = 22.0, 20.0, 6.0            # distance_sensor 22 x 20 (library), 6 thick assumed
LUX_X, LUX_Z = 22.0, 30.0                         # light_sensor 30 x 22 (listing), long side vertical
HUB = (32.0, 10.0, 22.0)                          # i2c_hub size unknown -> placeholder envelope

# ---- profiles (u, y). Body = walnut moulding; slip = gilded inner edge (separate print)
BODY_PTS = [(0, 1.5), (0, 30), (3, 34), (3, 38), (8, 47), (14, 50), (20, 49), (26, 44),
            (32, 42), (34.5, 42.2), (33, 39.6), (33, 1.5)]
BODY_R = [0.6, 3, 1.2, 1.5, 4, 5, 6, 0, 3, 0.3, 0, 0]
SLIP_PTS = [(33.25, 36), (33.25, 39.53), (34.73, 42.1), (36.5, 43), (40, 46), (46, 42), (46, 36)]
SLIP_R = [0, 0, 0.3, 2, 2, 1.2, 0]
TAN60 = 1.7320508
# hollow inside the rail: open at the back, 60-degree roof so it prints without supports
CAV_PTS = [(2.5, -1), (2.5, 18), (12.75, 18 + 10.25 * TAN60), (23, 18), (23, -1)]

COL = {
    "walnut": (0.23, 0.14, 0.08), "gold": (0.76, 0.60, 0.30), "ivory": (0.93, 0.90, 0.82),
    "black": (0.08, 0.08, 0.08), "screen": (0.02, 0.02, 0.03), "pcb": (0.10, 0.25, 0.55),
    "felt": (0.12, 0.12, 0.12),
}


# ---------------- helpers ----------------
def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=Align.MIN)


def ycyl(x, y0, z, r, h):
    return Pos(x, y0, z) * Rot(-90, 0, 0) * Cylinder(r, h, align=MIN)


def ycone(x, y0, z, r0, r1, h):
    return Pos(x, y0, z) * Rot(-90, 0, 0) * Cone(r0, r1, h, align=MIN)


def gable_z(x0, x1, y0, y1, z0, z1):
    """Channel running along Z: straight walls y0..y1, then a 60-degree roof (prints unsupported)."""
    xc, h = (x0 + x1) / 2, (x1 - x0) / 2 * TAN60
    f = make_face(Polyline((x0, y0), (x1, y0), (x1, y1), (xc, y1 + h), (x0, y1), close=True))
    return Pos(0, 0, z0) * extrude(f, z1 - z0)


def gable_x(z0, z1, y0, y1, x0, x1):
    """Channel running along X, same roof rule."""
    zc, h = (z0 + z1) / 2, (z1 - z0) / 2 * TAN60
    f = make_face(Polyline((-z0, y0), (-z1, y0), (-z1, y1), (-zc, y1 + h), (-z0, y1), close=True))
    return Pos(x0, 0, 0) * Rot(0, 90, 0) * extrude(f, x1 - x0)


def countersink(x, z, depth):
    """M3 flat-head seat opening at the back face (y = 1.5)."""
    return ycone(x, 1.4, z, 3.3, 1.7, 1.6) + ycyl(x, 0, z, 1.7, depth + 2)


def rounded_profile(points, radii):
    face = make_face(Polyline(*points, close=True))
    for (pt, r) in zip(points, radii):
        if r <= 0:
            continue
        v = min(face.vertices(), key=lambda q: (Vector(q) - Vector(pt[0], pt[1], 0)).length)
        face = fillet(v, r)
    return face


def _rail(face2d, length):
    plane = Plane(origin=(0, 0, 0), x_dir=(0, 0, 1), z_dir=(-1, 0, 0))
    bar = extrude(face2d.moved(plane.location), -length)
    d = 60.0
    trap = Pos(0, -5, 0) * extrude(make_face(Polyline((0, 0, 0), (length, 0, 0), (length - d, 0, d),
                                                      (d, 0, d), close=True)), 70, dir=(0, 1, 0))
    return bar & trap


def sweep_ring(face2d):
    rails = [
        _rail(face2d, FRAME_W),
        Pos(FRAME_W, 0, FRAME_H) * Rot(0, 180, 0) * _rail(face2d, FRAME_W),
        Pos(0, 0, FRAME_H) * Rot(0, 90, 0) * _rail(face2d, FRAME_H),
        Pos(FRAME_W, 0, 0) * Rot(0, -90, 0) * _rail(face2d, FRAME_H),
    ]
    ring = rails[0]
    for r in rails[1:]:
        ring = ring + r
    return ring


def one(shape, name):
    s = shape.solids()
    assert len(s) == 1, f"{name}: {len(s)} solids"
    return s[0]


# ---------------- positions shared by several parts ----------------
CX, CZ = FRAME_W / 2, FRAME_H / 2
TOF = dict(x0=109.0, x1=131.0, z0=11.0, z1=31.0, ceil=39.6, eye=(120.0, 21.0))
LUX = dict(x0=7.3, x1=29.3, z0=45.0, z1=75.0, ceil=40.3, eye=(18.3, 60.0))
EAR_X = (40.0, 200.0)           # tray ears, in the bottom and top rails (keeps each tray half 173.4 wide)
EAR_SCREW_U = 29.0              # tray ear screw, measured in from the outer edge
KEY = (120.0, 276.0)            # keyhole entry centre (x, z)
POWER_X = (56.0, 64.0)          # power cable notch, bottom rail


def build_body():
    outer = sweep_ring(rounded_profile(BODY_PTS, BODY_R))
    cav = sweep_ring(make_face(Polyline(*CAV_PTS, close=True)))
    solid_blocks = [
        box(-1, REB, -2, 60, -1, REB), box(FRAME_W - REB, 241, -2, 60, -1, REB),            # corners
        box(-1, REB, -2, 60, FRAME_H - REB, 301), box(FRAME_W - REB, 241, -2, 60, FRAME_H - REB, 301),
        box(-1, REB, -2, 60, SEAM_Z - 10, SEAM_Z + 10),                                    # seam glue faces
        box(FRAME_W - REB, 241, -2, 60, SEAM_Z - 10, SEAM_Z + 10),
        box(SEAM_X - 10, SEAM_X + 10, -2, 60, -1, REB),                                    # x-seam glue faces
        box(SEAM_X - 10, SEAM_X + 10, -2, 60, FRAME_H - REB, 301),
        box(104, 136, -2, 60, FRAME_H - REB, 301),                                          # keyhole block
        box(95, 145, -2, 60, -1, REB),                                                      # distance sensor block
        box(-1, REB, -2, 60, 38, 90),                                                       # light sensor block
    ]
    for b in solid_blocks:
        cav = cav - b
    body = outer - cav

    cuts = []
    # distance sensor: straight pocket from the back, eye cone + 7 mm hole to the front
    t = TOF
    cuts.append(box(t["x0"] - 0.3, t["x1"] + 0.3, -1, t["ceil"], t["z0"] - 0.3, t["z1"] + 0.3))
    cuts.append(ycone(t["eye"][0], t["ceil"] - 0.1, t["eye"][1], 5.0, 3.5, 6.5))
    cuts.append(ycyl(t["eye"][0], t["ceil"] + 6.3, t["eye"][1], 3.5, 12))
    cuts.append(box(t["x1"] + 0.3, 140.3, -1, 5.6, 11.7, 22.3))                   # holder ear recess
    cuts.append(ycyl(136.0, 5.5, 17.0, 2.0, 6.1))                                 # heat-set insert hole
    cuts.append(gable_z(124, 134, -1, 9, 23, REB + 1))                            # cable notch into tray
    # light sensor: same idea in the left rail, 3 mm hole
    s = LUX
    cuts.append(box(s["x0"] - 0.3, s["x1"] + 0.3, -1, s["ceil"], s["z0"] - 0.3, s["z1"] + 0.3))
    cuts.append(ycone(s["eye"][0], s["ceil"] - 0.1, s["eye"][1], 4.0, 1.5, 6.8))
    cuts.append(ycyl(s["eye"][0], s["ceil"] + 6.6, s["eye"][1], 1.5, 12))
    cuts.append(box(12.0, 24.6, -1, 5.6, s["z1"] + 0.3, 84.3))                    # holder ear recess
    cuts.append(ycyl(18.3, 5.5, 80.0, 2.0, 6.1))
    cuts.append(gable_x(55, 65, -1, 9, 29, REB + 1))                              # cable notch into tray
    # power cable: notch along the back of the bottom rail, out through the bottom edge
    cuts.append(gable_z(POWER_X[0], POWER_X[1], -1, 6, -1, REB + 1))
    # tray ears: shallow recesses on the back + heat-set insert holes
    for x in EAR_X:
        for (za, zb, zs) in ((24.7, REB + 1, EAR_SCREW_U), (FRAME_H - REB - 1, FRAME_H - 24.7, FRAME_H - EAR_SCREW_U)):
            cuts.append(box(x - 6.3, x + 6.3, -1, 5.6, za, zb))
            cuts.append(ycyl(x, 5.5, zs, 2.0, 6.1))
    # keyhole for one wall screw: 9 mm entry, 4.5 mm slot going up, chamber behind with 60-degree roof
    kx, kz = KEY
    cuts.append(ycyl(kx, -1, kz, 4.5, 5.6))
    cuts.append(box(kx - 2.25, kx + 2.25, -1, 4.6, kz, kz + 10))
    cuts.append(gable_z(kx - 4.75, kx + 4.75, 4.5, 8.0, kz - 5, kz + 15))
    for c in cuts:
        body = body - c

    quarters = {
        "print_frame_bottom_short": box(-5, SEAM_X, -5, 60, -5, SEAM_Z),
        "print_frame_bottom_long": box(SEAM_X, 245, -5, 60, -5, SEAM_Z),
        "print_frame_top_short": box(-5, SEAM_X, -5, 60, SEAM_Z, 305),
        "print_frame_top_long": box(SEAM_X, 245, -5, 60, SEAM_Z, 305),
    }
    return {n: one(body & b, n) for n, b in quarters.items()}


def build_slip():
    ring = sweep_ring(rounded_profile(SLIP_PTS, SLIP_R))
    return {"print_slip_bottom": one(ring & box(-5, 245, 30, 50, -5, SEAM_Z), "slip bottom"),
            "print_slip_top": one(ring & box(-5, 245, 30, 50, SEAM_Z, 305), "slip top")}


WIN = (CX - (ACTIVE_W - 1.0) / 2, CX + (ACTIVE_W - 1.0) / 2, CZ - (ACTIVE_H - 1.5) / 2, CZ + (ACTIVE_H - 1.5) / 2)


def build_mat():
    """Square-cornered window (like a hand-cut mat), then cut into 4 strips along the window lines."""
    g = REB + 0.3
    wx0, wx1, wz0, wz1 = WIN
    mat = box(g, FRAME_W - g, 34.4, 36.0, g, FRAME_H - g) - box(wx0, wx1, 34.0, 36.5, wz0, wz1)
    fe = [e for e in mat.edges() if abs(e.center().Y - 36.0) < 0.01
          and wx0 - 0.01 <= e.center().X <= wx1 + 0.01 and wz0 - 0.01 <= e.center().Z <= wz1 + 0.01]
    mat = chamfer(fe, 0.8)   # 45-degree bevel on the window edge
    return {
        "print_mat_bottom": one(mat & box(0, 240, 30, 40, 0, wz0), "mat bottom"),
        "print_mat_top": one(mat & box(0, 240, 30, 40, wz1, 300), "mat top"),
        "print_mat_side_1": one(mat & box(0, CX, 30, 40, wz0, wz1), "mat side 1"),
        "print_mat_side_2": one(mat & box(CX, 240, 30, 40, wz0, wz1), "mat side 2"),
    }


BOARD = (CX - BOARD_W / 2, CX + BOARD_W / 2, 34.0 - BOARD_T, 34.0, CZ - BOARD_H / 2, CZ + BOARD_H / 2)


def build_tray():
    g = REB + 0.3
    x0, x1, z0, z1 = g, FRAME_W - g, g, FRAME_H - g
    tray = box(x0, x1, 1.5, 4.5, z0, z1)
    tray = tray + (box(x0, x1, 4.5, 34.3, z0, z1) - box(x0 + 2, x1 - 2, 4, 35, z0 + 2, z1 - 2))
    # 4 ears that sit in the frame's back recesses (bottom and top rails)
    for x in EAR_X:
        tray = tray + box(x - 6, x + 6, 1.5, 5.5, 25.0, z0 + 1)
        tray = tray + box(x - 6, x + 6, 1.5, 5.5, z1 - 1, FRAME_H - 25.0)
    # board corner locators (0.3 mm clearance) and 4 posts for 3 mm foam pads
    bx0, bx1, _, _, bz0, bz1 = BOARD
    c, L = 0.3, 12.0
    for (sx, sz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        xe = bx0 - c if sx < 0 else bx1 + c
        ze = bz0 - c if sz < 0 else bz1 + c
        xa, xb = sorted((xe, xe + sx * 2))
        za, zb = sorted((ze, ze + sz * 2))
        tray = tray + box(xa, xb, 4.5, 30, *sorted((ze + sz * 2, ze - sz * L)))   # leg beside the side edge
        tray = tray + box(*sorted((xe + sx * 2, xe - sx * L)), 4.5, 30, za, zb)   # leg beside the end edge
    for (px, pz) in ((80, 80), (160, 80), (80, 220), (160, 220)):
        tray = tray + ycyl(px, 4.4, pz, 5.0, 17.0 - 4.4)
    # openings: cable windows, vents, setup pinhole, ear screws
    tray = tray - box(54, 66, 1, 14, z0 - 1, z0 + 7)                 # power cable comes in here
    tray = tray - box(122, 136, 4.4, 18, z0 - 1, z0 + 2.5)          # distance sensor cable
    tray = tray - box(x0 - 1, x0 + 2.5, 4.4, 18, 53, 67)            # light sensor cable
    for i in range(6):
        x = CX - 25 + i * 10
        tray = tray - box(x - 1.5, x + 1.5, 1, 5, 200, 225)
    tray = tray - ycyl(CX - 30, 1, CZ - 40, 1.0, 5)                 # setup pinhole (see notes)
    for x in EAR_X:
        for zs in (EAR_SCREW_U, FRAME_H - EAR_SCREW_U):
            tray = tray - countersink(x, zs, 5)
    # split in two on a sloped seam: z = 150 at the back face, rising 1 mm per 2 mm toward the front.
    # The top half then holds the bottom half's seam edge, and neither half needs supports.
    lower = prism_x([(-10, -10), (60, -10), (60, SEAM_Z + 0.5 * 58.5), (-10, SEAM_Z - 0.5 * 11.5)], -5, 245)
    return {"print_back_tray_bottom": one(tray & lower, "tray bottom"),
            "print_back_tray_top": one(tray - lower, "tray top")}


def prism_x(pts_yz, x0, x1):
    """Prism along X from a polygon given as (y, z) points."""
    f = make_face(Polyline(*[(-z, y) for y, z in pts_yz], close=True))
    return Pos(x0, 0, 0) * Rot(0, 90, 0) * extrude(f, x1 - x0)


def build_holder(d, seat_y, ear, ear_screw, slot):
    x0, x1, z0, z1 = d["x0"], d["x1"], d["z0"], d["z1"]
    h = box(x0, x1, 1.5, seat_y, z0, z1)
    h = h - box(x0 + 2.5, x1 - 2.5, 1, seat_y - 2, z0 + 2.5, z1 - 2.5)          # hollow for plug + cable
    h = h - box(x0 + 4, x1 - 4, seat_y - 3, seat_y + 1, z0 + 4.5, z1 - 4.5)      # opening under the board
    h = h - slot                                                                  # cable exit
    h = h + ear
    h = h - countersink(ear_screw[0], ear_screw[1], 4)
    return one(h, "holder")


def build():
    parts = []   # (name, solid, colour)
    parts += [(n, s, "walnut") for n, s in build_body().items()]
    parts += [(n, s, "gold") for n, s in build_slip().items()]
    parts += [(n, s, "ivory") for n, s in build_mat().items()]
    parts.append(("screen_board", box(*BOARD), "screen"))
    t, s = TOF, LUX
    parts.append(("distance_sensor", box(t["x0"], t["x1"], t["ceil"] - 0.2 - SENS_T, t["ceil"] - 0.2, t["z0"], t["z1"]), "pcb"))
    parts.append(("light_sensor", box(s["x0"], s["x1"], s["ceil"] - 0.2 - SENS_T, s["ceil"] - 0.2, s["z0"], s["z1"]), "pcb"))
    tof_seat = t["ceil"] - 0.2 - SENS_T - 0.2
    lux_seat = s["ceil"] - 0.2 - SENS_T - 0.2
    parts.append(("print_holder_distance", build_holder(
        t, tof_seat, box(t["x1"], 140.0, 1.5, 5.5, 12.0, 22.0), (136.0, 17.0),
        box(121, 129, 1, 9, t["z1"] - 3, t["z1"] + 1)), "black"))
    parts.append(("print_holder_light", build_holder(
        s, lux_seat, box(12.3, 24.3, 1.5, 5.5, s["z1"], 84.0), (18.3, 80.0),
        box(s["x1"] - 3, s["x1"] + 1, 1, 9, 56, 64)), "black"))
    parts.append(("i2c_hub", box(CX - HUB[0] / 2, CX + HUB[0] / 2, 4.7, 4.7 + HUB[1], 40.0, 40.0 + HUB[2]), "pcb"))
    parts += [(n, s, "walnut") for n, s in build_tray().items()]
    for tag, (x, z) in {"bl": (16.5, 16.5), "br": (223.5, 16.5), "tl": (16.5, 283.5), "tr": (223.5, 283.5)}.items():
        parts.append((f"felt_bumper_{tag}", ycyl(x, 0.0, z, 5.0, 1.45), "felt"))
    return parts


# how each printed part lies on the bed: rotation applied to assembly coordinates
BACK_DOWN = Rot(90, 0, 0)     # (x, y, z) -> (x, -z, y): back face (small y) on the bed
FRONT_DOWN = Rot(-90, 0, 0)   # (x, y, z) -> (x, z, -y): front face (large y) on the bed
PRINT_POSE = {
    **{f"print_frame_{a}_{b}": BACK_DOWN for a in ("bottom", "top") for b in ("short", "long")},
    "print_slip_bottom": BACK_DOWN, "print_slip_top": BACK_DOWN,
    **{f"print_mat_{p}": BACK_DOWN for p in ("bottom", "top", "side_1", "side_2")},
    "print_back_tray_bottom": BACK_DOWN, "print_back_tray_top": BACK_DOWN,
    "print_holder_distance": FRONT_DOWN, "print_holder_light": FRONT_DOWN,
}


def to_bed(solid, pose):
    s = pose * solid
    bb = s.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * s


def test_fit():
    """15-minute coupon: insert holes, sensor pockets, board corner, ear countersink."""
    p = box(0, 78, 0, 46, 0, 3)
    p = p - box(5, 27.6, 5, 25.6, -1, 5)                  # distance sensor pocket 22.6 x 20.6
    p = p - box(33, 55.6, 5, 35.6, -1, 5)                 # light sensor pocket 22.6 x 30.6
    for x in (64, 72):                                    # two insert bosses, 4.0 mm holes, 6 deep
        p = p + Pos(x, 10, 3) * Cylinder(4, 7, align=MIN)
        p = p - Pos(x, 10, 3.9) * Cylinder(2.0, 7, align=MIN)
    p = p - Pos(68, 24, -1) * Cylinder(1.7, 6, align=MIN)  # countersunk M3 (wide end on top)
    p = p - Pos(68, 24, 1.4) * Cone(1.7, 3.3, 1.6, align=MIN)
    p = p + box(60, 76, 32, 34, 3, 10) + box(60, 62, 32, 44, 3, 10)   # board corner locator
    return one(p, "test fit")


if __name__ == "__main__":
    parts = build()
    solids = []
    for name, s, col in parts:
        s.label = name
        s.color = Color(*COL[col])
        solids.append(s)
    asm = Compound(children=solids, label="living_portrait")
    export_step(asm, HERE / "assembly.step")
    export_gltf(asm, HERE / "assembly.glb", binary=True, linear_deflection=0.05, angular_deflection=0.2)
    info = {"parts": {}}
    for name, s, col in parts:
        bb = s.bounding_box()
        info["parts"][name] = dict(volume_cm3=round(s.volume / 1000, 2),
                                   bbox=[round(v, 2) for v in (bb.min.X, bb.min.Y, bb.min.Z, bb.max.X, bb.max.Y, bb.max.Z)])
        if name in PRINT_POSE:
            bed = to_bed(s, PRINT_POSE[name])
            export_stl(bed, str(HERE / f"{name}.stl"))
    export_stl(test_fit(), str(HERE / "print_test_fit.stl"))
    bb = asm.bounding_box()
    info["size_mm"] = [round(bb.size.X, 2), round(bb.size.Y, 2), round(bb.size.Z, 2)]
    (HERE / "_build_info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info["size_mm"]))
