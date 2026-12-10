"""Living Photo Frame - step 5 structure (Classic Easel, concept A).

World axes: X = width, Y = depth (front bottom edge at y=0, back is +Y), Z = up.
The frame is drawn in "face" coordinates and then leaned back 12 degrees:
  x = across the face, s = up the face, n = out of the face (front face n=0, back is negative).

Printed parts (3):
  print_front_frame  - front face, bevelled picture window, side walls, screw bosses, pockets
  print_back_cover   - flat back plate, lip, clamp posts, USB-C / button / vent openings
  print_easel_leg    - the built-in foot, screwed to the back cover from inside
Bought parts use the ids from 02-plan/plan.json. Items from the plan's "aux" supplies line
are named aux_<what>.

Unknown real sizes use ALLOWANCE blocks (marked below). Measure them before printing.

Run:  python assembly.py  -> assembly.step, assembly.glb, print_*.stl, _report.json
"""
import json
import math
from pathlib import Path
from build123d import (Box, Cylinder, Polygon, Rectangle, Location, Plane, Axis, Pos, Rot,
                       Compound, extrude, fillet, chamfer, export_step, export_gltf, export_stl)

OUT = Path(__file__).resolve().parent

# ---------------- sizes ----------------
LEAN = 12.0
W, HS = 124.0, 128.0          # frame face width and height (along the face)
T_FRONT = 19.0                # front frame depth (front face to seam)
COVER_T = 2.5                 # back cover plate
T = T_FRONT + COVER_T         # 21.5 total frame thickness
WALL = 2.5                    # side walls
FRONT = 3.0                   # front wall (holds the bevel)
BOTTOM_S = 7.0                # inside floor of the cavity (bottom wall is cut by the desk)
GAP = 0.25                    # fit gap between printed parts / around bought parts

BOARD_W, BOARD_H = 76.54, 74.66   # esp32_s3_lcd4, listing (no-touch version)
BOARD_T = 12.0                    # ALLOWANCE: screen 4 + board and parts 8, real thickness unknown
B_S0 = 40.0                       # board bottom edge (s)
ACTIVE = 71.0                     # picture window opening (4-inch square ~71.8 mm)
ACR_W, ACR_H, ACR_T = BOARD_W, BOARD_H, 2.0   # aux_front_window, clear acrylic cut to the board outline

PIR_W, PIR_H = 36.0, 28.0         # pir board, listing
PIR_DOME_R, PIR_DOME_T = 10.0, 10.0   # ALLOWANCE: lens size unknown
PIR_PCB_T = 8.0                   # ALLOWANCE: board + plug behind lens
PIR_S = 21.0                      # lens centre (s)

SD = (15.0, 11.0, 1.0)            # microsd_card, standard size

EXP = (26.0, 26.0, 10.0)          # ALLOWANCE: aux_io_expander (PCF8574 board), real size unknown
EXP_C = (35.0, 23.0)

USB_C = (-35.0, 22.0)             # aux_usbc_jack centre (x, s)
USB_BODY = (12.0, 7.0, 10.0)      # ALLOWANCE: panel-mount USB-C socket body, real size unknown
USB_SHELL = (9.0, 3.3)            # USB-C receptacle shell (standard ~8.9 x 3.2)

BTN_C = (46.0, 105.0)             # aux_button centre (x, s), 6x6 mm tact switch, tall plunger
BTN_BODY = (6.0, 6.0, 3.5)
BTN_PLUNGER_R, BTN_STICK_OUT = 1.75, 1.3

BOSSES = [(-53.0, 14.0), (53.0, 14.0), (-53.0, 120.0), (53.0, 120.0)]
BOSS_R, PILOT_R, CLEAR_R = 3.0, 0.8, 1.2       # M2 self-tapping screws
LEG_X = 8.0                        # leg is 16 mm wide
LEG_S_ATT, LEG_FOOT_Y, LEG_TOE_H = 62.0, 47.0, 6.0
LEG_SCREWS = [(-4.0, 38.0), (4.0, 38.0)]


def box(x0, x1, y0, y1, z0, z1):
    return Box(x1 - x0, y1 - y0, z1 - z0).moved(Location(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def cyl(x, y, r, z0, z1):
    return Cylinder(r, z1 - z0).moved(Location((x, y, (z0 + z1) / 2)))


A = math.radians(LEAN)
FACE = Location(Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -math.cos(A), math.sin(A))))
# local (x, s, n) -> world.  local Y = s (up the face), local Z = n (out of the face)
DESK_KEEP = box(-400, 400, -400, 400, 0, 400)   # world: everything above the desk


