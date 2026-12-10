"""第 3 步：桌面天气时钟的三个外形方向（草图）。

坐标：X 左右（宽），Y 前后（深，前面是 -Y 方向的 y=0），Z 上下（高，桌面 z=0）。
关键零件按 02-plan/plan.json 的长宽当方块放进去。三样零件的厚度厂家都没写，
这里用的是假设厚度（见 ASSUMED_T），到货量过以后第 5 步再改。

跑法：python concepts.py  → 在本目录生成 concept_{a,b,c}.step / .glb
"""
import json, math
from pathlib import Path
from build123d import (Align, Axis, Box, Color, Compound, Cylinder, Ellipse, Kind, Location, Plane,
                       Polygon, Pos, Rectangle, RectangleRounded, SlotCenterToCenter, Vector,
                       export_gltf, export_step, extrude, fillet, offset)

HERE = Path(__file__).parent
C, MIN, MAX = Align.CENTER, Align.MIN, Align.MAX
PLAN = json.loads((HERE.parent / "02-plan/plan.json").read_text())
DIMS = {p["id"]: p["dims_mm"] for p in PLAN["parts"]}

# 厚度：厂家没写，假设值（含插座、元件），到货要量
ASSUMED_T = {"display": 7.0, "mcu": 5.0, "th_sensor": 4.0}
ACTIVE = (40.8, 30.6)          # 屏幕显示区（零件库：30.60×40.80）
WALL = 2.2                      # 壳厚
SEAM = 0.5                      # 分缝宽
FOOT_H = 1.5                    # 脚垫高：机身离桌面 1.5 毫米
LENS_DROP = 0.4                 # 屏幕面比外壳面低 0.4 毫米
LENS_T = 1.0

COL = {
    "white": Color(0.93, 0.92, 0.89), "warmgray": Color(0.80, 0.79, 0.76),
    "graphite": Color(0.23, 0.235, 0.245), "wood": Color(0.78, 0.62, 0.45),
    "screen": Color(0.02, 0.02, 0.025), "foot": Color(0.15, 0.15, 0.15),
    "pcb_blue": Color(0.10, 0.25, 0.55), "pcb_black": Color(0.08, 0.08, 0.08),
    "pcb_green": Color(0.1, 0.45, 0.2),
}


def part(shape, name, color):
    shape.label, shape.color = name, color
    return shape


R2D = 6.0    # 侧面轮廓转角的圆角
RSIDE = 3.5  # 侧面和正面、顶面之间的圆角


def _profile(pts_yz):
    f = Plane.YZ * Polygon(*pts_yz, align=None)
    return fillet(f.vertices(), R2D)


def prism(pts_yz, width, r=RSIDE):
    """侧面轮廓（Y,Z）先倒圆角，再沿 X 拉伸，两侧外沿再倒圆。"""
    body = extrude(_profile(pts_yz), amount=width / 2, both=True)
    return fillet(body.edges().filter_by(Axis.X, reverse=True), r)


def prism_inner(pts_yz, width, r=RSIDE):
    face = offset(_profile(pts_yz), -WALL, kind=Kind.INTERSECTION)
    body = extrude(face, amount=width / 2 - WALL, both=True)
    return fillet(body.edges().filter_by(Axis.X, reverse=True), max(r - WALL, 0.8))


def tangent_len(prev, corner, nxt, r=R2D):
    """2D 圆角在边上吃掉的长度。"""
    a = Vector(prev[0] - corner[0], prev[1] - corner[1], 0).normalized()
    b = Vector(nxt[0] - corner[0], nxt[1] - corner[1], 0).normalized()
    ang = math.acos(max(-1, min(1, a.dot(b))))
    return r / math.tan(ang / 2)


