"""Living Portrait - step 3 form concepts.

Three frame directions built around the real parts from 02-plan/plan.json.
Run:  python concepts.py          -> concept_a/b/c .step and .glb in this folder

Axes (frame hanging on the wall):
  X = width  (0..240, left to right as you face it)
  Y = depth  (0 = wall, grows toward the viewer, max 50)
  Z = height (0 = bottom edge, 300 = top edge)
"""
import json
from pathlib import Path

from build123d import (
    Align, Axis, Box, Color, Compound, Cylinder, Face, Kind, Location, Plane,
    Polyline, Pos, Rectangle, Rot, Transition, Vector, Wire, export_gltf,
    export_step, extrude, fillet, make_face, offset, sweep, Ellipse, chamfer,
)

HERE = Path(__file__).resolve().parent

# ---------------- real parts (02-plan/plan.json) ----------------
FRAME_W, FRAME_H = 240.0, 300.0           # need: 240 wide, 300 tall, 50 deep
BOARD_W, BOARD_H = 97.0, 164.0            # Waveshare ESP32-S3-LCD-7, turned upright
BOARD_T = 15.0  # ASSUMED envelope: maker does not state thickness (unknown)
ACTIVE_W, ACTIVE_H = 85.9, 154.2          # 7" 800x480 active area, typical; assumed centred
TOF = (20.0, 22.0, 6.0)   # VL53L0X board 22x20 (library); 6 mm thick ASSUMED
LUX = (30.0, 22.0, 6.0)   # VEML7700 board 30x22 (listing), long side across; 6 mm thick ASSUMED

# ---------------- shared construction numbers ----------------
BASE_Y = 1.5        # frame back sits 1.5 mm off the wall on felt bumpers
WALL = 2.5          # printed wall thickness of the hollow moulding
PANEL_T = 3.0       # back panel thickness
GAP = 0.5           # parting gap between back panel and frame (hidden, on the back)
MAT_T = 1.6         # printed mat thickness
SCREEN_GAP = 0.4    # screen glass sits this far behind the mat's back face

COL = {
    "walnut": Color(0.23, 0.14, 0.08),
    "gold": Color(0.76, 0.60, 0.30),
    "ivory": Color(0.93, 0.90, 0.82),
    "charcoal": Color(0.17, 0.17, 0.18),
    "brass": Color(0.72, 0.58, 0.34),
    "offwhite": Color(0.95, 0.94, 0.91),
    "antique_gold": Color(0.66, 0.52, 0.27),
    "green_velvet": Color(0.11, 0.22, 0.17),
    "screen": Color(0.02, 0.02, 0.02),
    "pcb": Color(0.10, 0.25, 0.55),
    "felt": Color(0.12, 0.12, 0.12),
    "clear": Color(0.95, 0.95, 0.95, 0.3),
}


# ---------------- helpers ----------------
def rounded_profile(points, radii):
    """Closed 2D polygon (u = inward from outer edge, v = depth Y) with per-corner rounds."""
    face = make_face(Polyline(*points, close=True))
    for (pt, r) in zip(points, radii):
        if r <= 0:
            continue
        v = min(face.vertices(), key=lambda q: (Vector(q) - Vector(pt[0], pt[1], 0)).length)
        face = fillet(v, r)
    return face


def hollow(face, rebate_u):
    """Shell the profile: 2.5 mm walls, open toward the wall so supports come out."""
    inner = offset(face, -WALL, kind=Kind.INTERSECTION)
    slot = Pos((WALL + rebate_u - WALL) / 2, BASE_Y + 4) * Rectangle(rebate_u - 2 * WALL, 12)
    return face - (inner + slot)


def _rail(face2d, length):
    """One straight rail along +X (0..length), profile u -> +Z (inward), v -> +Y, 45-degree mitres."""
    plane = Plane(origin=(0, 0, 0), x_dir=(0, 0, 1), z_dir=(-1, 0, 0))
    bar = extrude(face2d.moved(plane.location), -length)
    d = 60.0
    trap = Pos(0, -5, 0) * extrude(make_face(Polyline((0, 0, 0), (length, 0, 0), (length - d, 0, d), (d, 0, d), close=True)), 70, dir=(0, 1, 0))
    return bar & trap


def sweep_ring(face2d):
    """Four mitred rails around the 240 x 300 outer edge, fused into one ring."""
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


def split_u(face, u0, u1):
    clip = Pos((u0 + u1) / 2, 30) * Rectangle(u1 - u0, 100)
    return face & clip


def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=Align.MIN)