def world(shape):
    return shape.moved(FACE)


def world_yz(s, n):
    return (s * math.sin(A) - n * math.cos(A), s * math.cos(A) + n * math.sin(A))


def single(shape):
    sols = shape.solids()
    assert len(sols) == 1, f"expected one solid, got {len(sols)}"
    return sols[0]


# ---------------- printed parts (built in local face coordinates) ----------------
def front_frame():
    outer = box(-W / 2, W / 2, 0, HS, -T_FRONT, 0)
    outer = fillet(outer.edges().filter_by(Axis.Z), 3.0)
    outer = chamfer(outer.edges().group_by(Axis.Z)[-1], 1.0)          # soft front edge
    body = outer - box(-W / 2 + WALL, W / 2 - WALL, BOTTOM_S, HS - WALL, -T_FRONT - 1, -FRONT)
    sc = B_S0 + BOARD_H / 2
    adds = []
    for x, s in BOSSES:                                                # screw bosses
        adds.append(cyl(x, s, BOSS_R, -T_FRONT, -FRONT + 0.01))
    # acrylic window pocket ribs (n -3 .. -5.2)
    ax0, ax1 = ACR_W / 2 + GAP, ACR_W / 2 + GAP + 1.5
    as0, as1 = sc - ACR_H / 2, sc + ACR_H / 2
    for sg in (-1, 1):
        adds.append(box(*sorted((sg * ax0, sg * ax1)), as0, as1, -FRONT - 2.4, -FRONT + 0.01))
    adds.append(box(-ax1, ax1, as0 - GAP - 1.5, as0 - GAP, -FRONT - 2.4, -FRONT + 0.01))
    adds.append(box(-ax1, ax1, as1 + GAP, as1 + GAP + 1.5, -FRONT - 2.4, -FRONT + 0.01))
    # board pocket ribs (n -5.4 .. -16), short segments leave room for wires
    bx0, bx1 = BOARD_W / 2 + GAP, BOARD_W / 2 + GAP + 1.5
    for sg in (-1, 1):
        for s0 in (B_S0 + 5, B_S0 + BOARD_H - 25):
            adds.append(box(*sorted((sg * bx0, sg * ax1)), s0, s0 + 20, -16.0, -FRONT - 2.3))
    for x0 in (-30.0, 10.0):   # reach back to the window ribs so they join the front wall
        adds.append(box(x0, x0 + 20, as0 - GAP - 1.5, B_S0 - GAP, -16.0, -FRONT - 2.3))
        adds.append(box(x0, x0 + 20, B_S0 + BOARD_H + GAP, as1 + GAP + 1.5, -16.0, -FRONT - 2.3))
    # motion sensor pocket ribs
    px0, px1 = PIR_W / 2 + GAP, PIR_W / 2 + GAP + 1.5
    for sg in (-1, 1):
        adds.append(box(*sorted((sg * px0, sg * px1)), PIR_S - 10, PIR_S + 10, -16.0, -FRONT + 0.01))
    adds.append(box(-10, 10, PIR_S + PIR_H / 2 + GAP, PIR_S + PIR_H / 2 + GAP + 1.5, -16.0, -FRONT + 0.01))
    for a in adds:
        body = body + a
    cuts = [box(-ACTIVE / 2, ACTIVE / 2, sc - ACTIVE / 2, sc + ACTIVE / 2, -FRONT - 0.5, 1)]
    pl = Plane(origin=(0, sc, 0.01), x_dir=(1, 0, 0), z_dir=(0, 0, -1))
    cuts.append(extrude(pl * Rectangle(ACTIVE + 2 * FRONT, ACTIVE + 2 * FRONT), amount=FRONT + 0.02, taper=45))
    cuts.append(cyl(0, PIR_S, PIR_DOME_R + 0.5, -FRONT - 1, 1))       # sensor eye
    for x, s in BOSSES:
        cuts.append(cyl(x, s, PILOT_R, -T_FRONT - 1, -T_FRONT + 10))   # pilot holes, 10 deep
    for c in cuts:
        body = body - c
    return body