def face_lens(pts, i_bot, i_top, W, nb_bot, nb_top):
    """正面斜面（pts[i_bot]→pts[i_top]）上屏幕面板的大小和中心：避开圆角，四周留均匀的边。"""
    tb = tangent_len(pts[nb_bot], pts[i_bot], pts[i_top])
    tt = tangent_len(pts[i_bot], pts[i_top], pts[nb_top])
    (y0, z0), (y1, z1) = pts[i_bot], pts[i_top]
    L = math.hypot(y1 - y0, z1 - z0)
    margin = 1.2
    lens_h = L - tb - tt - 2 * margin
    shift = (tb - tt) / 2                 # 沿斜面向上偏移
    lens_w = W - 2 * (RSIDE + 1.5)
    pl, _ = face_plane(pts[i_bot], pts[i_top])
    pl = Plane(origin=pl.origin + pl.y_dir * shift, x_dir=pl.x_dir, z_dir=pl.z_dir)
    return pl, lens_w, lens_h


def face_plane(p0, p1, x_off=0.0):
    """前面斜面上的局部坐标：原点在斜面中心，z 朝外，y 沿斜面向上。"""
    (y0, z0), (y1, z1) = p0, p1
    L = math.hypot(y1 - y0, z1 - z0)
    u = Vector(0, (y1 - y0) / L, (z1 - z0) / L)
    n = Vector(0, -u.Z, u.Y)
    return Plane(origin=(x_off, (y0 + y1) / 2, (z0 + z1) / 2), x_dir=(1, 0, 0), z_dir=n), L


def screen_parts(pl, lens_w, lens_h):
    """在斜面上挖浅槽放黑色屏幕面板，后面开显示窗，屏幕模块方块贴在壁后。返回 (要挖掉的, 零件列表)。"""
    pocket = pl.location * Box(lens_w, lens_h, LENS_DROP + LENS_T + 3, align=(C, C, C)).moved(
        Location((0, 0, (3 - (LENS_DROP + LENS_T)) / 2)))
    window = pl.location * Box(ACTIVE[0] + 1.2, ACTIVE[1] + 1.2, 10, align=(C, C, C))
    lens = pl.location * Box(lens_w - 0.2, lens_h - 0.2, LENS_T, align=(C, C, MAX)).moved(
        Location((0, 0, -LENS_DROP)))
    dw, dh = DIMS["display"][0], DIMS["display"][1]
    module = pl.location * Box(dw, dh, ASSUMED_T["display"], align=(C, C, MAX)).moved(
        Location((0, 0, -WALL - 0.3)))
    return [pocket, window], [part(lens, "屏幕面板（黑色）", COL["screen"]),
                              part(module, "2.0寸屏模块（假设厚7）", COL["pcb_blue"])]


def usb_slot(x, y_wall, z, axis_y=True):
    """背面 USB-C 开口：12.5×7 圆角槽，穿过后壁。"""
    s = Plane.XZ * RectangleRounded(12.5, 7, 3)
    return extrude(s, amount=20, both=True).moved(Location((x, y_wall, z)))


def vent_slots(x0, y_wall, z0, n=5, pitch=3.2, length=9):
    cuts = []
    for i in range(n):
        s = Plane.XZ * SlotCenterToCenter(length - 1.6, 1.6, rotation=90)
        cuts.append(extrude(s, amount=20, both=True).moved(Location((x0 + (i - (n - 1) / 2) * pitch, y_wall, z0))))
    return cuts


def bottom_vents(x0, y0, n=4, pitch=3.2, length=12):
    cuts = []
    for i in range(n):
        s = Plane.XY * SlotCenterToCenter(length - 1.6, 1.6, rotation=90)
        cuts.append(extrude(s, amount=6, both=True).moved(Location((x0 + (i - (n - 1) / 2) * pitch, y0, 0))))
    return cuts


def split_shell(shell, seam_z, big=300):
    upper = shell & Box(big, big, big, align=(C, C, MIN)).moved(Location((0, 0, seam_z + SEAM / 2)))
    lower = shell & Box(big, big, big, align=(C, C, MAX)).moved(Location((0, 0, seam_z - SEAM / 2)))
    return upper, lower


def feet(points):
    return [part(Cylinder(4, FOOT_H, align=(C, C, MAX)).moved(Location((x, y, 0))), "脚垫", COL["foot"]) for x, y in points]


def screw_holes(points):
    return [Cylinder(1.3, 6, align=(C, C, C)).moved(Location((x, y, 0))) for x, y in points]


