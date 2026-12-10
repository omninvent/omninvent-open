"""第 5 步：桌面天气时钟的结构（方向 A：圆润小斜坡）。

坐标：X 左右（宽），Y 前后（前面是 -Y，y=0 是正面最前沿），Z 上下（桌面 z=0）。
建模时机身底面在 z=0，最后整体抬高脚垫的厚度 FOOT_H。
跑法：python assembly.py → 本目录生成 assembly.step / assembly.glb / print_*.stl
"""
import json, math
from pathlib import Path
from build123d import (Align, Axis, Box, Color, Compound, Cylinder, Kind, Location, Plane, Polygon,
                       Rectangle, RectangleRounded, SlotCenterToCenter, Vector, Cone,
                       export_gltf, export_step, export_stl, extrude, fillet, offset)

HERE = Path(__file__).parent
C, MIN, MAX = Align.CENTER, Align.MIN, Align.MAX

# ---------------- 尺寸参数 ----------------
# 外壳（照第 3 步方向 A，高度从 50 加到 54，让屏能从正面装进去，见 decisions.json）
W, D, H = 74.0, 64.0, 54.0      # 机身宽、深、高（不含脚垫）
TILT = 68.0                     # 正面和桌面的夹角
BACK_H = 22.0                   # 背面竖墙高
R2D, RSIDE = 6.0, 3.5           # 侧面轮廓上面两个角的圆角、侧边圆角
R_BOT = 2.5                     # 贴桌两个角的圆角（小一点，分缝处壁厚才够）
WALL = 2.2                      # 壁厚
FOOT_H = 1.5                    # 脚垫厚：机身离桌面 1.5
SEAM_Z = WALL                   # 上壳和底板的分缝（底板厚 = 壁厚）

# 外购件尺寸（出处写在旁边；“猜的”都进了 assembly_path.md 的未验证清单）
DISP_PCB = (58.0, 35.0)         # 屏模块板子：厂家尺寸图（零件库 lcd_20_st7789）
DISP_HOLE = (53.0, 30.0)        # 屏安装孔孔距：厂家尺寸图
DISP_HOLE_D = 2.5               # 屏安装孔径：猜的（图上没读到）
DISP_ACTIVE = (40.8, 30.6)      # 显示区：零件库
DISP_GLASS_T = 2.4              # 玻璃加背光厚：猜的（侧视图有个“4”，按玻璃 2.4 + 板 1.6 理解）
DISP_PCB_T = 1.6                # 板厚：猜的（常见值）
DISP_CONN = (16.0, 4.5, 6.0)    # 背面 PH2.0 八针插座：猜的（侧视图的“10”按 4 + 插座 6 理解）
MCU_PCB = (18.0, 23.5)          # 主控板 宽 × 长：厂家尺寸图（零件库 esp32_c3_zero）
MCU_PCB_T = 1.0                 # 主控板厚：猜的
USB_RCPT = (8.94, 7.35, 3.26)   # USB-C 母座 宽 × 深 × 高：通用母座常见尺寸，猜的
USB_OVERHANG = 0.6              # 母座伸出板边：猜的
SEN_PCB = (22.0, 13.5)          # 温湿度板：DFRobot 商品页
SEN_PCB_T = 1.6                 # 猜的
AHT_CHIP = (3.0, 3.0, 1.0)      # AHT20 芯片：规格书外形 3×3×1

# 配合间隙（每边）
FIT_DROP = 0.4                  # 外购件掉进槽里
FIT_LOC = 0.25                  # 止口、定位
PILOT = 0.8                     # 自攻底孔 = 0.8 × 螺丝直径
CLEAR = 1.16                    # 过孔 = 1.16 × 螺丝直径（含打印偏小）

COL = {
    "white": (0.93, 0.92, 0.89), "warmgray": (0.80, 0.79, 0.76), "black": (0.05, 0.05, 0.055),
    "pcb_black": (0.08, 0.08, 0.09), "pcb_blue": (0.10, 0.25, 0.55), "chip": (0.12, 0.12, 0.13),
    "metal": (0.78, 0.78, 0.80), "conn": (0.93, 0.93, 0.90), "foot": (0.15, 0.15, 0.15),
    "gold": (0.85, 0.68, 0.30),
}

