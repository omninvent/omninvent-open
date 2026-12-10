"""第 3 步 外形：三个方向的参数化草模。
坐标：x 左右（宽），y 前后（-y 是正面），z 竖直（桌面 z=0）。单位毫米。
零件尺寸来源见 references.md / form.json；查不到的按"预留空间"画，到货要量。
运行：python concepts.py  → 生成 concept_a/b/c 的 .step 和 .glb
"""
import math, json, sys
from pathlib import Path
from build123d import *

OUT = Path(__file__).parent

# ---------------- 关键零件（真实尺寸 / 预留空间） ----------------
OLED = (40.5, 37.5, 5.0)        # 微雪 1.3寸 OLED(B)：40.5×37.5 页面写明；厚度 unknown，预留 5
OLED_VIEW = (29.42, 14.7)       # 显示区 页面写明（假设在模块中间，到货核对）
RING_OD, RING_ID, RING_T = 47.0, 26.0, 3.5   # 灯环外径 47/内径 26（零售页）；厚度 unknown，预留 3.5（含灯珠）
MCU = (18.0, 23.5, 8.0)         # ESP32-C3-Zero 23.5×18（板子资料）；厚度 unknown，预留 8（含 USB-C 座）
CO2 = (32.0, 27.0, 8.0)         # STCC4 模块尺寸 unknown：按 32×27×8 预留空间（不是实测）
LIGHT = (30.0, 20.0, 6.0)       # 光线传感器 30×20（页面写明）；厚度 unknown，预留 6

# ---------------- 共用参数 ----------------
T = 2.0          # 壁厚
FOOT_H = 1.5     # 脚垫高：离桌 1.5
BASE_H = 3.0     # 底板
BAND_H = 6.0     # 半透明灯带
SEAM = 0.5       # 分缝宽
Z_BASE = FOOT_H
Z_BAND = FOOT_H + BASE_H
Z_UP = Z_BAND + BAND_H + SEAM          # 上壳下沿 = 11

C_LENS = Color(0.02, 0.02, 0.02, 1.0)
C_TRANS = Color(0.95, 0.97, 1.0, 0.3)
C_FOOT = Color(0.15, 0.15, 0.15, 1.0)
C_PART = Color(0.1, 0.45, 0.2, 1.0)    # 内部零件：PCB 绿


def tag(shape, label, color):
    shape.label = label
    shape.color = color
    return shape


def screen_set(loc, wall):
    """在 loc（本地 z 朝外、原点在外表面）处：凹槽+视窗开孔+黑色镜片+屏幕模块。"""
    pocket = loc * Pos(0, 0, 2.0) * Box(37.0, 23.0, 3.4, align=(Align.CENTER, Align.CENTER, Align.MAX))
    window = loc * Pos(0, 0, 1.0) * Box(OLED_VIEW[0] + 1.6, OLED_VIEW[1] + 2.2, wall + 3.0,
                                         align=(Align.CENTER, Align.CENTER, Align.MAX))
    lens = loc * Pos(0, 0, -0.4) * Box(36.4, 22.4, 1.0, align=(Align.CENTER, Align.CENTER, Align.MAX))
    module = loc * Pos(0, 0, -(wall + 0.3)) * Box(OLED[0], OLED[1], OLED[2],
                                                   align=(Align.CENTER, Align.CENTER, Align.MAX))
    return pocket, window, lens, module


