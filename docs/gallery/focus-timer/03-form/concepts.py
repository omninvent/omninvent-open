"""第 3 步：三个外形方向（参数化草图）。
运行：python 03-form/concepts.py
坐标：x 左右，y 前后（-y 是朝用户的正面），z 竖直；桌面 z=0，单位毫米。
零件按真实长宽放成方块；厂家没给的厚度用下面 ASSUMED 里的估算值（到货要量）。
"""
import json, math, os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- 零件尺寸（长宽来自 02-plan/plan.json，厚度为估算包络） ----------
RING_OD, RING_ID, RING_T = 47.0, 26.0, 4.0          # 灯环：外径/内径来自零件库；厚度估算
SCR_W, SCR_H, SCR_T = 40.5, 37.5, 5.0               # 1.3 寸屏模块：40.5x37.5 来自零件库；厚度估算（含排针）
MCU_L, MCU_W, MCU_T = 23.5, 18.0, 5.0               # ESP32-C3-Zero：23.5x18 来自零件库；厚度估算（含 USB-C 座）
SPK_L, SPK_W, SPK_T = 35.0, 20.0, 3.5               # 小喇叭：零件库
ENC_B, ENC_BH = 13.0, 7.0                           # 编码器本体包络估算 13x13x7（厂家只写 11 毫米规格）
ENC_BUSH_D, ENC_BUSH_H, ENC_SHAFT_D, ENC_SHAFT_H = 7.0, 5.0, 6.0, 15.0   # 螺纹套+轴，合计轴长 20（厂家值）
ASSUMED = {"灯环厚": RING_T, "屏模块厚": SCR_T, "主控厚": MCU_T, "编码器本体": [ENC_B, ENC_B, ENC_BH]}

WALL, TOP_T, FOOT_H, SEAM = 2.4, 2.0, 1.5, 0.5      # 壁厚、顶盖厚、脚垫高、分缝宽
Z0 = FOOT_H                                          # 外壳底面离桌面 1.5
Z_SPLIT = 13.0                                       # 底壳/主体分缝高度（侧面偏下）
KNOB_D, KNOB_H = 26.0, 15.0


def C(r, g, b, a=1.0):
    return Color(r, g, b, a)


def rbox(w, d, z0, z1, rv, rt, rb, cx=0, cy=0):
    """圆角方块：竖边 rv，顶边 rt，底边 rb。"""
    s = Box(w, d, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((cx, cy, z0)))
    s = fillet(s.edges().filter_by(Axis.Z), rv)
    s = fillet(s.edges().group_by(Axis.Z)[-1], rt)
    if rb > 0:
        s = fillet(s.edges().group_by(Axis.Z)[0], rb)
    return s


def slab_z(z0, z1):
    return Box(400, 400, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, z0)))


def face_plane(origin, normal):
    return Plane(origin=origin, x_dir=(1, 0, 0), z_dir=normal)


# ---------- 三个方向的外轮廓 ----------
def concept_a():
    """A：软方块。圆角方形机身，顶上一圈磨砂光带，正面一块黑色小窗。"""
    W, D, H = 88.0, 64.0, 54.0
    outer = rbox(W, D, Z0, H, 14, 5, 3)
    inner = rbox(W - 2 * WALL, D - 2 * WALL, Z0 + WALL, H - TOP_T, 14 - WALL, 3, 1)
    front_pt, normal = (0, -D / 2, 33.0), (0, -1, 0)
    return dict(id="a", W=W, D=D, H=H, outer=outer, inner=inner, ring_c=(0, 4.0),
                screen=(front_pt, normal), lens=(46.0, 24.0), scr_dz=-3.5,
                mcu=((-19, 5.6 + MCU_L / 2), True), spk=((19.5, 12.0), False),
                back_y=D / 2, feet=[(sx * 32, sy * 20) for sx in (-1, 1) for sy in (-1, 1)],
                screws=[(sx * 30, sy * 12) for sx in (-1, 1) for sy in (-1, 1)],
                body_c=C(0.93, 0.91, 0.87), cap_c=C(0.98, 0.97, 0.95, 0.9), knob_c=C(0.55, 0.53, 0.50),
                halo=6.0)


def concept_b():
    """B：圆罐。圆柱机身，正面削出一块平面放屏，顶上磨砂光带。"""
    R, H, FLAT = 43.0, 52.0, 33.0
    def body(r, flat, z0, z1, rv, rt, rb):
        s = Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, z0)))
        s = s - Box(200, 100, 200, align=(Align.CENTER, Align.MAX, Align.CENTER)).moved(Location((0, -flat, 0)))
        s = fillet(s.edges().filter_by(Axis.Z), rv)
        s = fillet(s.edges().group_by(Axis.Z)[-1], rt)
        s = fillet(s.edges().group_by(Axis.Z)[0], rb)
        return s
    outer = body(R, FLAT, Z0, H, 4, 7, 4)
    inner = body(R - WALL, FLAT - WALL, Z0 + WALL, H - TOP_T, 2, 4, 1)
    return dict(id="b", W=2 * R, D=R + FLAT, H=H, outer=outer, inner=inner, ring_c=(0, 6.0),
                screen=((0, -FLAT, 32.0), (0, -1, 0)), lens=(42.0, 24.0), scr_dz=-4.0,
                mcu=((-15, 6 + MCU_L / 2), True), spk=((13.0, 9.5), True),
                back_y=R, feet=[(30 * math.cos(math.radians(a)), 30 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)],
                screws=[(25 * math.cos(math.radians(a)), 25 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)],
                body_c=C(0.23, 0.24, 0.25), cap_c=C(0.96, 0.95, 0.93, 0.9), knob_c=C(0.69, 0.54, 0.37),
                halo=6.0)