def back_cover():
    n0, n1 = -T, -T_FRONT
    plate = fillet(box(-W / 2, W / 2, 0, HS, n0, n1).edges().filter_by(Axis.Z), 3.0)
    # locating lip that drops inside the front frame walls
    lo = box(-W / 2 + WALL + GAP, W / 2 - WALL - GAP, BOTTOM_S + GAP, HS - WALL - GAP, n1 - 0.01, n1 + 3)
    li = box(-W / 2 + WALL + GAP + 1.2, W / 2 - WALL - GAP - 1.2, BOTTOM_S + GAP + 1.2,
             HS - WALL - GAP - 1.2, n1 - 1, n1 + 4)
    lip = lo - li - box(-PIR_W / 2 - 2, PIR_W / 2 + 2, 0, BOTTOM_S + 3, n1 - 1, n1 + 5)   # notch for the sensor board
    body = plate + lip
    board_back = -FRONT - 0.2 - ACR_T - 0.2 - BOARD_T            # -17.4
    for x, s in [(-33, 47), (33, 47), (-33, 108), (33, 108)]:      # board clamp posts (0.2 gap)
        body = body + cyl(x, s, 2.5, n1 - 0.01, board_back - 0.2)
    pir_back = -0.5 - PIR_DOME_T - PIR_PCB_T                     # -18.5
    for x in (-12.0, 12.0):                                       # sensor clamp posts
        body = body + cyl(x, PIR_S + 6, 2.0, n1 - 0.01, pir_back - 0.2)
    # USB-C socket holder ring and button holder ring
    ux, us = USB_C
    bw, bh = USB_BODY[0] / 2 + GAP, USB_BODY[1] / 2 + GAP
    body = body + (box(ux - bw - 1.2, ux + bw + 1.2, us - bh - 1.2, us + bh + 1.2, n1 - 0.01, n1 + 4)
                   - box(ux - bw, ux + bw, us - bh, us + bh, n1 - 1, n1 + 5))
    bx, bs = BTN_C
    r = BTN_BODY[0] / 2 + 0.2
    body = body + (box(bx - r - 1.2, bx + r + 1.2, bs - r - 1.2, bs + r + 1.2, n1 - 0.01, n1 + 3)
                   - box(bx - r, bx + r, bs - r, bs + r, n1 - 1, n1 + 4))
    cuts = [box(ux - USB_SHELL[0] / 2 - GAP, ux + USB_SHELL[0] / 2 + GAP,
                us - USB_SHELL[1] / 2 - GAP, us + USB_SHELL[1] / 2 + GAP, n0 - 1, n1 + 1),
            cyl(bx, bs, BTN_PLUNGER_R + 0.3, n0 - 1, n1 + 1)]
    for i in range(4):                                            # vent slots behind the board
        s = 70 + i * 6
        cuts.append(box(-25, 15, s, s + 2.5, n0 - 1, n1 + 1))
    for x, s in BOSSES + LEG_SCREWS:                              # screw clearance holes
        cuts.append(cyl(x, s, CLEAR_R, n0 - 1, n1 + 1))
    for c in cuts:
        body = body - c
    return body