PARTS = {}      # 名字 -> 形状（建模坐标）


def add(name, shape, color):
    shape.label, shape.color = name, Color(*color)
    PARTS[name] = shape
    return shape


# ---------------- 外形 ----------------
Y_TOP = H / math.tan(math.radians(TILT))
PROFILE = [(0, 0), (D, 0), (D, BACK_H), (Y_TOP, H)]

# 正面斜面的局部坐标：原点在斜面中心，x 向右，y 沿斜面向上，z 朝外
_u = Vector(0, math.cos(math.radians(TILT)), math.sin(math.radians(TILT)))
_n = Vector(0, -_u.Z, _u.Y)
FACE = Plane(origin=(0, Y_TOP / 2, H / 2), x_dir=(1, 0, 0), z_dir=_n)


def face_pt(x, y, z):
    """斜面局部坐标 → 建模坐标"""
    p = FACE.from_local_coords((x, y, z))
    return Vector(p)


def _profile_face(pts):
    f = Plane.YZ * Polygon(*pts, align=None)
    f = fillet(f.vertices().filter_by_position(Axis.Z, 1, 100), R2D)
    return fillet(f.vertices().filter_by_position(Axis.Z, -1, 0.01), R_BOT)


OUTER = extrude(_profile_face(PROFILE), amount=W / 2, both=True)
OUTER = fillet(OUTER.edges().filter_by(Axis.X, reverse=True), RSIDE)
_in_face = offset(_profile_face(PROFILE), -WALL, kind=Kind.INTERSECTION)
INNER = extrude(_in_face, amount=W / 2 - WALL, both=True)   # 内腔不倒圆角，分缝处是直壁

BIG = 400
ABOVE_SEAM = Box(BIG, BIG, BIG, align=(C, C, MIN)).moved(Location((0, 0, SEAM_Z)))
BELOW_SEAM = Box(BIG, BIG, BIG, align=(C, C, MAX)).moved(Location((0, 0, SEAM_Z)))


def build_shell():
    return (OUTER - INNER) & ABOVE_SEAM


def build_base():
    return OUTER & BELOW_SEAM


# ---------------- 导出 ----------------
def lifted(shape):
    q = shape.moved(Location((0, 0, FOOT_H)))
    q.label, q.color = shape.label, shape.color
    return q


def export_all():
    kids = [lifted(s) for s in PARTS.values()]
    asm = Compound(children=kids, label="weather_clock")
    export_step(asm, str(HERE / "assembly.step"))
    export_gltf(asm, str(HERE / "assembly.glb"), binary=True)
    bb = asm.bounding_box()
    print("整机尺寸", [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)])
    return asm


def fbox(x0, x1, y0, y1, z0, z1):
    """斜面局部坐标里的方块"""
    b = Box(x1 - x0, y1 - y0, z1 - z0, align=(MIN, MIN, MIN)).moved(Location((x0, y0, z0)))
    return FACE.location * b


def gbox(x0, x1, y0, y1, z0, z1):
    """建模坐标里的方块"""
    return Box(x1 - x0, y1 - y0, z1 - z0, align=(MIN, MIN, MIN)).moved(Location((x0, y0, z0)))


def fcyl(x, y, z0, z1, r):
    return FACE.location * Cylinder(r, z1 - z0, align=(C, C, MIN)).moved(Location((x, y, z0)))


# ---- 屏的位置（斜面局部坐标，z 朝外，0 = 外壳正面）----
BEZEL = (64.0, 40.0)            # 黑色屏框的槽
BEZEL_T, BEZEL_DROP = 1.2, 0.4  # 屏框厚；屏框比外壳面低 0.4
Z_GLASS = -(BEZEL_DROP + BEZEL_T + 0.1)        # 屏玻璃正面
Z_PCB_F = Z_GLASS - DISP_GLASS_T               # 屏板正面
Z_PCB_B = Z_PCB_F - DISP_PCB_T                 # 屏板背面 = 固定片的面
OPEN = (DISP_PCB[0] + 2 * FIT_DROP, DISP_PCB[1] + 2 * FIT_DROP)
TAB_T = 4.5
HX, HY = DISP_HOLE[0] / 2, DISP_HOLE[1] / 2
SCREW_DISP = [(sx * HX, sy * HY) for sx in (-1, 1) for sy in (-1, 1)]