def concept_c():
    """C：斜面小台钟。正面向后仰 14 度，屏幕斜着朝人眼，顶面平放灯环和旋钮。"""
    W, D, H, A = 88.0, 68.0, 54.0, math.radians(14)
    t = math.tan(A)
    def wedge(w, y0, y1, z0, z1, r):
        pts = [(y0, z0), (y1, z0), (y1, z1), (y0 + (z1 - z0) * t, z1)]
        prof = Plane.YZ * Polygon(*pts, align=None)
        s = extrude(prof, amount=w / 2, both=True)
        return fillet(s.edges(), r)
    outer = wedge(W, -D / 2, D / 2, Z0, H, 5)
    dy = WALL / math.cos(A) - WALL * t        # 斜面内移量（近似）
    inner = wedge(W - 2 * WALL, -D / 2 + WALL / math.cos(A), D / 2 - WALL, Z0 + WALL, H - TOP_T, 2.5)
    zc = 27.0
    yc = -D / 2 + (zc - Z0) * t
    normal = (0, -math.cos(A), math.sin(A))
    return dict(id="c", W=W, D=D, H=H, outer=outer, inner=inner, ring_c=(0, 7.0),
                screen=((0, yc, zc), normal), lens=(46.0, 24.0),
                mcu=((-19, 6 + MCU_L / 2), True), spk=((19.5, 14.0), False),
                back_y=D / 2, feet=[(sx * 32, sy * 22) for sx in (-1, 1) for sy in (-1, 1)],
                screws=[(sx * 30, sy * 14) for sx in (-1, 1) for sy in (-1, 1)],
                body_c=C(0.62, 0.69, 0.63), cap_c=C(0.97, 0.97, 0.95, 0.9), knob_c=C(0.95, 0.94, 0.91),
                halo=6.0)


