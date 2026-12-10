"""第 5 步 结构：小电视头·暖白（方向 A）的可打印外壳和装配体。
坐标：X 左右（+X 是机器人自己的左边），Y 前后（脸朝 -Y），Z 向上，桌面 z=0。单位毫米。
运行：python assembly.py → 导出 assembly.step / assembly.glb / print_*.stl / structure.json / materials.json
"""
import json
import math
import os

from build123d import (Axis, Box, Circle, Color, Compound, Cylinder, Ellipse, Polygon, Pos,
                       RectangleRounded, Rot, SlotCenterToCenter, export_gltf, export_step,
                       export_stl, extrude)

HERE = os.path.dirname(os.path.abspath(__file__))
BIG = 400

# ================= 参数区（外购件尺寸和出处） =================
# SG90：本体 22.8×12.2，高 22.5，耳朵总长 32.2，厚 2.5，耳朵上沿离底 18，输出轴离一端 6.1。
#   本体长宽来自零件库；耳朵、凸台、花键、舵盘尺寸按常见 SG90 图纸（猜的，到货量）。
SV_BODY = (-6.1, 16.7)      # 本体沿长度方向，轴心在 0
SV_W = 12.2
SV_H = 22.5
SV_EAR = (-10.8, 21.4, 15.5, 18.0)   # 耳朵 x0,x1,z0,z1
SV_EAR_HOLES = (-8.6, 19.2)
SV_BOSS = (5.9, 22.5, 26.0)          # 顶部凸台 半径, z0, z1
SV_SPLINE = (2.4, 26.0, 28.5)        # 花键 半径, z0, z1
# 单臂舵盘（随舵机附带，猜的）：轮毂 Φ7 高 3.5，臂长 15，厚 1.6
HORN = dict(r_hub=3.5, z0=26.3, z1=29.8, arm_len=15.0, w0=5.5, w1=4.0, t=1.6)
# 1.69 寸屏：模块 31.5×39（微雪资料页），显示区 27.97×32.63（资料页）；玻璃和板厚是猜的
LCD = dict(w=31.5, h=39.0, glass_w=30.1, glass_h=37.4, glass_t=2.0, pcb_t=1.2,
           conn=(8.0, 3.0, 4.5))      # 背面 8P 插座 宽×厚×高（猜的）
LCD_AREA = (27.97, 32.63)
# ESP32 开发板：尺寸资料里没有，按第 3 步占位 58×29，含排针厚 13（猜的，到货量）
ESP = dict(l=58.0, h=29.0, t=1.6, mod=(25.5, 18.0, 3.1), usb=(7.4, 8.94, 3.26))
# 麦克风模块：14×14（零件库），板厚 1.6、咪头 3.5×2.65×1.0（猜的）
MIC = dict(s=14.0, t=1.6, chip=(3.5, 2.65, 1.0))
# 洞洞板：底座分电板 20×30，头部分线板 18×36（第 4 步只给了约 30×40，这里按位置切小）
BASE_BRD = (20.0, 30.0, 1.6)
HEAD_BRD = (18.0, 36.0, 1.6)
CABLE_D = 4.4        # 电源线外径，商品页没写（猜的）
FOOT = (5.0, 2.0)    # 自粘硅胶脚垫 Φ10×2（猜的）

# 间隙
G_DROP = 0.4    # 外购件掉进槽里
G_LOC = 0.25    # 定位配合
M2_INSERT = 1.6   # M2 铜螺母座孔半径（Φ3.2，试件定）
M3_INSERT = 2.0   # M3 铜螺母座孔半径（Φ4.0）
M2_THRU = 1.2
M2_PILOT = 0.85   # M2 自攻底孔 Φ1.7
M3_THRU = 1.7

# ================= 总体尺寸 =================
Z_FOOT = FOOT[1]
BASE = dict(a=45, b=39, z0=Z_FOOT, z1=Z_FOOT + 37.0, r_top=4.0)
PLATE_T = 2.5
Z_PLATE_TOP = Z_FOOT + PLATE_T           # 4.5
BODY = dict(w=58, d=48, r=12, z0=BASE["z1"] + 0.8, h=42, r_top=5.0, r_bot=3.0)
BODY["z1"] = BODY["z0"] + BODY["h"]      # 81.8
Z_SPLIT = 67.0                           # 身体分缝 = 摆鳍舵机轴高
NECK_H = 5.0
HEAD = dict(w=62, h=58, d=42, r=14, f_front=2.0, f_back=3.5)
HEAD["z0"] = BODY["z1"] + NECK_H + 1.0   # 87.8
HEAD["zc"] = HEAD["z0"] + HEAD["h"] / 2  # 116.8
Y_HEAD_SPLIT = 9.0
TILT_Z = 104.5
TILT_Y = 9.0
FRONT_WALL_IN = -17.8    # 前壁内表面
COL = dict(shell=(0.93, 0.91, 0.87), accent=(0.62, 0.71, 0.63), face=(0.06, 0.06, 0.07))