# ---- 主控、传感器的位置（建模坐标）----
XM = -14.0                                      # 主控中心 x（站在背后朝前看在右手边）
Y_MCU_B = D - WALL - FIT_DROP                   # 主控板靠背面的边
Z_MCU = 5.5                                     # 主控板底面
XS = 21.5                                       # 传感器中心 x
Y_SEN = D - WALL - 2.55                         # 传感器板背面（芯片朝背面通风口）
BOSS_SHELL = [(-32.5, 13.0), (32.5, 13.0), (-32.0, 50.0), (32.0, 50.0)]
R_BOSS = {13.0: 3.0, 50.0: 3.5}
CLIP_SCREW = (XM, 33.0)
Z_CLIP = Z_MCU + MCU_PCB_T + 0.1


def build_shell():
    s = (OUTER - INNER) & ABOVE_SEAM
    # 屏后面加厚的一圈（让屏框槽后面的壁不薄）
    s = s + (fbox(-35.5, 35.5, -22, 22, Z_PCB_B, 1) & OUTER & ABOVE_SEAM)
    # 底板螺丝柱：从分缝一直长到外壳内壁
    for x, y in BOSS_SHELL:
        s = s + (Cylinder(R_BOSS[y], 60, align=(C, C, MIN)).moved(Location((x, y, SEAM_Z))) & OUTER)
    # 传感器上面的挡片
    s = s + gbox(XS - 6, XS + 6, Y_SEN - 1.0, D - WALL + 0.5, 15.7 + SEAM_Z - 2.2 + 0.4, 18.5)
    # 屏框槽、屏的开口
    s = s - fbox(-BEZEL[0] / 2, BEZEL[0] / 2, -BEZEL[1] / 2, BEZEL[1] / 2, -(BEZEL_DROP + BEZEL_T), 3)
    s = s - fbox(-OPEN[0] / 2, OPEN[0] / 2, -OPEN[1] / 2, OPEN[1] / 2, Z_PCB_B, 3)
    # 屏的四个固定片（顶住屏板背面），连在加厚圈上
    for x, y in SCREW_DISP:
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        xa, xb = sorted([sx * (HX - 3), sx * (OPEN[0] / 2 + 3)])
        ya, yb = sorted([sy * (HY - 3), sy * (OPEN[1] / 2 + 3)])
        s = s + fbox(xa, xb, ya, yb, Z_PCB_B - TAB_T, Z_PCB_B)
        s = s + fbox(*sorted([sx * OPEN[0] / 2, sx * (OPEN[0] / 2 + 3)]), ya, yb, Z_PCB_B - TAB_T, Z_PCB_B + 0.5)
        s = s - fcyl(x, y, Z_PCB_B - TAB_T - 1, Z_PCB_B + 0.1, 2 * PILOT / 2 + 0.05)   # M2 自攻底孔 1.7
    # 底板螺丝的底孔（M2.5 自攻，2.0）
    for x, y in BOSS_SHELL:
        s = s - Cylinder(1.0, 9, align=(C, C, MIN)).moved(Location((x, y, SEAM_Z - 0.5)))
    # USB-C 口：插头的塑料柄 12.4×6.5，四周各放 0.5；下面敞开，上壳从上往下扣时让过母座
    zc = Z_MCU + MCU_PCB_T + USB_RCPT[2] / 2
    s = s - gbox(XM - 6.7, XM + 6.7, D - WALL - 1, D + 1, SEAM_Z - 0.5, zc + 3.75)
    # 传感器正对的背面通风槽
    for i in range(5):
        sl = Plane.XZ * SlotCenterToCenter(9 - 1.6, 1.6, rotation=90)
        s = s - extrude(sl, amount=6, both=True).moved(Location((XS + (i - 2) * 3.2, D, 9.3)))
    return s