def finish(name, parts):
    """整体抬高脚垫高度，导出。"""
    moved = []
    for p in parts:
        lbl, col = p.label, p.color
        q = p.moved(Location((0, 0, FOOT_H)))
        q.label, q.color = lbl, col
        moved.append(q)
    asm = Compound(children=moved, label=f"concept_{name}")
    export_step(asm, str(HERE / f"concept_{name}.step"))
    export_gltf(asm, str(HERE / f"concept_{name}.glb"), binary=True)
    bb = asm.bounding_box()
    return [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]


def box_part(sx, sy, sz, at, name, color):
    return part(Box(sx, sy, sz, align=(C, C, MIN)).moved(Location(at)), name, color)


def inner_parts_back(depth, x_mcu, x_sen, z_floor, mcu_rot=False):
    mw, md = DIMS["mcu"][0], DIMS["mcu"][1]
    sw, sd = DIMS["th_sensor"][0], DIMS["th_sensor"][1]
    y_back_in = depth - WALL - 0.8
    mcu = box_part(md, mw, ASSUMED_T["mcu"], (x_mcu, y_back_in - mw / 2, z_floor), "ESP32-C3-Zero主控（假设厚5）", COL["pcb_black"])
    sen = box_part(sd, sw, ASSUMED_T["th_sensor"], (x_sen, y_back_in - sw / 2 - 0.5, z_floor), "AHT20温湿度（假设厚4）", COL["pcb_green"])
    return mcu, sen


# ---------------- 方向 A：圆润小斜坡 ----------------
def concept_a():
    W, D, H = 74, 64, 50
    th = math.radians(68)
    pts = [(0, 0), (D, 0), (D, 22), (H / math.tan(th), H)]
    outer, inner = prism(pts, W), prism_inner(pts, W)
    pl, lens_w, lens_h = face_lens(pts, 0, 3, W, 1, 2)
    cuts, screen = screen_parts(pl, lens_w, lens_h)
    z_floor = WALL + 2.5          # 板子架在 2.5 毫米高的小柱上，躲开后下角的圆角
    mcu, sen = inner_parts_back(D, -14, 22, z_floor)
    cuts += [usb_slot(-14, D, z_floor + ASSUMED_T["mcu"] - 1.6)]
    cuts += vent_slots(22, D, 12)
    cuts += bottom_vents(22, D - 14)
    foot_pts = [(-W / 2 + 10, 10), (W / 2 - 10, 10), (-W / 2 + 10, D - 10), (W / 2 - 10, D - 10)]
    cuts += screw_holes([(-W / 2 + 10, 18), (W / 2 - 10, 18), (-W / 2 + 10, D - 18), (W / 2 - 10, D - 18)])
    shell = outer - inner
    for c in cuts:
        shell = shell - c
    upper, lower = split_shell(shell, 4.0)
    parts = [part(upper, "上壳（暖白）", COL["white"]), part(lower, "底盖（暖灰）", COL["warmgray"]),
             *screen, mcu, sen, *feet(foot_pts)]
    return parts


# ---------------- 方向 B：微仰小方屏（小电视样） ----------------
def concept_b():
    W, D, H = 70, 46, 55
    pts = [(0, 0), (D, 0), (D - 3, H), (12, H)]
    outer, inner = prism(pts, W), prism_inner(pts, W)
    pl, lens_w, lens_h = face_lens(pts, 0, 3, W, 1, 2)
    cuts, screen = screen_parts(pl, lens_w, lens_h)
    z_floor = WALL + 2.5          # 板子架在 2.5 毫米高的小柱上，躲开后下角的圆角
    mcu, sen = inner_parts_back(D, -16, 20, z_floor)
    cuts += [usb_slot(-16, D, z_floor + ASSUMED_T["mcu"] - 1.6)]
    cuts += vent_slots(20, D - 0.3, 14)
    cuts += bottom_vents(20, D - 13)
    foot_pts = [(-W / 2 + 10, 10), (W / 2 - 10, 10), (-W / 2 + 10, D - 10), (W / 2 - 10, D - 10)]
    cuts += screw_holes([(-W / 2 + 12, 20), (W / 2 - 12, 20)])
    shell = outer - inner
    for c in cuts:
        shell = shell - c
    upper, lower = split_shell(shell, 4.0)
    return [part(upper, "外壳（石墨灰）", COL["graphite"]), part(lower, "底盖（石墨灰）", COL["graphite"]),
            *screen, mcu, sen, *feet(foot_pts)]