def lower_stack(outline, foot_pts, screw_pts, base_color, band_color=C_TRANS):
    """脚垫 + 底板 + 半透明灯带 + 灯环（所有方向共用）。outline(inset)->Face"""
    parts = []
    base = extrude(Pos(0, 0, Z_BASE) * outline(0), BASE_H)
    try:
        base = fillet(base.edges().group_by(Axis.Z)[0], 1.0)
    except Exception:
        pass
    for p in screw_pts:   # 底面螺丝孔（沉头）
        base -= Pos(p[0], p[1], Z_BASE) * Cylinder(1.2, BASE_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        base -= Pos(p[0], p[1], Z_BASE) * Cylinder(2.2, 1.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts.append(tag(base, "底板", base_color))
    band = extrude(Pos(0, 0, Z_BAND) * outline(0), BAND_H) - extrude(Pos(0, 0, Z_BAND) * outline(T), BAND_H)
    parts.append(tag(band, "半透明灯带", band_color))
    ring = Pos(0, 0, Z_BAND + 0.5) * (Cylinder(RING_OD / 2, RING_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
                                      - Cylinder(RING_ID / 2, RING_T, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    parts.append(tag(ring, "灯环 47mm", C_PART))
    for i, p in enumerate(foot_pts):
        parts.append(tag(Pos(p[0], p[1], 0) * Cylinder(4.0, FOOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN)),
                         f"脚垫{i+1}", C_FOOT))
    return parts


def cut_bottom(shell):
    """内外体都往下多伸 1 毫米再切平，保证下口干净敞开。"""
    return shell - Pos(0, 0, Z_UP) * Box(300, 300, 10, align=(Align.CENTER, Align.CENTER, Align.MAX))


def finish_upper(shell, top_z, light_xy, slots, back_y, usb_xz, vent_xz):
    """顶部光线窗、顶部格栅、背面散热缝、背面 USB-C 口。返回 (shell, 光导件)"""
    lx, ly = light_xy
    shell -= Pos(lx, ly, top_z - 5) * Cylinder(2.5, 10, align=(Align.CENTER, Align.CENTER, Align.MIN))
    pipe = Pos(lx, ly, top_z - 0.3) * Cylinder(2.2, T, align=(Align.CENTER, Align.CENTER, Align.MAX))
    for (x, y, l) in slots:   # 顶部格栅：1.6 宽的长条缝
        shell -= Pos(x, y, top_z - 6) * extrude(SlotCenterToCenter(l, 1.6, rotation=90), 12)
    for (x, z) in vent_xz:    # 背面散热缝（竖缝）
        shell -= Pos(x, back_y, z) * extrude(Plane.XZ * SlotCenterToCenter(14, 1.6, rotation=90), 12, both=True)
    ux, uz = usb_xz           # USB-C 开孔 12×7 圆角
    shell -= Pos(ux, back_y, uz) * extrude(Plane.XZ * RectangleRounded(12, 7, 3.0), 12, both=True)
    return shell, tag(pipe, "光线窗导光柱", C_TRANS)


# ======================= 方向 A：圆角方塔 =======================
def concept_a():
    W, D, HU, R = 66.0, 62.0, 76.0, 12.0
    top = Z_UP + HU
    outline = lambda i: RectangleRounded(W - 2 * i, D - 2 * i, R - i)
    parts = lower_stack(outline, [(-22, -20), (22, -20), (-22, 20), (22, 20)],
                        [(-22, -12), (22, -12), (-22, 12), (22, 12)], Color(0.80, 0.80, 0.78))
    def body(i):
        b = extrude(Pos(0, 0, Z_UP - 1) * outline(i), HU + 1 - i)
        return fillet(b.edges().group_by(Axis.Z)[-1], 5.0 - i)
    shell = cut_bottom(body(0) - body(T))
    loc = Location((0, -D / 2, Z_UP + 49), (90, 0, 0))
    pocket, window, lens, module = screen_set(loc, T)
    shell = shell - pocket - window
    slots = [(x, 16, 10) for x in range(-20, 21, 5)]
    shell, pipe = finish_upper(shell, top, (0, -10), slots, D / 2, (12, Z_UP + 6),
                               [(x, Z_UP + 52) for x in (-20, -15, 15, 20)])
    parts += [tag(shell, "上壳", Color(0.93, 0.92, 0.89)), tag(lens, "屏幕镜片（黑）", C_LENS),
              tag(module, "1.3寸屏模块", C_PART), pipe]
    iy = D / 2 - T
    parts.append(tag(Pos(12, iy - 0.5 - MCU[1] / 2, Z_UP + 2) * Box(*MCU, align=(Align.CENTER, Align.CENTER, Align.MIN)), "主控板 C3-Zero", C_PART))
    parts.append(tag(Pos(0, iy - 0.5 - CO2[2] / 2, top - T - 2 - CO2[1] / 2) * Box(CO2[0], CO2[2], CO2[1]), "二氧化碳模块（预留）", C_PART))
    parts.append(tag(Pos(0, -10, top - T - 0.5 - LIGHT[2] / 2) * Box(LIGHT[0], LIGHT[1], LIGHT[2]), "光线传感器", C_PART))
    return parts, [W, D, top]


# ======================= 方向 B：斜面台座 =======================
def concept_b():
    W, D, HU, R = 86.0, 64.0, 58.0, 10.0
    top_depth = 34.0
    top = Z_UP + HU
    theta = math.atan((D - top_depth) / HU)     # 斜面与竖直的夹角
    outline = lambda i: RectangleRounded(W - 2 * i, D - 2 * i, R - i)
    parts = lower_stack(outline, [(-32, -20), (32, -20), (-32, 20), (32, 20)],
                        [(-32, -10), (32, -10), (-32, 10), (32, 10)], Color(0.72, 0.55, 0.38))
    n = Vector(0, -math.cos(theta), math.sin(theta))   # 斜面朝外法向

    def body(i):
        b = extrude(Pos(0, 0, Z_UP - 1) * outline(i), HU + 1 - i)
        cut_plane = Plane(origin=Vector(0, -D / 2, Z_UP) - n * i, x_dir=(1, 0, 0), z_dir=n)
        b = split(b, bisect_by=cut_plane, keep=Keep.BOTTOM)
        return fillet(b.edges().group_by(Axis.Z)[-1], 5.0 - i)
    shell = cut_bottom(body(0) - body(T))
    alpha = 90 - math.degrees(theta)
    s_up = 34.0  # 屏幕中心沿斜面离下沿的距离
    p = (0, -D / 2 + s_up * math.sin(theta), Z_UP + s_up * math.cos(theta))
    loc = Location(p, (alpha, 0, 0))
    pocket, window, lens, module = screen_set(loc, T)
    shell = shell - pocket - window
    slots = [(x, 20, 10) for x in range(-30, 31, 5)]
    shell, pipe = finish_upper(shell, top, (0, 8), slots, D / 2, (16, Z_UP + 6),
                               [(x, Z_UP + 30) for x in (-36, -31, 31, 36)])
    parts += [tag(shell, "上壳", Color(0.94, 0.93, 0.90)), tag(lens, "屏幕镜片（黑）", C_LENS),
              tag(module, "1.3寸屏模块", C_PART), pipe]
    iy = D / 2 - T
    parts.append(tag(Pos(16, iy - 0.5 - MCU[1] / 2, Z_UP + 2) * Box(*MCU, align=(Align.CENTER, Align.CENTER, Align.MIN)), "主控板 C3-Zero", C_PART))
    parts.append(tag(Pos(0, iy - 0.5 - CO2[2] / 2, Z_UP + 11 + CO2[1] / 2) * Box(CO2[0], CO2[2], CO2[1]), "二氧化碳模块（预留）", C_PART))
    parts.append(tag(Pos(0, 12, top - T - 0.5 - LIGHT[2] / 2) * Box(LIGHT[0], LIGHT[1], LIGHT[2]), "光线传感器", C_PART))
    return parts, [W, D, top]


# ======================= 方向 C：圆柱灯塔 =======================
def concept_c():
    RR, HU = 36.0, 84.0
    top = Z_UP + HU
    facet_y = -28.0
    outline = lambda i: Circle(RR - i)
    parts = lower_stack(outline, [(20 * math.cos(a), 20 * math.sin(a)) for a in (0.785, 2.356, 3.927, 5.498)],
                        [(13 * math.cos(a), 13 * math.sin(a)) for a in (0.0, 1.571, 3.142, 4.712)],
                        Color(0.20, 0.21, 0.23))
    def body(i):
        b = extrude(Pos(0, 0, Z_UP - 1) * outline(i), HU + 1 - i)
        b = fillet(b.edges().group_by(Axis.Z)[-1], 10.0 - i)
        # 正面削出一块平面放屏幕
        b -= Pos(0, facet_y + i - 20, Z_UP + 20 + i) * Box(80, 40, HU - 22 - 2 * i,
                                                          align=(Align.CENTER, Align.CENTER, Align.MIN))
        return b
    shell = cut_bottom(body(0) - body(T))
    loc = Location((0, facet_y, Z_UP + 52), (90, 0, 0))
    pocket, window, lens, module = screen_set(loc, T)
    shell = shell - pocket - window
    slots = [(x, 12, 10) for x in range(-12, 13, 4)]
    shell, pipe = finish_upper(shell, top, (0, -8), slots, RR, (0, Z_UP + 6),
                               [(x, Z_UP + 40) for x in (-6, -2, 2, 6)])
    parts += [tag(shell, "上壳", Color(0.22, 0.23, 0.25)), tag(lens, "屏幕镜片（黑）", C_LENS),
              tag(module, "1.3寸屏模块", C_PART), pipe]
    parts.append(tag(Pos(0, 32 - MCU[1] / 2, Z_UP + 2) * Box(*MCU, align=(Align.CENTER, Align.CENTER, Align.MIN)), "主控板 C3-Zero", C_PART))
    parts.append(tag(Pos(0, 26.5 - CO2[2] / 2, Z_UP + 46 + CO2[1] / 2) * Box(CO2[0], CO2[2], CO2[1]), "二氧化碳模块（预留）", C_PART))
    parts.append(tag(Pos(0, -8, top - T - 3.0 - LIGHT[2] / 2) * Box(LIGHT[0], LIGHT[1], LIGHT[2]), "光线传感器", C_PART))
    return parts, [2 * RR, 2 * RR, top]


def export(cid, parts):
    comp = Compound(children=parts, label=f"concept_{cid}")
    export_step(comp, str(OUT / f"concept_{cid}.step"))
    export_gltf(comp, str(OUT / f"concept_{cid}.glb"), binary=True)
    bb = comp.bounding_box()
    return [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]


if __name__ == "__main__":
    which = sys.argv[1:] or ["a", "b", "c"]
    fn = {"a": concept_a, "b": concept_b, "c": concept_c}
    for cid in which:
        parts, size = fn[cid]()
        bb = export(cid, parts)
        print(cid, "设计尺寸", size, "包围盒", bb, "件数", len(parts))