# ---------- 公共：分件、开孔、放零件 ----------
def build(cfg):
    H, outer, inner = cfg["H"], cfg["outer"], cfg["inner"]
    rx, ry = cfg["ring_c"]
    shell = outer - inner
    z_cap = H - cfg["halo"]

    # 正面黑色小窗（镜片低于外壳面 0.4，四周缝 0.3）
    fp, n = cfg["screen"]
    pl = face_plane(fp, n)
    lw, lh = cfg["lens"]
    win = pl * fillet(Box(lw + 0.6, lh + 0.6, 12).edges().filter_by(Axis.Z), 2.3)
    lens = pl * Pos(0, 0, -0.4 - 0.75) * fillet(Box(lw, lh, 1.5).edges().filter_by(Axis.Z), 2.0)
    screen = pl * Pos(0, cfg.get("scr_dz", 0), -(WALL + 0.3 + SCR_T / 2)) * Box(SCR_W, SCR_H, SCR_T)

    # 背面：USB-C 口、喇叭出声槽
    (mx, my), _ = cfg["mcu"]
    usb_z = Z0 + WALL + 0.5 + 3.0
    usb = Pos(mx, cfg["back_y"], usb_z) * fillet(Box(12, 30, 7).edges().filter_by(Axis.Y), 2.5)
    sx, sy = cfg["spk"][0]
    grille = Part()
    for i in range(7):
        grille += Pos(sx - 9 + i * 3, cfg["back_y"], Z0 + WALL + 4.2) * fillet(Box(1.6, 30, 6).edges().filter_by(Axis.Y), 0.7)
    shell = shell - win - usb - grille

    bottom = shell & slab_z(-10, Z_SPLIT - SEAM / 2)
    body = shell & slab_z(Z_SPLIT + SEAM / 2, z_cap - SEAM / 2)
    cap = shell & slab_z(z_cap + SEAM / 2, H + 20)

    # 防呆：底壳背面一侧做一个小凸舌，主体对应缺口，只能一个方向合上
    tab_y = cfg["back_y"] - WALL - 0.3
    tab = Pos(0, tab_y, Z_SPLIT - SEAM / 2 - 0.5) * Box(4, 1.2, 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bottom = bottom + tab
    body = body - Pos(0, tab_y - 0.3, Z_SPLIT) * Box(4.6, 3.0, 4.6, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # 底面：4 个螺丝沉孔
    for (x, y) in cfg["screws"]:
        bottom = bottom - Pos(x, y, Z0) * Cylinder(1.2, 10) - Pos(x, y, Z0) * Cylinder(2.3, 3.0)

    # 顶盖：旋钮浅坑（缝 0.3）+ 轴孔
    cap = cap - Pos(rx, ry, H - 0.8) * Cylinder(KNOB_D / 2 + 0.3, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cap = cap - Pos(rx, ry, H - 10) * Cylinder(4.0, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # 内部零件（按真实长宽放方块）
    ring_top = H - TOP_T - 0.5
    ring = Pos(rx, ry, ring_top - RING_T) * (Cylinder(RING_OD / 2, RING_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
                                          - Cylinder(RING_ID / 2, RING_T, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    rb = ring_top - RING_T
    enc = Pos(rx, ry, rb - 0.5 - ENC_BH) * Box(ENC_B, ENC_B, ENC_BH, align=(Align.CENTER, Align.CENTER, Align.MIN))
    enc += Pos(rx, ry, rb - 0.5) * Cylinder(ENC_BUSH_D / 2, ENC_BUSH_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    shaft_top = rb - 0.5 + ENC_BUSH_H + ENC_SHAFT_H
    enc += Pos(rx, ry, rb - 0.5 + ENC_BUSH_H) * Cylinder(ENC_SHAFT_D / 2, ENC_SHAFT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))

    knob_z0 = H - 0.8 + 0.3
    knob = Pos(rx, ry, knob_z0) * Cylinder(KNOB_D / 2, KNOB_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    knob = fillet(knob.edges().group_by(Axis.Z)[-1], 3.0)
    knob = chamfer(knob.edges().group_by(Axis.Z)[0], 0.6)
    knob -= Pos(rx, ry, knob_z0 - 1) * Cylinder(ENC_SHAFT_D / 2 + 0.2, shaft_top + 0.4 - knob_z0 + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    knob -= Pos(rx, ry + KNOB_D / 2 - 4.5, knob_z0 + KNOB_H - 0.6) * Box(1.6, 5, 2)        # 指示刻线
    for i in range(24):                                                                     # 侧面细纹，手感
        knob -= Pos(rx, ry, 0) * Rot(0, 0, i * 15) * Pos(KNOB_D / 2, 0, knob_z0 + 2) * Box(0.8, 0.8, KNOB_H - 6, align=(Align.CENTER, Align.CENTER, Align.MIN))

    zf = Z0 + WALL + 0.5
    mcu_long_y = cfg["mcu"][1]
    mcu = Pos(mx, my, zf) * Box(MCU_W if mcu_long_y else MCU_L, MCU_L if mcu_long_y else MCU_W, MCU_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    spk_long_y = cfg["spk"][1]
    spk = Pos(sx, sy, zf) * Box(SPK_W if spk_long_y else SPK_L, SPK_L if spk_long_y else SPK_W, SPK_T, align=(Align.CENTER, Align.CENTER, Align.MIN))

    feet = [Pos(x, y, 0) * Cylinder(4, FOOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN)) for (x, y) in cfg["feet"]]

    parts = [
        ("bottom_shell", bottom, cfg["body_c"]), ("body_shell", body, cfg["body_c"]),
        ("frosted_top", cap, cfg["cap_c"]), ("knob", knob, cfg["knob_c"]),
        ("screen_window", lens, C(0.03, 0.03, 0.035)),
        ("led_ring", ring, C(0.1, 0.3, 0.15)), ("encoder", enc, C(0.6, 0.6, 0.62)),
        ("oled_module", screen, C(0.1, 0.1, 0.12)), ("esp32_c3_zero", mcu, C(0.1, 0.25, 0.5)),
        ("speaker", spk, C(0.15, 0.15, 0.15)),
    ] + [(f"foot_{i}", f, C(0.2, 0.2, 0.2)) for i, f in enumerate(feet)]

    # 装得下：每个内部零件都完全在内腔里
    fits = {}
    for name, shp, _ in parts:
        if name in ("led_ring", "encoder", "oled_module", "esp32_c3_zero", "speaker"):
            core = shp if name != "encoder" else Pos(0, 0, 0) * (enc & slab_z(-10, H - TOP_T))
            out = core - inner
            v = sum(s.volume for s in out.solids()) if out is not None else 0
            fits[name] = round(v, 2)
    return parts, fits


def export(cfg):
    parts, fits = build(cfg)
    kids = []
    for name, shp, col in parts:
        for k, s in enumerate(shp.solids()):
            s.label = name if k == 0 else f"{name}_{k}"
            s.color = col
            kids.append(s)
    asm = Compound(label=f"concept_{cfg['id']}", children=kids)
    export_step(asm, os.path.join(HERE, f"concept_{cfg['id']}.step"))
    export_gltf(asm, os.path.join(HERE, f"concept_{cfg['id']}.glb"), binary=True,
                linear_deflection=0.05, angular_deflection=0.2)
    bb = asm.bounding_box()
    return {"id": cfg["id"], "size_mm": [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)],
            "outside_cavity_mm3": fits, "n_solids": len(kids)}


if __name__ == "__main__":
    res = [export(f()) for f in (concept_a, concept_b, concept_c)]
    print(json.dumps({"assumed_thickness": ASSUMED, "results": res}, ensure_ascii=False, indent=1))