def build_base():
    b = OUTER & BELOW_SEAM
    z0, z1 = SEAM_Z - 0.5, SEAM_Z
    # 止口：一圈 1.5 宽、3 高的边，插进上壳里定位（前面让开屏后的加厚圈）
    xo, ybk = W / 2 - WALL - FIT_LOC, D - WALL - FIT_LOC
    lip = gbox(-xo, xo, 14, ybk, z0, z1 + 3) - gbox(-xo + 1.5, xo - 1.5, 14, ybk - 1.5, z0 - 1, z1 + 4)
    for x, y in BOSS_SHELL:
        lip = lip - Cylinder(R_BOSS[y] + 0.3, 20, align=(C, C, MIN)).moved(Location((x, y, 0)))
    lip = lip - gbox(XM - 7, XM + 7, ybk - 2, D, z0, z1 + 4)          # 让开 USB 插头
    b = b + lip
    # 主控：垫块、前挡、两侧挡、压片的螺丝柱
    b = b + gbox(XM - 8, XM + 8, Y_MCU_B - 22.5, Y_MCU_B - 1, z0, Z_MCU)
    yfm = Y_MCU_B - MCU_PCB[1]
    b = b + gbox(XM - 6, XM + 6, yfm - FIT_DROP - 1.6, yfm - FIT_DROP, z0, Z_MCU + 0.8)
    for sx in (-1, 1):
        xe = XM + sx * (MCU_PCB[0] / 2 + FIT_DROP)
        b = b + gbox(*sorted([xe, xe + sx * 1.6]), yfm, yfm + 4, z0, Z_MCU + 0.8)
    b = b + Cylinder(3.0, Z_CLIP - z0, align=(C, C, MIN)).moved(Location((*CLIP_SCREW, z0)))
    b = b - Cylinder(1.0, 6, align=(C, C, MAX)).moved(Location((*CLIP_SCREW, Z_CLIP + 0.1)))
    # 传感器：前面一道挡边、左端一块挡（右端靠止口挡住）
    b = b + gbox(XS - 13.4, XS + 11.4, Y_SEN - SEN_PCB_T - 2 * FIT_DROP - 2, Y_SEN - SEN_PCB_T - 2 * FIT_DROP, z0, z1 + 3)
    b = b + gbox(XS - 13.4, XS - 11.4, Y_SEN - SEN_PCB_T - 2 * FIT_DROP - 2, ybk - 1.5 + 0.5, z0, z1 + 3)
    # 底面：四个沉头螺丝孔（锥面 45 度，打印时由大变小，不用支撑）、通风槽
    for x, y in BOSS_SHELL:
        b = b - Cylinder(2.5 * CLEAR / 2, 10, align=(C, C, C)).moved(Location((x, y, 0)))
        b = b - Cone(2.6, 1.45, 1.15, align=(C, C, MIN)).moved(Location((x, y, -0.01)))
    for i in range(4):
        sl = Plane.XY * SlotCenterToCenter(8 - 1.6, 1.6, rotation=90)
        b = b - extrude(sl, amount=6, both=True).moved(Location((XS + (i - 1.5) * 3.2, 42, 0)))
    return b


def build_display():
    pcb = fbox(-DISP_PCB[0] / 2, DISP_PCB[0] / 2, -DISP_PCB[1] / 2, DISP_PCB[1] / 2, Z_PCB_B, Z_PCB_F)
    glass = fbox(-23, 23, -DISP_PCB[1] / 2 + 0.3, DISP_PCB[1] / 2 - 0.3, Z_PCB_F - 0.3, Z_GLASS)
    d = pcb + glass
    for x, y in SCREW_DISP:
        d = d - fcyl(x, y, Z_PCB_B - 1, Z_PCB_F + 1, DISP_HOLE_D / 2)
    conn = fbox(-DISP_CONN[0] / 2, DISP_CONN[0] / 2, -14, -14 + DISP_CONN[1], Z_PCB_B - DISP_CONN[2], Z_PCB_B)
    return d, conn