# ---------------- concept definitions ----------------
CONCEPTS = {
    "a": dict(
        name="Classic Gilt",
        # deep old-master moulding: outer bead, raised ridge, cove, gilded sight edge
        pts=[(0, BASE_Y), (0, 30), (3, 34), (3, 38), (8, 47), (14, 50), (20, 49),
             (26, 44), (32, 42), (36, 44), (40, 46), (46, 42), (46, 38), (40, 38), (40, BASE_Y)],
        radii=[0.6, 3, 1.2, 1.5, 4, 5, 6, 0, 3, 2, 2, 1.2, 0.4, 0, 0],
        rebate=40, lip_y=38, depth=50,
        bands=[(0, 4.0, "gold"), (4.0, 33.0, "walnut"), (33.0, 46.0, "gold")],
        mat="ivory", window="rect", back="walnut",
        sensor_u=26.0,
    ),
    "b": dict(
        name="Gallery Shadow Box",
        # flat-faced modern box frame, mat sunk 20 mm deep, thin brass fillet at the sight edge
        pts=[(0, BASE_Y), (0, 46), (24, 46), (24, 28.5), (30, 28.5), (30, 26.0),
             (24, 26.0), (24, BASE_Y)],
        radii=[0.6, 3, 2.5, 0, 0.8, 0.5, 0, 0],
        rebate=24, lip_y=26.0, depth=46,
        bands=[(0, 23.5, "charcoal"), (23.5, 30.0, "brass")],
        mat="offwhite", window="rect", back="charcoal",
        sensor_u=None,  # rail too slim: sensors sit behind the mat
    ),
    "c": dict(
        name="Victorian Oval",
        # wide sloped gilt moulding, dark velvet mat with an oval window
        pts=[(0, BASE_Y), (0, 34), (4, 40), (10, 48), (16, 50), (24, 47),
             (34, 43), (42, 41), (46, 40), (46, 36.5), (40, 36.5), (40, BASE_Y)],
        radii=[0.6, 3, 2, 5, 5, 6, 8, 3, 1.2, 0.4, 0, 0],
        rebate=40, lip_y=36.5, depth=50,
        bands=[(0, 46.0, "antique_gold")],
        mat="green_velvet", window="oval", back="antique_gold",
        sensor_u=25.0,
    ),
}