# ---------------- 方向 C：薄屏板 + 椭圆木色底座 ----------------
def concept_c():
    BW, BD, BH = 86, 56, 11          # 椭圆底座
    PW, PL, PT = 68, 44, 13          # 屏板
    th = math.radians(70)
    u = Vector(0, math.cos(th), math.sin(th)); n = Vector(0, -math.sin(th), math.cos(th))
    c = Vector(0, 30, BH + 3 + (PL / 2) * math.sin(th))
    panel_pl = Plane(origin=c, x_dir=(1, 0, 0), z_dir=n)

    def base_solid(w, d, h, z0, r_top, r_bot):
        b = extrude(Plane.XY.offset(z0) * Ellipse(w / 2, d / 2), amount=h).moved(Location((0, BD / 2, 0)))
        b = fillet(b.edges().group_by(Axis.Z)[-1], r_top)
        return fillet(b.edges().group_by(Axis.Z)[0], r_bot) if r_bot else b

    base_o = base_solid(BW, BD, BH, 0, 5, 1.5)
    base_i = base_solid(BW - 2 * WALL, BD - 2 * WALL, BH - 2 * WALL, WALL, 3, 0)
    panel_o = panel_pl.location * fillet(Box(PW, PL, PT).edges(), 5.5)
    panel_i = panel_pl.location * fillet(Box(PW - 2 * WALL, PL - 2 * WALL, PT - 2 * WALL).edges(), 3.3)
    low = c - u * (PL / 2)                      # 屏板下沿中心
    neck_o = extrude(Plane.XY.offset(BH - 3) * RectangleRounded(40, 12, 5.5), amount=low.Z - BH + 6).moved(
        Location((0, low.Y, 0)))
    neck_i = extrude(Plane.XY.offset(BH - 4) * RectangleRounded(30, 5, 2.4), amount=low.Z - BH + 8.5).moved(
        Location((0, low.Y + 1.0, 0)))
    outer = base_o + panel_o + neck_o
    inner = base_i + panel_i + neck_i
    front = Plane(origin=c + n * (PT / 2), x_dir=(1, 0, 0), z_dir=n)
    lens_w, lens_h = PW - 2 * 6.0, PL - 2 * 4.5
    cuts, screen = screen_parts(front, lens_w, lens_h)
    z_floor = WALL + 0.6
    mw, md = DIMS["mcu"][0], DIMS["mcu"][1]
    sw, sd = DIMS["th_sensor"][0], DIMS["th_sensor"][1]
    mcu = box_part(md, mw, ASSUMED_T["mcu"] - 0.6, (0, BD - WALL - 3.0 - mw / 2, z_floor - 0.3),
                   "ESP32-C3-Zero主控（假设厚5）", COL["pcb_black"])
    sen = box_part(sd, sw, ASSUMED_T["th_sensor"], (29, BD / 2 + 2, z_floor), "AHT20温湿度（假设厚4）", COL["pcb_green"])
    cuts += [usb_slot(0, BD, z_floor + 2.6)]
    cuts += bottom_vents(29, BD / 2 + 2, n=4, length=14)
    cuts += screw_holes([(-30, BD / 2), (30, BD / 2 - 14), (0, 10)])
    shell = outer - inner
    for k in cuts:
        shell = shell - k
    upper, lower = split_shell(shell, 3.5)
    foot_pts = [(-28, 14), (28, 14), (-28, BD - 14), (28, BD - 14)]
    # 上半件里底座以上全是一个件，颜色给底座的木色；屏板单独标白色需要分件，这一版草图先整件白色、底盖木色
    return [part(upper, "底座+屏板外壳（暖白）", COL["white"]), part(lower, "底座底盖（木色）", COL["wood"]),
            *screen, mcu, sen, *feet(foot_pts)]


if __name__ == "__main__":
    out = {}
    for k, fn in (("a", concept_a), ("b", concept_b), ("c", concept_c)):
        out[k] = finish(k, fn())
        print(k, out[k])
    (HERE / "_sizes.json").write_text(json.dumps(out))