def build_mcu():
    yfm = Y_MCU_B - MCU_PCB[1]
    zt = Z_MCU + MCU_PCB_T
    m = gbox(XM - 9, XM + 9, yfm, Y_MCU_B, Z_MCU, zt)
    m = m + gbox(XM - 2.5, XM + 2.5, yfm + 9, yfm + 14, zt - 0.2, zt + 0.9)      # ESP32-C3 芯片 5×5
    for side in (-1, 1):                                                       # 两侧半孔焊盘
        for k in range(9):
            m = m - Cylinder(0.5, 3, align=(C, C, C)).moved(Location((XM + side * 9, yfm + 1.5 + k * 2.54, zt)))
    usb = gbox(XM - USB_RCPT[0] / 2, XM + USB_RCPT[0] / 2, Y_MCU_B + USB_OVERHANG - USB_RCPT[1],
               Y_MCU_B + USB_OVERHANG, zt, zt + USB_RCPT[2])
    return m, usb


def build_sensor():
    y1 = Y_SEN
    p = gbox(XS - SEN_PCB[0] / 2, XS + SEN_PCB[0] / 2, y1 - SEN_PCB_T, y1, SEAM_Z, SEAM_Z + SEN_PCB[1])
    for k in range(4):                                                         # 四个焊孔
        p = p - Cylinder(0.5, 4, align=(C, C, C)).rotate(Axis.X, 90).moved(
            Location((XS + (k - 1.5) * 2.54, y1 - 0.8, SEAM_Z + SEN_PCB[1] - 2)))
    p = p + gbox(XS - 1.5, XS + 1.5, y1 - 0.2, y1 + AHT_CHIP[2], 9.3 - 1.5, 9.3 + 1.5)  # AHT20 芯片朝背面
    return p


def build_clip():
    c = gbox(XM - 10, XM + 10, CLIP_SCREW[1] - 6, Y_MCU_B - MCU_PCB[1] + 1.5, Z_CLIP, Z_CLIP + 2)
    return c - Cylinder(2.5 * CLEAR / 2, 10, align=(C, C, C)).moved(Location((*CLIP_SCREW, Z_CLIP)))


def build_bezel():
    bz = fbox(-BEZEL[0] / 2 + FIT_LOC, BEZEL[0] / 2 - FIT_LOC, -BEZEL[1] / 2 + FIT_LOC, BEZEL[1] / 2 - FIT_LOC,
              -(BEZEL_DROP + BEZEL_T), -BEZEL_DROP)
    win = (DISP_ACTIVE[0] + 0.6, DISP_ACTIVE[1] + 0.6)
    return bz - fbox(-win[0] / 2, win[0] / 2, -win[1] / 2, win[1] / 2, -3, 1)


FEET = [(-24, 18), (24, 18), (-24, 53), (24, 53)]


# ---------------- 打印摆法、试件、结构说明 ----------------
def on_bed(shape):
    bb = shape.bounding_box()
    zmin = min(v.Z for v in shape.vertices())      # 曲面的包围盒会算松，最低点按实际顶点取
    return shape.moved(Location((-bb.center().X, -bb.center().Y, -zmin)))


def build_test_fit():
    """十几分钟的试件：主控垫块和前挡、传感器卡槽一段、两种自攻底孔、USB 插头口"""
    t = gbox(0, 44, 0, 22, 0, 2)
    t = t + gbox(2, 18, 2, 8, 1.5, 2 + 3.3) + gbox(2, 18, 8.4, 10, 1.5, 2 + 4.1)
    t = t + gbox(22, 42, 2, 4, 1.5, 5) + gbox(22, 42, 4 + SEN_PCB_T + 2 * FIT_DROP, 6 + SEN_PCB_T + 2 * FIT_DROP, 1.5, 5)
    t = t + Cylinder(3.5, 8, align=(C, C, MIN)).moved(Location((8, 16, 0)))
    t = t - Cylinder(1.0, 9, align=(C, C, MIN)).moved(Location((8, 16, 1)))
    t = t + Cylinder(3.0, 6, align=(C, C, MIN)).moved(Location((18, 16, 0)))
    t = t - Cylinder(0.85, 7, align=(C, C, MIN)).moved(Location((18, 16, 1)))
    t = t + gbox(24, 42, 15, 17.2, 1.5, 12) - gbox(33 - 6.7, 33 + 6.7, 14, 18, 3.5, 13)
    return t