def build(cid, c):
    parts = []  # (name, solid, color)
    R = c["rebate"]
    prof = hollow(rounded_profile(c["pts"], c["radii"]), R)

    # --- frame ring, one swept solid per paint band (same print, different paint)
    open_w, open_h = FRAME_W - 2 * R, FRAME_H - 2 * R           # rebate opening
    x_open0, z_open0 = R, R
    cuts = []
    # cable exit notches through the bottom rail (back edge, centred) - wall side only
    cuts.append(box(FRAME_W / 2 - 4, FRAME_W / 2 + 4, BASE_Y - 1, BASE_Y + 6, -1, R + 1))
    # sensor windows in the bottom rail, front face
    in_rail = c["sensor_u"] is not None
    cx, cz = FRAME_W / 2, FRAME_H / 2
    # rail mode: sensors in the bottom moulding; mat mode: behind the mat, under the screen
    su = c["sensor_u"] if in_rail else (R + cz - 93) / 2
    tof_x, lux_x = FRAME_W / 2 - 20, FRAME_W / 2 + 22
    eye_cuts = [Pos(tof_x, 40, su) * Rot(90, 0, 0) * Cylinder(3.0, 40),      # 6 mm round eye
                Pos(lux_x, 40, su) * Rot(90, 0, 0) * Cylinder(1.5, 40)]      # 3 mm light pipe hole
    if in_rail:
        cuts += eye_cuts

    # solid blocks inside the hollow: 4 corner blocks (felt bumpers + half-joining screws),
    # 2 side join blocks at mid height, 1 hanger block at top centre.
    blk_t = 10.0
    inner_u = R - WALL
    blocks = []
    for (x0, z0) in [(WALL, WALL), (FRAME_W - inner_u, WALL), (WALL, FRAME_H - inner_u),
                     (FRAME_W - inner_u, FRAME_H - inner_u)]:
        blocks.append(box(x0, x0 + inner_u - WALL, BASE_Y, BASE_Y + blk_t, z0, z0 + inner_u - WALL))
    for x0 in (WALL, FRAME_W - inner_u):
        blocks.append(box(x0, x0 + inner_u - WALL, BASE_Y, BASE_Y + blk_t, FRAME_H / 2 - 12, FRAME_H / 2 + 12))
    blocks.append(box(FRAME_W / 2 - 14, FRAME_W / 2 + 14, BASE_Y, BASE_Y + blk_t,
                      FRAME_H - inner_u, FRAME_H - WALL))
    keyhole = (Pos(FRAME_W / 2, BASE_Y - 1, FRAME_H - inner_u / 2 - 4) * Rot(-90, 0, 0) * Cylinder(4.5, 7, align=(Align.CENTER, Align.CENTER, Align.MIN))
               + box(FRAME_W / 2 - 2.25, FRAME_W / 2 + 2.25, BASE_Y - 1, BASE_Y + 6,
                     FRAME_H - inner_u / 2 - 4, FRAME_H - inner_u / 2 + 6))
    join_holes = []
    for x in (WALL + (inner_u - WALL) / 2, FRAME_W - inner_u + (inner_u - WALL) / 2):
        for z in (FRAME_H / 2 - 7, FRAME_H / 2 + 7):
            join_holes.append(Pos(x, BASE_Y - 1, z) * Rot(-90, 0, 0) * Cylinder(1.7, blk_t + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)))

    for i, (u0, u1, col) in enumerate(c["bands"]):
        ring = sweep_ring(split_u(prof, u0, u1))
        if i == 0:
            for b in blocks:
                ring = ring + (b & box(0, FRAME_W, 0, 60, 0, FRAME_H))
        for k in cuts + [keyhole] + join_holes:
            ring = ring - k
        parts.append((f"frame_{col}", ring, COL[col]))

    # --- mat (printed, sits behind the sight lip)
    mat_front = c["lip_y"]
    mat_back = mat_front - MAT_T
    mat = box(R + 0.5, FRAME_W - R - 0.5, mat_back, mat_front, R + 0.5, FRAME_H - R - 0.5)
    cx, cz = FRAME_W / 2, FRAME_H / 2
    if c["window"] == "rect":
        win = Pos(cx, mat_back - 1, cz) * Box(ACTIVE_W - 1.0, MAT_T + 2, ACTIVE_H - 1.5)
        win = fillet(win.edges().filter_by(Axis.Y), 1.0)
    else:
        win = Pos(cx, mat_back - 1, cz) * Rot(-90, 0, 0) * extrude(Ellipse((ACTIVE_W - 2) / 2, (ACTIVE_H - 4) / 2), MAT_T + 2)
    mat = mat - win
    if not in_rail:
        for k in eye_cuts:
            mat = mat - k
    try:  # 45-degree bevel on the window edge, like a hand-cut mat
        front_edges = [e for e in mat.edges() if abs(e.center().Y - mat_front) < 0.01
                       and abs(e.center().X - cx) < ACTIVE_W / 2 + 1 and abs(e.center().Z - cz) < ACTIVE_H / 2 + 1]
        mat = chamfer(front_edges, 0.8)
    except Exception:
        pass
    parts.append(("mat", mat, COL[c["mat"]]))
    mat_solid = box(R + 0.5, FRAME_W - R - 0.5, mat_back, mat_front, R + 0.5, FRAME_H - R - 0.5)

    # --- screen board (screen face 0.4 mm behind the mat), cradle and posts
    scr_front = mat_back - SCREEN_GAP
    scr_back = scr_front - BOARD_T
    board = box(cx - BOARD_W / 2, cx + BOARD_W / 2, scr_back, scr_front, cz - BOARD_H / 2, cz + BOARD_H / 2)
    parts.append(("screen_board", board, COL["screen"]))
    cl = 0.3
    cr_out = box(cx - 60, cx + 60, scr_back, scr_front + 0.2, cz - 93, cz + 93)
    cr_in = box(cx - BOARD_W / 2 - cl, cx + BOARD_W / 2 + cl, scr_back - 1, scr_front + 1,
                cz - BOARD_H / 2 - cl, cz + BOARD_H / 2 + cl)
    cradle = cr_out - cr_in
    parts.append(("cradle", cradle, COL[c["back"]]))

    panel_y0, panel_y1 = BASE_Y, BASE_Y + PANEL_T
    for sx in (-1, 1):
        for sz in (-1, 1):
            post = Pos(cx + sx * 54.4, panel_y1 + 0.05, cz + sz * 87.5) * Rot(-90, 0, 0) * Cylinder(
                3.5, scr_back - panel_y1 - 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
            parts.append((f"post", post, COL[c["back"]]))

    # --- back panel: inset in the rebate, 0.5 mm parting gap all round (on the back, hidden)
    panel = box(R + GAP, FRAME_W - R - GAP, panel_y0, panel_y1, R + GAP, FRAME_H - R - GAP)
    # cable channel on the wall side, from the board's USB-C side down to the bottom edge
    usb_x = cx + BOARD_W / 2 - 8
    panel = panel - box(usb_x - 4, usb_x + 4, panel_y0 - 1, panel_y0 + 2.0, R - 1, cz)
    panel = panel - box(FRAME_W / 2 - 4, usb_x + 4, panel_y0 - 1, panel_y0 + 2.0, R - 1, R + 12)
    panel = panel - box(usb_x - 4, usb_x + 4, panel_y0 - 1, panel_y1 + 1, cz - 10, cz)    # pass-through
    # vent slots near the top, setup-button pinhole, 4 screw holes, label recess
    for i in range(6):
        x = cx - 25 + i * 10
        panel = panel - box(x - 1.5, x + 1.5, panel_y0 - 1, panel_y1 + 1, cz + 60, cz + 85)
    panel = panel - Pos(cx - 30, panel_y0 - 1, cz - 40) * Rot(-90, 0, 0) * Cylinder(1.0, 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for sx in (-1, 1):
        for sz in (-1, 1):
            panel = panel - Pos(cx + sx * 54.4, panel_y0 - 1, cz + sz * 87.5) * Rot(-90, 0, 0) * Cylinder(1.7, 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    panel = panel - box(cx - 30, cx + 10, panel_y0 - 1, panel_y0 + 0.4, cz - 25, cz)
    parts.append(("back_panel", panel, COL[c["back"]]))

    # --- sensors in the bottom-rail hollow, eyes behind the two front holes
    ring_parts = [p[1] for p in parts if p[0].startswith("frame_") or p[0] in ("mat", "cradle")]
    def top_free(x, z, fx, fz):
        """Raise a sensor footprint from the back until it meets the moulding skin or mat."""
        y, last = 12.0, None
        while y < 50:
            probe = box(x - fx / 2, x + fx / 2, y - 0.5, y, z - fz / 2, z + fz / 2)
            if any((probe & r).volume > 1e-3 for r in ring_parts):
                break
            last = y
            y += 0.5
        return last - 0.4
    tof_top = top_free(tof_x, su, TOF[0], TOF[1])
    lux_top = top_free(lux_x, su, LUX[0], LUX[1])
    tof = box(tof_x - TOF[0] / 2, tof_x + TOF[0] / 2, tof_top - TOF[2], tof_top, su - TOF[1] / 2, su + TOF[1] / 2)
    lux = box(lux_x - LUX[0] / 2, lux_x + LUX[0] / 2, lux_top - LUX[2], lux_top, su - LUX[1] / 2, su + LUX[1] / 2)
    parts.append(("distance_sensor", tof, COL["pcb"]))
    parts.append(("light_sensor", lux, COL["pcb"]))
    # clear light pipe in the 3 mm hole (slightly smaller so it does not touch)
    pipe_raw = Pos(lux_x, lux_top + 0.1, su) * Rot(-90, 0, 0) * Cylinder(1.35, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
    host = sweep_ring(rounded_profile(c["pts"], c["radii"])) if in_rail else mat_solid
    pipe = pipe_raw & host
    parts.append(("light_pipe", pipe, COL["clear"]))

    # --- felt bumpers on the four corner blocks (wall side)
    for x in (R / 2 + 1, FRAME_W - R / 2 - 1):
        for z in (R / 2 + 1, FRAME_H - R / 2 - 1):
            bump = Pos(x, 0, z) * Rot(-90, 0, 0) * Cylinder(5, BASE_Y - 0.05, align=(Align.CENTER, Align.CENTER, Align.MIN))
            parts.append(("felt_bumper", bump, COL["felt"]))

    info = dict(tof_top=tof_top, lux_top=lux_top, scr_front=scr_front, scr_back=scr_back,
                mat_front=mat_front, panel_back_y=panel_y1, rebate_open=[open_w, open_h])
    return parts, info


def export(cid, parts):
    solids = []
    for name, s, col in parts:
        s = s.solids()[0]
        s.label = name
        s.color = col
        solids.append(s)
    asm = Compound(children=solids, label=f"concept_{cid}")
    export_step(asm, HERE / f"concept_{cid}.step")
    export_gltf(asm, HERE / f"concept_{cid}.glb", binary=True, linear_deflection=0.05, angular_deflection=0.2)
    return asm


if __name__ == "__main__":
    out = {}
    for cid, c in CONCEPTS.items():
        parts, info = build(cid, c)
        asm = export(cid, parts)
        bb = asm.bounding_box()
        out[cid] = dict(name=c["name"], size_mm=[round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)], **info)
        print(cid, c["name"], out[cid])
    (HERE / "_build_info.json").write_text(json.dumps(out, indent=2))