def easel_leg_world():
    s_desk = T * math.tan(A)
    p0 = world_yz(s_desk, -T)
    p3 = world_yz(LEG_S_ATT, -T)
    pts = [(p0[0], 0.0), (LEG_FOOT_Y, 0.0), (LEG_FOOT_Y, LEG_TOE_H), p3]
    pl = Plane(origin=(-LEG_X, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    leg = extrude(pl * Polygon(*pts, align=None), amount=2 * LEG_X)
    for x, s in LEG_SCREWS:                                       # pilot holes, 8 deep
        leg = leg - world(cyl(x, s, PILOT_R, -T - 8, -T + 0.5))
    return leg


# ---------------- bought parts (local face coordinates) ----------------
def bought():
    p = {}
    n_a1 = -FRONT - 0.2
    sc = B_S0 + BOARD_H / 2
    p["aux_front_window"] = box(-ACR_W / 2, ACR_W / 2, sc - ACR_H / 2, sc + ACR_H / 2, n_a1 - ACR_T, n_a1)
    n_s1 = n_a1 - ACR_T - 0.2
    p["esp32_s3_lcd4"] = box(-BOARD_W / 2, BOARD_W / 2, B_S0, B_S0 + BOARD_H, n_s1 - BOARD_T, n_s1)
    nb = n_s1 - BOARD_T                                           # board back face
    p["microsd_card"] = box(-10, -10 + SD[0], 42, 42 + SD[1], nb - 0.2 - SD[2], nb - 0.2)
    dome = cyl(0, PIR_S, PIR_DOME_R, -0.5 - PIR_DOME_T, -0.5)
    pcb = box(-PIR_W / 2, PIR_W / 2, PIR_S - PIR_H / 2, PIR_S + PIR_H / 2,
              -0.5 - PIR_DOME_T - PIR_PCB_T, -0.5 - PIR_DOME_T)
    p["pir"] = dome + pcb
    ex, es = EXP_C
    p["aux_io_expander"] = box(ex - EXP[0] / 2, ex + EXP[0] / 2, es - EXP[1] / 2, es + EXP[1] / 2,
                               -T_FRONT + 0.1, -T_FRONT + 0.1 + EXP[2])
    ux, us = USB_C
    p["aux_usbc_jack"] = (box(ux - USB_BODY[0] / 2, ux + USB_BODY[0] / 2, us - USB_BODY[1] / 2, us + USB_BODY[1] / 2,
                              -T_FRONT, -T_FRONT + USB_BODY[2])
                          + box(ux - USB_SHELL[0] / 2, ux + USB_SHELL[0] / 2, us - USB_SHELL[1] / 2,
                                us + USB_SHELL[1] / 2, -T + 0.2, -T_FRONT + 0.01))
    bx, bs = BTN_C
    p["aux_button"] = (box(bx - 3, bx + 3, bs - 3, bs + 3, -T_FRONT, -T_FRONT + BTN_BODY[2])
                       + cyl(bx, bs, BTN_PLUNGER_R, -T - BTN_STICK_OUT, -T_FRONT + 0.01))
    return p


MATERIALS = {
    "print_front_frame": {"kind": "plastic", "color": [0.36, 0.22, 0.13]},
    "print_back_cover": {"kind": "plastic", "color": [0.27, 0.16, 0.10]},
    "print_easel_leg": {"kind": "plastic", "color": [0.27, 0.16, 0.10]},
    "aux_front_window": {"kind": "glass", "color": [0.85, 0.90, 0.95]},
    "esp32_s3_lcd4": {"kind": "screen", "color": [0.02, 0.02, 0.02]},
    "microsd_card": {"kind": "plastic", "color": [0.10, 0.10, 0.12]},
    "pir": {"kind": "plastic", "color": [0.95, 0.95, 0.92]},
    "aux_io_expander": {"kind": "pcb", "color": [0.10, 0.25, 0.55]},
    "aux_usbc_jack": {"kind": "metal", "color": [0.75, 0.75, 0.78]},
    "aux_button": {"kind": "plastic", "color": [0.08, 0.08, 0.08]},
}


def build():
    parts = {}
    parts["print_front_frame"] = single(world(front_frame()) & DESK_KEEP)
    parts["print_back_cover"] = single(world(back_cover()) & DESK_KEEP)
    parts["print_easel_leg"] = single(easel_leg_world())
    for k, v in bought().items():
        parts[k] = single(world(v))
    return parts


def print_pose(name, shape):
    """Turn a printed part into its print orientation, sitting on z=0."""
    local = shape.moved(FACE.inverse())
    if name == "print_front_frame":      # front face down
        local = local.rotate(Axis.X, 180)
    elif name == "print_back_cover":     # outer face down, lip and posts up
        pass
    elif name == "print_easel_leg":      # lying on its side, profile flat on the bed
        local = local.rotate(Axis.Y, 90)
    bb = local.bounding_box()
    return local.moved(Location((-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z)))


def main():
    parts = build()
    children = []
    for name, shp in parts.items():
        shp.label = name
        children.append(shp)
    asm = Compound(children=children)
    asm.label = "living_photo_frame"
    export_step(asm, str(OUT / "assembly.step"))
    export_gltf(asm, str(OUT / "assembly.glb"), binary=True)
    report = {"parts": {}}
    for name, shp in parts.items():
        if name.startswith("print_"):
            pp = print_pose(name, shp)
            export_stl(pp, str(OUT / f"{name}.stl"))
            bb = pp.bounding_box()
            report["parts"][name] = {"volume_mm3": round(shp.volume, 0),
                                     "print_box_mm": [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]}
    bb = asm.bounding_box()
    report["size_mm"] = [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]
    report["min"] = [round(v, 2) for v in tuple(bb.min)]
    (OUT / "materials.json").write_text(json.dumps(MATERIALS, indent=1))
    (OUT / "_report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