# ================= 小工具 =================
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cylz(cx, cy, r, z0, z1):
    return Pos(cx, cy, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def cylx(cy, cz, r, x0, x1):
    return Pos((x0 + x1) / 2, cy, cz) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


def cyly(cx, cz, r, y0, y1):
    return Pos(cx, (y0 + y1) / 2, cz) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def zprism(sk, z0, z1):
    return Pos(0, 0, z0) * extrude(sk, amount=z1 - z0)


def fillet_z(p, r_top, r_bot):
    if r_top:
        p = p.fillet(r_top, p.edges().group_by(Axis.Z)[-1])
    if r_bot:
        p = p.fillet(r_bot, p.edges().group_by(Axis.Z)[0])
    return p


def yprism(w, h, r, y0, y1, cx, cz, f_front=0, f_back=0):
    """XZ 平面上的圆角矩形沿 Y 从 y0 拉到 y1。"""
    p = Rot(90, 0, 0) * extrude(RectangleRounded(w, h, r), amount=y1 - y0)   # y 0..-(y1-y0)
    p = Pos(cx, y1, cz) * p
    if f_front:
        p = p.fillet(f_front, p.faces().sort_by(Axis.Y)[0].edges())
    if f_back:
        p = p.fillet(f_back, p.faces().sort_by(Axis.Y)[-1].edges())
    return p


def horn_sketch(off=0.0):
    H = HORN
    r0 = H["r_hub"] + off
    tip_r = H["w1"] / 2 + off
    L = H["arm_len"] - H["w1"] / 2
    sk = Circle(r0) + Polygon((0, -(H["w0"] / 2 + off)), (L, -tip_r), (L, tip_r), (0, H["w0"] / 2 + off),
                              align=None)
    sk = sk + Pos(L, 0) * Circle(tip_r)
    return sk


def horn_local(angle):
    H = HORN
    hub = cylz(0, 0, H["r_hub"], H["z0"], H["z1"])
    arm = Rot(0, 0, angle) * zprism(horn_sketch(), H["z1"] - H["t"], H["z1"])
    h = hub + arm
    h = h - cylz(0, 0, SV_SPLINE[0], H["z0"] - 1, SV_SPLINE[2])
    h = h - cylz(0, 0, 1.1, H["z0"] - 1, H["z1"] + 1)
    return h


def horn_recess_local(angle, z0, z1):
    return Rot(0, 0, angle) * zprism(horn_sketch(0.3), z0, z1) + cylz(0, 0, HORN["r_hub"] + 0.3, z0, z1)


def sg90_local():
    b = box(SV_BODY[0], SV_BODY[1], -SV_W / 2, SV_W / 2, 0, SV_H)
    e = box(SV_EAR[0], SV_EAR[1], -SV_W / 2, SV_W / 2, SV_EAR[2], SV_EAR[3])
    for hx in SV_EAR_HOLES:
        e = e - cylz(hx, 0, 1.0, SV_EAR[2] - 1, SV_EAR[3] + 1)
    s = b + e + cylz(0, 0, SV_BOSS[0], SV_BOSS[1] - 0.5, SV_BOSS[2])
    s = s + cylz(0, 0, SV_SPLINE[0], SV_SPLINE[1] - 0.5, SV_SPLINE[2])
    # 出线口的小护套（在远离轴的一端，靠底）
    s = s + box(SV_BODY[1] - 0.5, SV_BODY[1] + 1.5, -2.0, 2.0, 2.0, 5.0)
    return s


# 每个舵机的位置：local→global
LOC_PAN = Pos(0, 0, BASE["z1"] + 0.6 - SV_BOSS[2])                 # 凸台顶 39.6
X_B_FIN = BODY["w"] / 2 - 24.8                                      # 4.2
LOC_FIN_L = Pos(X_B_FIN, -7.0, Z_SPLIT) * Rot(0, 90, 0)
LOC_FIN_R = Pos(-X_B_FIN, 7.0, Z_SPLIT) * Rot(0, 0, 180) * Rot(0, 90, 0)
X_B_TILT = -24.0
LOC_TILT = Pos(X_B_TILT, TILT_Y, TILT_Z) * Rot(0, 0, 180) * Rot(0, -90, 0)
HORN_ANG = dict(pan=0, fin_L=0, fin_R=0, tilt=180)


def g(loc, p, z=None):
    return loc * p


parts, colors, kinds = {}, {}, {}


def add(name, shape, kind, color):
    parts[name] = shape
    kinds[name] = kind
    colors[name] = color


# ================= 买来的零件 =================
for nm, loc in [("pan", LOC_PAN), ("fin_L", LOC_FIN_L), ("fin_R", LOC_FIN_R), ("tilt", LOC_TILT)]:
    add(f"sg90_{nm}", loc * sg90_local(), "plastic", (0.18, 0.38, 0.78))
    add(f"sg90_{nm}_horn", loc * horn_local(HORN_ANG[nm]), "plastic", (0.96, 0.96, 0.95))

# ---- ESP32 开发板：竖着插在底座后部，排针朝前 ----
E_Y0 = 21.0
E_Z0 = Z_PLATE_TOP + 0.6
E_ZC = E_Z0 + ESP["h"] / 2
esp = box(-ESP["l"] / 2, ESP["l"] / 2, E_Y0, E_Y0 + ESP["t"], E_Z0, E_Z0 + ESP["h"])
esp = esp + box(2.5, 2.5 + ESP["mod"][0], E_Y0 + ESP["t"] - 0.3, E_Y0 + ESP["t"] + ESP["mod"][2],
                E_ZC - ESP["mod"][1] / 2, E_ZC + ESP["mod"][1] / 2)             # 模组铁壳
esp = esp + box(-ESP["l"] / 2 - 1.0, -ESP["l"] / 2 - 1.0 + ESP["usb"][0], E_Y0 + ESP["t"] - 0.3,
                E_Y0 + ESP["t"] + ESP["usb"][2], E_ZC - ESP["usb"][1] / 2, E_ZC + ESP["usb"][1] / 2)  # USB-C
ROWS_Z = (E_Z0 + 1.3, E_Z0 + ESP["h"] - 1.3)
for rz in ROWS_Z:
    esp = esp + box(-24.13, 24.13, E_Y0 - 2.5, E_Y0 + 0.3, rz - 1.27, rz + 1.27)   # 排针塑料
    esp = esp + box(-23.5, 23.5, E_Y0 - 8.5, E_Y0 - 2.0, rz - 0.32, rz + 0.32)     # 针
for bx in (-ESP["l"] / 2 + 6.0, -ESP["l"] / 2 + 6.0):
    pass
esp = esp + box(-22.0, -18.0, E_Y0 + ESP["t"] - 0.3, E_Y0 + ESP["t"] + 1.5, E_Z0 + 4.0, E_Z0 + 7.0)   # BOOT 键
esp = esp + box(-22.0, -18.0, E_Y0 + ESP["t"] - 0.3, E_Y0 + ESP["t"] + 1.5, E_Z0 + 22.0, E_Z0 + 25.0)  # EN 键
add("esp32_devkit_wroom32e_typec", esp, "pcb", (0.08, 0.08, 0.10))

# ---- 底座分电板（洞洞板） ----
BB = dict(x0=-27.0, y0=-28.0, z0=9.0)
BB["x1"], BB["y1"], BB["z1"] = BB["x0"] + BASE_BRD[0], BB["y0"] + BASE_BRD[1], BB["z0"] + BASE_BRD[2]
BB_HOLES = [(BB["x0"] + 2, BB["y0"] + 2), (BB["x1"] - 2, BB["y0"] + 2), (BB["x0"] + 2, BB["y1"] - 2),
            (BB["x1"] - 2, BB["y1"] - 2)]
bb = box(BB["x0"], BB["x1"], BB["y0"], BB["y1"], BB["z0"], BB["z1"])
for hx, hy in BB_HOLES:
    bb = bb - cylz(hx, hy, 1.1, BB["z0"] - 1, BB["z1"] + 1)
bb = bb + box(BB["x1"] - 2.5, BB["x1"], BB["y0"] + 4, BB["y1"] - 4, BB["z1"] - 0.3, BB["z1"] + 2.5)   # 直角排针座
bb = bb + box(BB["x1"] - 1.0, BB["x1"] + 6.0, BB["y0"] + 4.5, BB["y1"] - 4.5, BB["z1"] + 0.9, BB["z1"] + 1.54)
add("misc_base_board", bb, "pcb", (0.22, 0.48, 0.28))

# ---- 电源线：从底座背面出去 ----
CAB = (16.0, Z_FOOT + 7.0)
add("typec_power_cable", cyly(CAB[0], CAB[1], CABLE_D / 2, 28.0, 48.0), "rubber", (0.08, 0.08, 0.08))

# ---- 屏幕 ----
HZ = HEAD["zc"]
PANEL_BACK = -19.4
lcd = yprism(LCD["glass_w"], LCD["glass_h"], 4.5, PANEL_BACK, PANEL_BACK + LCD["glass_t"], 0, HZ)
Y_LCD_PCB = PANEL_BACK + LCD["glass_t"]
lcd = lcd + yprism(LCD["w"], LCD["h"], 2.0, Y_LCD_PCB - 0.3, Y_LCD_PCB + LCD["pcb_t"], 0, HZ)
Y_LCD_BACK = Y_LCD_PCB + LCD["pcb_t"]
lcd = lcd + box(-LCD["conn"][0] / 2, LCD["conn"][0] / 2, Y_LCD_BACK - 0.3, Y_LCD_BACK + LCD["conn"][1],
                HZ - 15.0, HZ - 15.0 + LCD["conn"][2])
add("lcd_169_st7789v2", lcd, "screen", (0.05, 0.05, 0.06))
Y_CONN_BACK = Y_LCD_BACK + LCD["conn"][1]     # -13.2

# ---- 头部分线板：贴在屏幕背后 ----
HB_Y0 = Y_CONN_BACK
hb = box(-HEAD_BRD[0] / 2, HEAD_BRD[0] / 2, HB_Y0, HB_Y0 + HEAD_BRD[2], HZ - HEAD_BRD[1] / 2, HZ + HEAD_BRD[1] / 2)
for sx in (1, -1):
    xe = sx * HEAD_BRD[0] / 2
    hb = hb + box(min(xe, xe - sx * 2.5), max(xe, xe - sx * 2.5), HB_Y0 + HEAD_BRD[2] - 0.3,
                  HB_Y0 + HEAD_BRD[2] + 2.5, HZ - 16.5, HZ + 16.5)
    hb = hb + box(min(xe - sx * 1.0, xe + sx * 6.0), max(xe - sx * 1.0, xe + sx * 6.0),
                  HB_Y0 + HEAD_BRD[2] + 0.9, HB_Y0 + HEAD_BRD[2] + 1.54, HZ - 16.0, HZ + 16.0)
add("misc_head_board", hb, "pcb", (0.22, 0.48, 0.28))

# ---- 两个麦克风：贴在头的左右内壁，咪头朝外 ----
HEAD_IN_X = HEAD["w"] / 2 - 2.0    # 29
MIC_Z = HZ + 1.2
MIC_Y = 0.0


def mic_shape(sx):
    xw = sx * HEAD_IN_X
    chip_x0 = xw - sx * MIC["chip"][2]
    pcb_x1 = chip_x0
    pcb_x0 = pcb_x1 - sx * MIC["t"]
    m = box(min(pcb_x0, pcb_x1), max(pcb_x0, pcb_x1), MIC_Y - 7, MIC_Y + 7, MIC_Z - 7, MIC_Z + 7)
    for k in range(6):
        m = m - cylx(MIC_Y - 6.35 + k * 2.54, MIC_Z - 5.6, 0.5, min(pcb_x0, pcb_x1) - 1, max(pcb_x0, pcb_x1) + 1)
    m = m + box(min(chip_x0, xw - sx * 0.05) - 0.3 * (sx > 0), max(chip_x0, xw - sx * 0.05) + 0.3 * (sx < 0),
                MIC_Y - 1.75, MIC_Y + 1.75, MIC_Z - 1.33, MIC_Z + 1.33)
    return m, min(pcb_x0, pcb_x1), max(pcb_x0, pcb_x1)


MIC_PCB_X = {}
for nm, sx in (("L", 1), ("R", -1)):
    m, x0, x1 = mic_shape(sx)
    MIC_PCB_X[nm] = (x0, x1)
    add(f"i2s_mic_msm261_{nm}", m, "pcb", (0.10, 0.22, 0.55))

# ---- 脚垫 ----
FEET = [(24, -20), (-24, -20), (24, 20), (-24, 20)]
for i, (fx, fy) in enumerate(FEET):
    f = cylz(fx, fy, FOOT[0], 0, FOOT[1])
    f = f.fillet(0.5, f.edges().group_by(Axis.Z)[0])
    add(f"misc_foot_{i + 1}", f, "rubber", (0.20, 0.20, 0.20))

# ================= 底座 =================
B = BASE
outer = fillet_z(zprism(Ellipse(B["a"], B["b"]), B["z0"], B["z1"]), B["r_top"], 1.0)
inner = fillet_z(zprism(Ellipse(B["a"] - 2, B["b"] - 2), B["z0"] - 1, B["z1"] - 2), B["r_top"] - 2, 0)
Z_BTOP_IN = B["z1"] - 2     # 37
base = outer - inner
feat = None
# 转头舵机耳朵的两根柱（M2 自攻）
ear_top_z = LOC_PAN.position.Z + SV_EAR[3]
for hx in SV_EAR_HOLES:
    c = cylz(hx, 0, 2.4, ear_top_z, Z_BTOP_IN + 0.5)
    feat = c if feat is None else feat + c
# 开发板两侧卡槽
RAIL = dict(x0=28.4, y0=19.6, y1=24.0, z0=12.0)
for sx in (1, -1):
    r = box(min(sx * RAIL["x0"], sx * 36.5), max(sx * RAIL["x0"], sx * 36.5), RAIL["y0"], RAIL["y1"], RAIL["z0"],
            Z_BTOP_IN + 0.5)
    feat = feat + r
# 底板的 4 根螺丝柱（M3 铜螺母，从下面压入）
BCOLS = [(32.7, -20.0), (-32.7, -20.0), (37.2, 12.0), (-37.2, 12.0)]
for cx, cy in BCOLS:
    feat = feat + cylz(cx, cy, 4.0, Z_PLATE_TOP, Z_BTOP_IN + 0.5)
feat = feat & outer
base = base + feat
# 卡槽的槽（板端留 0.6，板厚两边各 0.4）
for sx in (1, -1):
    base = base - box(min(sx * RAIL["x0"] - sx * 0.5, sx * 29.6), max(sx * RAIL["x0"] - sx * 0.5, sx * 29.6),
                      E_Y0 - G_DROP, E_Y0 + ESP["t"] + G_DROP, RAIL["z0"] - 1, E_Z0 + ESP["h"] + G_DROP)
# USB-C 那头的卡槽开缺口，侧壁开插头孔
base = base - box(-34.5, -28.0, E_Y0 + ESP["t"] - 0.4, 27.5, RAIL["z0"] - 1, E_ZC + 5.1)
usb_y = E_Y0 + ESP["t"] + ESP["usb"][2] / 2
base = base - Pos(-38, usb_y, E_ZC) * Rot(0, 90, 0) * extrude(
    Pos(0, 0) * Rot(0, 0, 0) * SlotCenterToCenter(13.0 - 7.5, 7.5), amount=12, both=True)
for hx in SV_EAR_HOLES:
    base = base - cylz(hx, 0, M2_PILOT, ear_top_z - 1, Z_BTOP_IN - 1.0)
for cx, cy in BCOLS:
    base = base - cylz(cx, cy, M3_INSERT, Z_PLATE_TOP - 1, Z_PLATE_TOP + 7.0)
# 顶面：舵机凸台孔、走线弧形槽
base = base - cylz(0, 0, 6.5, Z_BTOP_IN - 1, B["z1"] + 1)
ARC_R, ARC_W = 11.5, 8.0
ring = cylz(0, 0, ARC_R + ARC_W / 2, Z_BTOP_IN - 1, B["z1"] + 1) - cylz(0, 0, ARC_R - ARC_W / 2, Z_BTOP_IN - 2, B["z1"] + 2)
wedge = Pos(0, 0, B["z1"]) * extrude(Polygon((0, 0), (40, 40), (-40, 40), align=None), amount=6, both=True)
slot = (ring & wedge)
for ang in (45, 135):
    slot = slot + cylz(ARC_R * math.cos(math.radians(ang)), ARC_R * math.sin(math.radians(ang)), ARC_W / 2,
                       Z_BTOP_IN - 1, B["z1"] + 1)
base = base - slot
# 背面电源线孔
base = base - cyly(CAB[0], CAB[1], 3.0, 25.0, 45.0)
add("print_base_shell", base, "plastic", COL["shell"])

# ---- 底板 ----
plate = zprism(Ellipse(B["a"] - 2 - G_LOC, B["b"] - 2 - G_LOC), Z_FOOT, Z_PLATE_TOP)
for hx, hy in BB_HOLES:
    plate = plate + cylz(hx, hy, 2.5, Z_PLATE_TOP - 0.5, BB["z0"])
for hx, hy in BB_HOLES:
    plate = plate - cylz(hx, hy, M2_PILOT, Z_PLATE_TOP - 0.5, BB["z0"] + 1)
for cx, cy in BCOLS:
    plate = plate - cylz(cx, cy, M3_THRU, Z_FOOT - 1, Z_PLATE_TOP + 1)
    cone = Pos(cx, cy, Z_FOOT - 0.01) * extrude(Circle(3.2), amount=1.6, taper=45)
    plate = plate - cone
add("print_base_bottom", plate, "plastic", COL["shell"])

# ================= 身体 =================
BD = BODY
b_out = fillet_z(zprism(RectangleRounded(BD["w"], BD["d"], BD["r"]), BD["z0"], BD["z1"]), BD["r_top"], BD["r_bot"])
b_in = fillet_z(zprism(RectangleRounded(BD["w"] - 4, BD["d"] - 4, BD["r"] - 2), BD["z0"] + 2.5, BD["z1"] - 2),
                BD["r_top"] - 2, BD["r_bot"] - 2)
Z_FLOOR = BD["z0"] + 2.5      # 42.3
Z_BODY_TOP_IN = BD["z1"] - 2  # 79.8
body = b_out - b_in
# --- 内部筋位（先合并再开孔） ---
bf = box(-6.5, 18.5, -5.0, 5.0, Z_FLOOR - 0.5, Z_FLOOR + 3.9)     # 转头舵盘的座
# 摆鳍舵机的托槽（下耳朵）和上壳压块（上耳朵）
EAR_X = (X_B_FIN + SV_EAR[2], X_B_FIN + SV_EAR[3])               # 19.7..22.2
LOW_EAR_Z = Z_SPLIT - SV_EAR[1]                                   # 45.6
UP_EAR_Z1 = Z_SPLIT - SV_EAR[0]                                   # 77.8
SV_LONG_END_Z = Z_SPLIT - SV_BODY[1]                              # 50.3
SV_SHORT_END_Z = Z_SPLIT - SV_BODY[0]                             # 73.1
cradles, caps = None, None
for sx, sy in ((1, -7.0), (-1, 7.0)):
    xa, xb_ = sorted((sx * (EAR_X[0] - 2.5), sx * (EAR_X[1] + 2.5)))
    ya, yb = sy - SV_W / 2 - 1.25, sy + SV_W / 2 + 1.25
    c = box(xa, xb_, ya, yb, Z_FLOOR - 0.5, SV_LONG_END_Z - 0.3)
    k = box(xa, xb_, ya, yb, SV_SHORT_END_Z + 0.3, Z_BODY_TOP_IN + 0.5)
    cradles = c if cradles is None else cradles + c
    caps = k if caps is None else caps + k
# 背面两颗螺丝的铜螺母柱（属于下壳，伸过分缝）
bcols = None
for sx in (1, -1):
    c = box(sx * 12 - 3.6, sx * 12 + 3.6, BD["d"] / 2 - 2 - 6.45, BD["d"] / 2 - 2 - G_LOC, Z_FLOOR - 0.5, Z_SPLIT + 6.0)
    bcols = c if bcols is None else bcols + c
lower = (body & box(-BIG, BIG, -BIG, BIG, -BIG, Z_SPLIT)) + ((bf + cradles) & b_out)
upper = (body & box(-BIG, BIG, -BIG, BIG, Z_SPLIT, BIG)) + (caps & b_out)
lower = lower + bcols
# 下壳开孔
lower = lower - (LOC_PAN * horn_recess_local(HORN_ANG["pan"], 20.0, HORN["z1"] + 0.3))
lower = lower - cylz(0, 0, M2_THRU, Z_FLOOR - 3, Z_FLOOR + 5)
WIRE_HOLE = (0.0, 11.5, 4.0)
lower = lower - cylz(WIRE_HOLE[0], WIRE_HOLE[1], WIRE_HOLE[2], BD["z0"] - 1, Z_FLOOR + 1)
for sx, sy in ((1, -7.0), (-1, 7.0)):
    xa, xb_ = sorted((sx * (EAR_X[0] - G_LOC), sx * (EAR_X[1] + G_LOC)))
    slot_ = box(xa, xb_, sy - SV_W / 2 - G_LOC, sy + SV_W / 2 + G_LOC, LOW_EAR_Z, SV_LONG_END_Z + 1)
    lower = lower - slot_
    slot2 = box(xa, xb_, sy - SV_W / 2 - G_LOC, sy + SV_W / 2 + G_LOC, SV_SHORT_END_Z - 1, UP_EAR_Z1 + G_LOC)
    upper = upper - slot2
    hole = cylx(sy, Z_SPLIT, SV_BOSS[0] + 0.4, sx * 24 - 6, sx * 24 + 6) if sx > 0 else cylx(sy, Z_SPLIT, SV_BOSS[0] + 0.4, -30, -18)
    lower = lower - hole
    upper = upper - hole
for sx in (1, -1):
    lower = lower - cyly(sx * 12, Z_SPLIT + 3.5, M2_INSERT, BD["d"] / 2 - 2 - 5.0, BD["d"] / 2)
    upper = upper - cyly(sx * 12, Z_SPLIT + 3.5, M2_THRU, BD["d"] / 2 - 3, BD["d"] / 2 + 1)
# 上壳：脖子的两个螺丝孔和走线孔
NECK_C = (2.0, 7.0)
NECK_SCREWS = [(-6.0, 1.0), (-6.0, 13.0)]
NECK_CH = (9.0, 13.0, 4.0, 14.0)
for nx, ny in NECK_SCREWS:
    upper = upper - cylz(nx, ny, M2_THRU, Z_BODY_TOP_IN - 1, BD["z1"] + 1)
upper = upper - box(NECK_CH[0], NECK_CH[1], NECK_CH[2], NECK_CH[3], Z_BODY_TOP_IN - 1, BD["z1"] + 1)
add("print_body_bottom", lower, "plastic", COL["shell"])
add("print_body_top", upper, "plastic", COL["shell"])

# ---- 鳍（左右同一个零件） ----
def fin_shape():
    r1, r2, d = 8.0, 4.5, 16.0
    a = math.asin((r1 - r2) / d)
    c, s = math.cos(a), math.sin(a)
    # 扁水滴改成椭圆：圆和多边形拼接会在切点留下碎边，倒圆角会失败
    sk = Pos(0, -7.0) * Ellipse(9.4, 15.5)
    t = 7.2
    f = extrude(sk, amount=t)       # 局部：z=0 是内侧面
    f = f.fillet(0.8, f.edges().group_by(Axis.Z)[0])
    f = f.fillet(2.0, f.edges().group_by(Axis.Z)[-1])
    return f, t


FIN_GAP = 0.8
fin_raw, FIN_T = fin_shape()
X_FIN_IN = BD["w"] / 2 + FIN_GAP     # 29.8


def place_fin(sx, sy):
    # 局部 (u,v,w) → 全局：u→Y, v→Z, w→±X
    f = Rot(0, 0, 90) * Rot(90, 0, 0) * fin_raw          # u→Y, v→Z, w→X
    if sx < 0:
        f = Rot(0, 0, 180) * f
    return Pos(sx * X_FIN_IN, sy, Z_SPLIT) * f


for nm, sx, sy, loc in (("L", 1, -7.0, LOC_FIN_L), ("R", -1, 7.0, LOC_FIN_R)):
    f = place_fin(sx, sy)
    f = f - (loc * horn_recess_local(0, 24.0, HORN["z1"] + 0.3))
    f = f - (loc * cylz(0, 0, SV_BOSS[0] + 0.5, 24.0, SV_BOSS[2] + 0.5))
    f = f - (loc * cylz(0, 0, M2_THRU, SV_SPLINE[2], 45))
    add(f"print_fin_{nm}", f, "plastic", COL["accent"])

# ================= 脖子 =================
nk = zprism(RectangleRounded(26, 22, 6), BD["z1"], BD["z1"] + NECK_H)
nk = Pos(NECK_C[0], NECK_C[1], 0) * nk
nk = nk.fillet(1.5, nk.edges().group_by(Axis.Z)[-1])
PLATE_X = (X_B_TILT + 28.0, X_B_TILT + 32.5)       # 4.0..8.5
pl_sk = Polygon((TILT_Y - 5, BD["z1"] + NECK_H - 0.5), (TILT_Y + 5, BD["z1"] + NECK_H - 0.5),
                (TILT_Y + 5, TILT_Z), (TILT_Y - 5, TILT_Z), align=None) + Pos(TILT_Y, TILT_Z) * Circle(5.0)
plate_n = Pos(PLATE_X[0], 0, 0) * Rot(0, 0, 90) * Rot(90, 0, 0) * extrude(pl_sk, amount=PLATE_X[1] - PLATE_X[0])
neck = nk + plate_n
neck = neck - box(NECK_CH[0], NECK_CH[1], NECK_CH[2], NECK_CH[3], BD["z1"] - 1, BD["z1"] + NECK_H + 1)
for nx, ny in NECK_SCREWS:
    neck = neck - cylz(nx, ny, M2_INSERT, BD["z1"] - 1, BD["z1"] + 4.0)
neck = neck - (LOC_TILT * horn_recess_local(HORN_ANG["tilt"], 27.0, HORN["z1"] + 0.3))
neck = neck - (LOC_TILT * cylz(0, 0, M2_THRU, SV_SPLINE[2], 40))
add("print_neck", neck, "plastic", COL["accent"])

# ================= 头 =================
H = HEAD
h_out = yprism(H["w"], H["h"], H["r"], -H["d"] / 2, H["d"] / 2, 0, HZ, H["f_front"], H["f_back"])
h_in = yprism(H["w"] - 4, H["h"] - 4, H["r"] - 2, FRONT_WALL_IN, H["d"] / 2 - 2, 0, HZ, 0, H["f_back"] - 2)
head = h_out - h_in
Z_HEAD_IN_BOT = H["z0"] + 2
Z_HEAD_IN_TOP = H["z0"] + H["h"] - 2
hf = None
# 点头舵机耳朵的上下块（前后壳各一半）
T_EAR_X = (X_B_TILT + SV_EAR[2], X_B_TILT + SV_EAR[3])           # -8.5..-6.0
T_SV_Z0 = TILT_Z + SV_BODY[0]                                     # 98.4
T_SV_Z1 = TILT_Z + SV_BODY[1]                                     # 121.2
T_EAR_Z0 = TILT_Z + SV_EAR[0]                                     # 93.7
T_EAR_Z1 = TILT_Z + SV_EAR[1]                                     # 125.9
EB_X = (T_EAR_X[0] - 2.75, T_EAR_X[1] + 2.75)
EB_Y = (TILT_Y - SV_W / 2 - 1.25, H["d"] / 2 - 1.5)
low_blk = box(EB_X[0], EB_X[1], EB_Y[0], EB_Y[1], Z_HEAD_IN_BOT - 0.5, T_SV_Z0 - 0.3)
wedge_h = T_SV_Z0 - 0.3 - Z_HEAD_IN_BOT
wedge_sk = Polygon((EB_Y[0], Z_HEAD_IN_BOT - 0.5), (EB_Y[0], T_SV_Z0 - 0.3), (EB_Y[0] - wedge_h, Z_HEAD_IN_BOT - 0.5),
                   align=None)
low_wedge = Pos(EB_X[0], 0, 0) * Rot(0, 0, 90) * Rot(90, 0, 0) * extrude(wedge_sk, amount=EB_X[1] - EB_X[0])
up_blk = box(EB_X[0], EB_X[1], Y_HEAD_SPLIT, EB_Y[1], T_SV_Z1 + 0.3, Z_HEAD_IN_TOP + 0.5)  # 只在后壳，前壳不留悬空块
hf = low_blk + low_wedge + up_blk
# 合壳螺丝柱：前壳一段压 M2 铜螺母，后壳一段是通孔
HB_POS = [(22.0, None), (-22.0, None), (21.0, None), (-21.0, None)]
corner_c_bot = HZ - (H["h"] / 2 - H["r"])
corner_c_top = HZ + (H["h"] / 2 - H["r"])
ri = H["r"] - 2
HEAD_BOSS = []
for x in (22.0, -22.0):
    z_in = corner_c_bot - math.sqrt(ri ** 2 - (abs(x) - (H["w"] / 2 - H["r"])) ** 2)
    HEAD_BOSS.append((x, z_in + 3.0))
for x in (21.0, -21.0):
    z_in = corner_c_top + math.sqrt(ri ** 2 - (abs(x) - (H["w"] / 2 - H["r"])) ** 2)
    HEAD_BOSS.append((x, z_in - 3.0))
for bx, bz in HEAD_BOSS:
    hf = hf + cyly(bx, bz, 3.5, FRONT_WALL_IN - 0.5, H["d"] / 2 - 1.5)
# 麦克风的上下导轨（从后面推进去，前端有挡头）
for sx, nm in ((1, "L"), (-1, "R")):
    x0, x1 = MIC_PCB_X[nm]
    xa, xb_ = sorted((sx * (HEAD_IN_X - 4.0), sx * (HEAD_IN_X + 0.5)))
    for zc, sgn in ((MIC_Z + 7, 1), (MIC_Z - 7, -1)):
        za, zb = sorted((zc - sgn * 1.25, zc + sgn * 2.5))
        hf = hf + box(xa, xb_, MIC_Y - 8.6, MIC_Y + 8.0, za, zb)
    hf = hf + box(xa, xb_, MIC_Y - 8.6, MIC_Y - 7.0 - G_LOC, MIC_Z - 8.25, MIC_Z + 8.25)
hf = hf & h_out
head = head + hf
# 开孔：耳朵槽
for z0, z1 in ((T_EAR_Z0, T_SV_Z0 + 1), (T_SV_Z1 - 1, T_EAR_Z1 + G_LOC)):
    head = head - box(T_EAR_X[0] - G_LOC, T_EAR_X[1] + G_LOC, TILT_Y - SV_W / 2 - G_LOC, TILT_Y + SV_W / 2 + G_LOC,
                      z0, z1)
for bx, bz in HEAD_BOSS:
    head = head - cyly(bx, bz, M2_INSERT, Y_HEAD_SPLIT - 5.5, Y_HEAD_SPLIT + 0.5)
    head = head - cyly(bx, bz, M2_THRU, Y_HEAD_SPLIT, H["d"] / 2 + 1)
for sx, nm in ((1, "L"), (-1, "R")):
    x0, x1 = MIC_PCB_X[nm]
    head = head - box(x0 - G_LOC, x1 + G_LOC, MIC_Y - 7.0 - G_LOC, MIC_Y + 9.5, MIC_Z - 7 - G_LOC, MIC_Z + 7 + G_LOC)
    # 声孔 7 个 Φ1.2
    for (u, v) in [(0, 0), (2.6, 0), (-2.6, 0), (1.3, 2.2), (-1.3, 2.2), (1.3, -2.2), (-1.3, -2.2)]:
        head = head - cylx(MIC_Y + u, MIC_Z + v, 0.6, sx * HEAD_IN_X - 2, sx * HEAD_IN_X + 4) if sx > 0 else \
            head - cylx(MIC_Y + u, MIC_Z + v, 0.6, -HEAD_IN_X - 4, -HEAD_IN_X + 2)
        if sx < 0:
            head = head
# 脸：面板座（四周 6mm 边）、台阶、显示窗
PANEL = dict(w=50.0, h=46.0, r=9.0, t=1.2)
head = head - yprism(PANEL["w"] + 0.5, PANEL["h"] + 0.5, PANEL["r"] + 0.25, -H["d"] / 2 - 1, PANEL_BACK - 0.3, 0, HZ)
head = head - Pos(0, PANEL_BACK - 0.3, HZ) * Rot(-90, 0, 0) * extrude(RectangleRounded(PANEL["w"] + 0.5, PANEL["h"] + 0.5, PANEL["r"] + 0.25), amount=2.5, taper=math.degrees(math.atan(1.0 / 1.5)))  # 斜台阶托住面板，不做平的悬空台阶
# 头底：脖子立板和走线的槽
head = head - box(PLATE_X[0] - 1.0, 14.0, -0.7, 18.7, H["z0"] - 1, Z_HEAD_IN_BOT + 1)
h_front = head & box(-BIG, BIG, -BIG, Y_HEAD_SPLIT, -BIG, BIG)
h_back = head & box(-BIG, BIG, Y_HEAD_SPLIT, BIG, -BIG, BIG)
add("print_head_front", h_front, "plastic", COL["shell"])
add("print_head_back", h_back, "plastic", COL["shell"])

# ---- 黑色脸面板（带屏幕定位框） ----
PANEL_FRONT = PANEL_BACK - PANEL["t"]      # -20.6
panel = yprism(PANEL["w"], PANEL["h"], PANEL["r"], PANEL_FRONT, PANEL_BACK, 0, HZ)
frame_o = yprism(LCD["w"] + 2 * G_DROP + 2.4, LCD["h"] + 2 * G_DROP + 2.4, 3.0, PANEL_BACK - 0.5, PANEL_BACK + 3.5, 0, HZ)
frame_i = yprism(LCD["w"] + 2 * G_DROP, LCD["h"] + 2 * G_DROP, 2.4, PANEL_BACK - 0.2, PANEL_BACK + 4.0, 0, HZ)
panel = panel + (frame_o - frame_i)
WIN = (LCD_AREA[0] + 0.6, LCD_AREA[1] + 0.6)
panel = panel - yprism(WIN[0], WIN[1], 4.0, PANEL_FRONT - 1, PANEL_BACK + 1, 0, HZ)
add("print_face_panel", panel, "plastic", COL["face"])

# ================= 检查 + 导出 =================
problems = []
for n, p in parts.items():
    ns = len(p.solids())
    if ns != 1:
        problems.append(f"{n}: {ns} 个实体")
    if not p.is_valid:
        problems.append(f"{n}: 形状无效")
print("problems:", problems)

kids = []
for n, p in parts.items():
    p.label = n
    p.color = Color(*colors[n])
    kids.append(p)
asm = Compound(children=kids, label="desk_robot")
bb_ = asm.bounding_box()
print("bbox", bb_.min, bb_.max)
export_step(asm, os.path.join(HERE, "assembly.step"))
export_gltf(asm, os.path.join(HERE, "assembly.glb"), binary=True, linear_deflection=0.05, angular_deflection=0.2)

# 每个打印件按打印摆法导出（底面贴 z=0）
PRINT_ORIENT = {
    "print_base_shell": (Rot(180, 0, 0), "顶面朝下（倒扣）"),
    "print_base_bottom": (Rot(0, 0, 0), "底面朝下"),
    "print_body_bottom": (Rot(0, 0, 0), "底面朝下，开口朝上"),
    "print_body_top": (Rot(180, 0, 0), "顶面朝下，开口朝上"),
    "print_neck": (Rot(0, 0, 0), "脖子底面朝下，立板朝上"),
    "print_head_front": (Rot(90, 0, 0), "脸朝下趴着"),
    "print_head_back": (Rot(-90, 0, 0), "背面朝下"),
    "print_face_panel": (Rot(90, 0, 0), "正面朝下"),
    "print_fin_L": (Rot(0, 90, 0), "外侧面朝下"),
    "print_fin_R": (Rot(0, -90, 0), "外侧面朝下"),
}
vol = {}
for n, (rot, _) in PRINT_ORIENT.items():
    p = rot * parts[n]
    b2 = p.bounding_box()
    p = Pos(-(b2.min.X + b2.max.X) / 2, -(b2.min.Y + b2.max.Y) / 2, -b2.min.Z) * p
    export_stl(p, os.path.join(HERE, f"{n}.stl"))
    vol[n] = round(parts[n].volume / 1000, 1)
print("printed volume cm3", vol, "sum", round(sum(vol.values()), 1))

# ---- 试件：铜螺母孔、舵机耳槽、舵盘槽、板槽 ----
tf = box(0, 72, 0, 22, 0, 3)
tf = tf + cylz(8, 11, 4.0, 2.5, 10) - cylz(8, 11, M3_INSERT, 3.0, 10.5)                  # M3 铜螺母
tf = tf + cylz(20, 11, 3.5, 2.5, 9) - cylz(20, 11, M2_INSERT, 3.0, 9.5)                  # M2 铜螺母
tf = tf + box(27, 35, 2, 20, 2.5, 9) - box(31 - 1.5 - G_LOC, 31 + 1.5 - G_LOC + 0.5, 4.65, 17.35, 4, 9.5)  # 舵机耳槽 3.0 宽
tf = tf + box(38, 58, 2, 20, 2.5, 7)
tf = tf - (Pos(41.5, 11, 7 - HORN["z1"] - 0.3 + 0.0) * horn_recess_local(0, HORN["z1"] - 2.1, HORN["z1"] + 0.31))
tf = tf - cylz(41.5, 11, M2_THRU, 0, 8)
tf = tf + box(61, 70, 2, 20, 2.5, 12) - box(61 - 1, 70 + 1, 11 - 0.8 - G_DROP, 11 + 0.8 + G_DROP, 5, 13)   # 板槽 2.4
export_stl(tf, os.path.join(HERE, "print_test_fit.stl"))

# ---- 写 materials.json ----
mats = {n: {"kind": kinds[n], "color": list(colors[n])} for n in parts}
json.dump(mats, open(os.path.join(HERE, "materials.json"), "w"), ensure_ascii=False, indent=1)

# ---- 写 _geom.json 给 structure.json 用 ----
geom = dict(
    bbox=[round(bb_.max.X - bb_.min.X, 1), round(bb_.max.Y - bb_.min.Y, 1), round(bb_.max.Z - bb_.min.Z, 1)],
    bcols=BCOLS, bb_holes=BB_HOLES, ear_holes=SV_EAR_HOLES, ear_bottom_z=LOC_PAN.position.Z + SV_EAR[2],
    pan_screw_z=Z_FLOOR + 3.9, head_boss=HEAD_BOSS, neck_screws=NECK_SCREWS, z_body_top_in=Z_BODY_TOP_IN,
    body_back_y=BD["d"] / 2, body_screw_z=Z_SPLIT + 3.5, fin_out_x=X_FIN_IN + FIN_T, tilt_screw_x=PLATE_X[1],
    vol=vol, z_plate_top=Z_PLATE_TOP, bb_top=BB["z1"], z_foot=Z_FOOT,
)
json.dump(geom, open(os.path.join(HERE, "_geom.json"), "w"), ensure_ascii=False, indent=1)
print("done")