def P(v):
    return [round(v.X, 2), round(v.Y, 2), round(v.Z + FOOT_H, 2)]


def write_outputs():
    s = PARTS
    export_stl(on_bed(s["print_shell"]), str(HERE / "print_shell.stl"))
    export_stl(on_bed(s["print_base"]), str(HERE / "print_base.stl"))
    export_stl(on_bed(s["print_mcu_clip"]), str(HERE / "print_mcu_clip.stl"))
    bz = s["print_bezel"].moved(FACE.location.inverse()).rotate(Axis.X, 180)   # 正面朝下
    export_stl(on_bed(bz), str(HERE / "print_bezel.stl"))
    export_stl(on_bed(build_test_fit()), str(HERE / "print_test_fit.stl"))
    n = [0, round(_n.Y, 4), round(_n.Z, 4)]
    zc = Z_MCU + MCU_PCB_T + USB_RCPT[2] / 2
    ao = lambda name, label, frm, note, hold, by: {"name": name, "label": label, "from": frm, "note": note,
                                                    "hold": hold, "held_by": by}
    st = {
        "size_mm": None, "front": [0, -1, 0], "screen_area_mm": list(DISP_ACTIVE),
        "printed_parts": [
            {"file": "print_shell.stl", "name": "上壳", "material": "PLA 暖白", "support": True,
             "orientation": "底面敞口朝下（和摆在桌上时一样）；斜坡顶面的里侧要从打印床长支撑"},
            {"file": "print_base.stl", "name": "底板", "material": "PLA 暖灰", "support": False, "orientation": "贴桌的面朝下"},
            {"file": "print_bezel.stl", "name": "黑色屏框", "material": "PLA 黑", "support": False, "orientation": "正面朝下"},
            {"file": "print_mcu_clip.stl", "name": "主控压片", "material": "PLA 暖灰", "support": False, "orientation": "大平面朝下"},
            {"file": "print_test_fit.stl", "name": "试配件（第一盘先打它）", "material": "PLA 任意色", "support": False,
             "orientation": "大平面朝下", "not_in_assembly": True},
        ],
        "fasteners": [
            {"spec": "M2.5×8 沉头自攻螺丝", "qty": 4, "into": "塑料（上壳的螺丝柱）",
             "at": [P(Vector(x, y, 0)) for x, y in BOSS_SHELL], "from": [0, 0, -1], "after": "print_shell"},
            {"spec": "M2×5 盘头自攻螺丝", "qty": 4, "into": "塑料（上壳里屏的固定片）",
             "at": [P(face_pt(x, y, Z_PCB_F)) for x, y in SCREW_DISP], "from": n, "after": "display"},
            {"spec": "M2.5×6 盘头自攻螺丝", "qty": 1, "into": "塑料（底板的螺丝柱）",
             "at": [P(Vector(*CLIP_SCREW, Z_CLIP + 2))], "from": [0, 0, 1], "after": "print_mcu_clip"},
            {"spec": "双面泡棉胶 约 60×3 毫米", "qty": 2, "into": "屏框背面贴进屏框槽"},
            {"spec": "背胶硅胶脚垫 直径 8 厚 1.5", "qty": 4, "into": "底板底面"},
        ],
        "assembly_order": [
            ao("print_base", "底板", [0, 0, -1], "平放在桌上，止口朝上", {"type": "base"}, "放在桌上"),
            ao("mcu", "主控板", [0, 0, 1], "放之前 14 根线全部焊好，屏和传感器都接上", {"type": "captured"},
               "底板上的垫块、前挡、两侧挡，上面是压片，后面是上壳背墙"),
            ao("mcu_usb", "主控板上的 USB-C 口", [0, 0, 1], "焊在主控板上", {"type": "part_of", "of": "mcu"}, "主控板的一部分"),
            ao("print_mcu_clip", "主控压片", [0, 0, 1], "拧上以后主控板不再晃", {"type": "screw"}, "一颗 M2.5×6 自攻螺丝"),
            ao("th_sensor", "温湿度传感器", [0, 0, 1], "芯片一面朝背面通风槽", {"type": "captured"},
               "底板上的卡槽和挡块，上面是上壳背墙上的挡片"),
            ao("print_shell", "上壳", [0, 0, 1], "扣上以后主控和传感器封在里面；屏的线先从屏的开口穿出来",
               {"type": "screw"}, "底面四颗 M2.5×8 沉头自攻螺丝"),
            ao("display_conn", "屏背面的排线插座", n, "和屏是一体的，跟着屏一起从正面进去", {"type": "part_of", "of": "display"}, "屏的一部分"),
            ao("display", "2 寸彩屏", n, "从正面开口放进去，排线先插好", {"type": "screw"}, "四颗 M2×5 自攻螺丝拧进上壳里的固定片"),
            ao("print_bezel", "黑色屏框", n, "盖住屏的螺丝，正面只露屏", {"type": "tape"}, "背面两条双面泡棉胶"),
        ] + [ao(f"foot_{k}", "脚垫", [0, 0, -1], "最后贴", {"type": "tape"}, "自带背胶") for k in ("fr", "fl", "br", "bl")],
        "openings": [
            {"kind": "display", "part": "display", "at": P(face_pt(0, 0, Z_GLASS)), "dir": n,
             "size_mm": list(DISP_ACTIVE), "wide": [1, 0, 0]},
            {"kind": "usb_c", "part": "mcu_usb", "at": P(Vector(XM, Y_MCU_B + USB_OVERHANG, zc)), "dir": [0, 1, 0]},
            {"kind": "sensor", "part": "th_sensor", "at": P(Vector(XS, Y_SEN + AHT_CHIP[2], 9.3)), "dir": [0, 1, 0],
             "size_mm": [1.2, 3.0], "wide": [1, 0, 0]},
        ],
        "part_names": {"splice_3v3": "mcu", "splice_gnd": "mcu"},
    }
    bb = Compound(children=[lifted(v) for v in PARTS.values()]).bounding_box()
    st["size_mm"] = [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]
    (HERE / "structure.json").write_text(json.dumps(st, ensure_ascii=False, indent=1))
    kinds = {"print_shell": ("plastic", "white"), "print_base": ("plastic", "warmgray"),
             "print_mcu_clip": ("plastic", "warmgray"), "print_bezel": ("plastic", "black"),
             "display": ("screen", "black"), "display_conn": ("plastic", "conn"), "mcu": ("pcb", "pcb_black"),
             "mcu_usb": ("metal", "metal"), "th_sensor": ("pcb", "pcb_blue")}
    kinds.update({f"foot_{k}": ("rubber", "foot") for k in ("fr", "fl", "br", "bl")})
    mat = {k: {"kind": a, "color": list(COL[b])} for k, (a, b) in kinds.items()}
    (HERE / "materials.json").write_text(json.dumps(mat, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    add("print_shell", build_shell(), COL["white"])
    add("print_base", build_base(), COL["warmgray"])
    disp, conn = build_display()
    add("display", disp, COL["black"])
    add("display_conn", conn, COL["conn"])
    mcu, usb = build_mcu()
    add("mcu", mcu, COL["pcb_black"])
    add("mcu_usb", usb, COL["metal"])
    add("th_sensor", build_sensor(), COL["pcb_blue"])
    add("print_mcu_clip", build_clip(), COL["warmgray"])
    add("print_bezel", build_bezel(), COL["black"])
    for i, (x, y) in enumerate(FEET):
        add(f"foot_{['fr', 'fl', 'br', 'bl'][i]}", Cylinder(4, FOOT_H, align=(C, C, MAX)).moved(Location((x, y, 0))), COL["foot"])
    export_all()
    write_outputs()
