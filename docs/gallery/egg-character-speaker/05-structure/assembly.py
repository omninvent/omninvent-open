"""第 5 步：结构（外形方向 A：经典立蛋）。
坐标：X 左右（+X 是成品的右边，站在成品后面朝前看），Y 前后（-Y 是正面），Z 竖直向上，桌面 z=0。单位毫米。
运行：python assembly.py → 导出 assembly.step / assembly.glb / print_*.stl
"""
import math, os, json
import numpy as np
from build123d import (Box, Cylinder, Compound, Color, Edge, Face, Wire, Line, Polyline, Axis, Plane,
                       Pos, Rot, Location, Vector, revolve, extrude, export_gltf, export_step, export_stl,
                       make_face, Solid, Sphere, Cone)

HERE = os.path.dirname(os.path.abspath(__file__))

# ======================= 参数区 =======================
FOOT = 1.5          # 脚垫高（外壳底面离桌面）
WALL = 2.4          # 外壳壁厚（外观面，按 1.2 以上取 2.4）
Z_BASE = 16.0 + FOOT   # 底座和出声带的分缝高度（世界坐标）
Z_BAND = 51.0 + FOOT   # 出声带和上壳的分缝高度
TILT = 15.0         # 脸朝上仰的角度（度）
ZC0 = 96.0          # 脸中心高度（初值，按 0.4 毫米凹进量微调）
FACE_RECESS = 0.4   # 面板最浅处比外壳低多少
R_BORE = 42.0       # 脸部大孔半径（框外圈要放 M2 沉头螺丝，40.25 时壁只剩 0.1）（面板、框都从这里装进去）
CL_DROP = 0.40      # 外购件“掉进”槽里的每边间隙
CL_LOC = 0.25       # 定位配合（手能取下）的每边间隙

# 外购件尺寸（出处）
BOARD_W = 55.0      # 主控一体板长宽：猜的上限（第 2 步没查到 1.46 版尺寸，按 1.85 版官方 55×55 取上限），未验证
BOARD_T = 1.6       # 板厚：猜的（常见 1.6），未验证
BOARD_BACK = 6.4    # 板背面器件最高：猜的，未验证（和屏幕一起凑成第 3 步的 15 毫米包络）
BOARD_HOLE = 24.5   # 板四角 M2 安装孔离中心（官方页写用 M2 螺丝；孔位是猜的，未验证）
SCREEN_D = 40.0     # 屏幕玻璃外径：猜的（第 3 步占位），未验证
SCREEN_T = 7.4      # 屏幕模组厚（玻璃+显示屏）：猜的，未验证
SCREEN_AREA = 37.1  # 1.46 寸圆屏显示区直径 = 1.46×25.4（按屏幕尺寸定义算出）
RING_OD, RING_ID = 70.0, 49.0   # 灯环外径/内径：厂家页
RING_T = 3.2        # 灯环厚（板 1.6 + 灯珠 1.6）：猜的，厂家页没写，未验证
SPK_L, SPK_H, SPK_T = 70.0, 30.0, 16.0   # 喇叭：零件库 / 商品页
USBJ_W, USBJ_H, USBJ_L = 10.5, 4.0, 15.0  # USB-C 面板母座本体：猜的，未验证（型号没定）
TACT = (6.0, 6.0, 3.5, 1.5, 3.5)  # 6×6 轻触开关：长、宽、本体高、按杆伸出、按杆直径（常见规格，未验证）
FOOT_D = 9.0        # 橡胶脚垫直径：猜的（常见 Ø9×1.5 自粘脚垫）

# 颜色（第 3 步方向 A）
COL = dict(shell=(0.93, 0.91, 0.86), band=(0.60, 0.59, 0.57), plate=(0.97, 0.97, 0.96),
           accent=(0.91, 0.55, 0.33), pcb=(0.06, 0.10, 0.22), chip=(0.12, 0.12, 0.13),
           metal=(0.78, 0.78, 0.80), screen=(0.02, 0.02, 0.03), ring=(0.08, 0.08, 0.08),
           spk=(0.13, 0.13, 0.14), rubber=(0.16, 0.16, 0.16), frame=(0.90, 0.88, 0.84))

# ======================= 蛋形轮廓 =======================
def egg_points(width, top, k, r_bottom):
    phis = np.linspace(math.pi * 0.98, 0, 400)
    raw = [(math.sin(p) * (1 + k * math.cos(p)), -math.cos(p)) for p in phis]
    A = (width / 2) / max(r for r, _ in raw)
    pts = [(A * r, z) for r, z in raw]
    i0 = next(i for i, (r, z) in enumerate(pts) if r >= r_bottom)
    zb = pts[i0][1]
    h = top / (pts[-1][1] - zb)
    return [(r, (z - zb) * h) for r, z in pts[i0:]]


def spline(key_pts, t0=(1, 0), t1=(-1, 0)):
    v = [(r, 0, z) for r, z in key_pts]
    return Edge.make_spline(v, tangents=[(t0[0], 0, t0[1]), (t1[0], 0, t1[1])], scale=False)


def revolve_spline(sp):
    p0, p1 = sp.position_at(0), sp.position_at(1)
    w = Wire([sp, Line((0, 0, p1.Z), (0, 0, p0.Z)), Line((0, 0, p0.Z), (p0.X, 0, p0.Z))])
    return revolve(Face(w), Axis.Z, 360)


def offset_spline(sp, d, n=90):
    pts = []
    for u in np.linspace(0, 1, n):
        p = sp.position_at(u); t = sp.tangent_at(u)
        nx, nz = -t.Z, t.X
        L = math.hypot(nx, nz)
        pts.append((p.X + d * nx / L, p.Z + d * nz / L))
    pts[0] = (pts[0][0], sp.position_at(0).Z + d)
    end = (0.0, pts[-1][1])
    clean = [pts[0]]
    for q in pts[1:-1]:
        if q[0] > 2.5 and math.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 3:
            clean.append(q)
    clean.append(end)
    t0 = sp.tangent_at(0)
    return spline(clean, t0=(t0.X, t0.Z))


def sampler(sp, n=800):
    zs, rs = [], []
    for u in np.linspace(0, 1, n):
        p = sp.position_at(u); zs.append(p.Z + FOOT); rs.append(p.X)
    zs, rs = np.array(zs), np.array(rs)
    o = np.argsort(zs)
    return lambda z: float(np.interp(z, zs[o], rs[o]))


W_EGG, TOP_EGG = 104.0, 146.0
_pts = egg_points(W_EGG, TOP_EGG, k=0.16, r_bottom=36)
# 底边起点比第 3 步外扩到 35.5、起始切线 60 度：底部那一圈打印时不悬空（外观几乎看不出差别）
PROFILE = [(35.5, 0.0)] + [p for p in _pts if p[1] > 6][::12] + [(0.0, TOP_EGG)]
OUT_SP = spline(PROFILE, t0=(0.55, 1.0))
IN_SP = offset_spline(OUT_SP, WALL)
r_out = sampler(OUT_SP)
r_in = sampler(IN_SP)
OUTER = Pos(0, 0, FOOT) * revolve_spline(OUT_SP)
INNER = Pos(0, 0, FOOT) * revolve_spline(IN_SP)
Z_TOP = TOP_EGG + FOOT


def zslab(z0, z1, r=200):
    return Pos(0, 0, (z0 + z1) / 2) * Box(2 * r, 2 * r, z1 - z0)


def ring_rev(pts):
    """在 (r,z) 平面画多边形，绕 Z 轴转一圈。"""
    return revolve(make_face(Polyline(*[(r, 0, z) for r, z in pts], close=True)), Axis.Z, 360)


# ======================= 脸部坐标 =======================
# 局部坐标：+Z 是脸的朝外方向，+Y 是脸上的“上”，原点在面板正面中心。
T = math.radians(TILT)
N_OUT = Vector(0, -math.cos(T), math.sin(T))
V_UP = Vector(0, math.sin(T), math.cos(T))


def face_center():
    yc, zc = -30.0, ZC0
    for _ in range(30):
        ss = []
        for a in np.linspace(0, 2 * math.pi, 120, endpoint=False):
            x = R_BORE * math.cos(a)
            base = Vector(x, yc, zc) + V_UP * (R_BORE * math.sin(a))
            lo, hi = -40.0, 40.0
            for _ in range(40):
                m = (lo + hi) / 2
                p = base + N_OUT * m
                inside = (p.X ** 2 + p.Y ** 2) < r_out(p.Z) ** 2
                lo, hi = (m, hi) if inside else (lo, m)
            ss.append(lo)
        d = min(ss) - FACE_RECESS
        if abs(d) < 0.01:
            break
        yc += N_OUT.Y * d; zc += N_OUT.Z * d
    return yc, zc


FYC, FZC = face_center()
FACE_LOC = Pos(0, FYC, FZC) * Rot(90 - TILT, 0, 0)


def F(shape):
    """局部脸部坐标 → 世界坐标。"""
    return FACE_LOC * shape


def cyl_w(r, w0, w1, x=0.0, y=0.0):
    """局部坐标里沿 +Z（脸朝外方向）的圆柱，从 w0 到 w1。"""
    return Pos(x, y, (w0 + w1) / 2) * Cylinder(r, w1 - w0)


# ======================= 外壳三件 =======================
SHELL = OUTER - INNER
# 顶部按键：竖管 + 两个固定耳，按键孔 Ø12.6。蛋顶尖点上的布尔运算要在切件之前做，否则会坏。
Z_SW0 = 138.0       # 按键开关底面高度
TUBE_R = 9.75       # 按键管内半径
ktube = Pos(0, 0, (Z_SW0 + Z_TOP) / 2) * Cylinder(TUBE_R + 2.4, Z_TOP - Z_SW0)
for sx in (-1, 1):
    ktube = ktube + Pos(sx * 13.5, 0, Z_SW0 + 1.5) * Cylinder(3.0, 3.0) + Pos(sx * 11.5, 0, Z_SW0 + 1.5) * Box(4, 4, 3.0)
SHELL = SHELL - Pos(0, 0, Z_TOP) * Cylinder(6.3, 14)
SHELL = SHELL + ((ktube - Pos(0, 0, Z_SW0 + 15) * Cylinder(TUBE_R, 40)) & OUTER)
for sx in (-1, 1):
    SHELL = SHELL - Pos(sx * 13.5, 0, Z_SW0 + 1.5) * Cylinder(0.85, 4.0)
# 背面 5 条竖的散热缝（主控板背后），上下两头 45° 尖顶
for i in range(5):
    hw, hh = 1.1, 8.0
    pts = [(0, -hh), (hw, -hh + hw), (hw, hh - hw), (0, hh), (-hw, hh - hw), (-hw, -hh + hw)]
    v = extrude(make_face(Polyline(*[(x, z, 0) for x, z in pts], close=True)), 6, both=True).rotate(Axis.X, 90)
    SHELL = SHELL - Pos(-12 + 6 * i, r_out(92) - 1, 92) * v
GROOVE = 0.6   # 分缝处只在下面那件的上外沿倒 0.6 斜角，看起来是一道细缝，打印不悬空


def seam_chamfer(z):
    ro = r_out(z)
    return ring_rev([(ro - GROOVE, z + 0.01), (ro + 2, z + 0.01), (ro + 2, z - GROOVE - 2.0)])


base_shell = (SHELL & zslab(-1, Z_BASE)) - seam_chamfer(Z_BASE)
band_shell = (SHELL & zslab(Z_BASE, Z_BAND)) - seam_chamfer(Z_BAND)
top_shell = SHELL & zslab(Z_BAND, Z_TOP + 5)

# ======================= 零件表 =======================
PARTS = {}      # 名字 → (形状, 颜色)


def add(name, shape, color):
    PARTS[name] = (shape, color)


add("print_base", base_shell, COL["shell"])
add("print_band", band_shell, COL["band"])
add("print_top_shell", top_shell, COL["shell"])

# ======================= 买来的零件 =======================
# 脸部叠层（局部 w，0 = 面板正面，负数往里）：
W_PANEL = (-2.0, 0.0)          # 导光面板
W_FRAME = (-8.2, -2.0)         # 脸部框（灯环槽深到 -5.4）
W_POCKET = -5.4
W_RING = (W_POCKET, W_POCKET + RING_T)   # 灯环，灯珠朝前
W_SCREEN = (-8.2, -0.8)        # 屏幕模组，玻璃比面板低 0.8
W_PCB = (-8.2 - BOARD_T, -8.2) # 主控板
W_BACK = W_PCB[0] - BOARD_BACK # 板背面器件最远处


def main_board_shape():
    hb = BOARD_W / 2
    w0, w1 = W_PCB
    pcb = Pos(0, 0, (w0 + w1) / 2) * Box(BOARD_W, BOARD_W, BOARD_T)
    pcb = pcb.fillet(2.0, pcb.edges().filter_by(Axis.Z))
    for sx in (-1, 1):
        for sy in (-1, 1):
            pcb = pcb - cyl_w(1.1, w0 - 1, w1 + 1, sx * BOARD_HOLE, sy * BOARD_HOLE)
    # 背面：主控芯片、存储、音频芯片（尺寸按常见封装，示意）
    chip = Pos(-6, 4, w0 - 0.45) * Box(7, 7, 0.9)
    psram = Pos(8, 6, w0 - 0.5) * Box(6, 5, 1.0)
    audio = Pos(-8, -12, w0 - 0.5) * Box(5, 5, 1.0)
    # USB-C 口：在下边缘、板背面，口朝下（位置是猜的）
    usb = Pos(0, -hb + 3.2, w0 - 1.6) * Box(8.9, 7.4, 3.2)
    usb_hole = Pos(0, -hb - 0.5, w0 - 1.6) * Box(7.0, 3.0, 1.6)
    # 排针（1×8，2.54 间距）在上边缘背面，针朝后
    hdr = Pos(0, hb - 4.0, w0 - 1.25) * Box(20.3, 2.5, 2.5)
    pins = [Pos(-8.89 + i * 2.54, hb - 4.0, w0 - 2.5 - 1.9) * Box(0.64, 0.64, 3.8) for i in range(8)]
    # 喇叭插座
    spk = Pos(18, -14, w0 - 2.0) * Box(6, 4.5, 4.0)
    parts = [pcb, chip, psram, audio, usb - usb_hole, hdr, spk] + pins
    sh = parts[0]
    for p in parts[1:]:
        sh = sh + p
    return sh


def screen_shape():
    w0, w1 = W_SCREEN
    lcd = cyl_w(SCREEN_D / 2, w0, w1 - 0.7)
    glass = cyl_w(SCREEN_D / 2, w1 - 0.8, w1)
    glass = glass.fillet(0.4, glass.edges().sort_by(Axis.Z)[-1:])
    return lcd + glass


def ring_shape():
    w0 = W_RING[0]
    pcb = cyl_w(RING_OD / 2, w0, w0 + 1.6) - cyl_w(RING_ID / 2, w0 - 1, w0 + 3)
    sh = pcb
    rm = (RING_OD + RING_ID) / 4
    for i in range(16):
        a = 2 * math.pi * i / 16
        sh = sh + Pos(rm * math.cos(a), rm * math.sin(a), w0 + 1.6 + 0.8) * Box(5, 5, 1.6)
    return sh


add("main_board", F(main_board_shape()), COL["pcb"])
add("main_board_screen", F(screen_shape()), COL["screen"])
add("led_ring", F(ring_shape()), COL["ring"])

# 喇叭：竖放在底座的槽里，出声面朝前，对着出声带
SPK_Y0, SPK_Z0 = -21.5, Z_BASE + 3.0
spk_body = Pos(0, SPK_Y0 + SPK_T / 2, SPK_Z0 + SPK_H / 2) * Box(SPK_L, SPK_T, SPK_H)
spk_body = spk_body.fillet(1.5, spk_body.edges().filter_by(Axis.Y))
spk_cone = Pos(0, SPK_Y0 - 0.5, SPK_Z0 + SPK_H / 2) * Rot(90, 0, 0) * Cylinder(12.5, 1.0)
spk_body = spk_body - Pos(0, SPK_Y0 + 0.4, SPK_Z0 + SPK_H / 2) * Rot(90, 0, 0) * Cylinder(13.5, 1.0)
add("speaker", spk_body + Pos(0, 1.4, 0) * spk_cone, COL["spk"])

# USB-C 面板母座：在底座背面偏右，口朝后
USB_X, USB_Z = 14.0, 10.5
_yw = math.sqrt((r_in(USB_Z + USBJ_H / 2) - 0.6) ** 2 - (USB_X + USBJ_W / 2) ** 2)
USB_Y1 = _yw - 0.3
usb_j = Pos(USB_X, USB_Y1 - USBJ_L / 2, USB_Z) * Box(USBJ_W, USBJ_L, USBJ_H)
usb_j = usb_j - Pos(USB_X, USB_Y1, USB_Z) * Box(8.9, 6.0, 3.2)
add("misc_usb_jack", usb_j, COL["metal"])

# 顶部按键开关（6×6 轻触开关）
Z_SW0 = 138.0
tl, tw, th, tp, td = TACT
sw = Pos(0, 0, Z_SW0 + th / 2) * Box(tl, tw, th) + Pos(0, 0, Z_SW0 + th + tp / 2) * Cylinder(td / 2, tp)
add("misc_tact_switch", sw, COL["chip"])

# 橡胶脚垫 ×4
for j in range(4):
    a = math.radians(45 + 90 * j)
    add(f"misc_foot_{j+1}", Pos(25 * math.cos(a), 25 * math.sin(a), FOOT / 2) * Cylinder(FOOT_D / 2, FOOT),
        COL["rubber"])

# ======================= 固定：底座 =======================
POSTS = [(-29.0, 0.0), (29.0, 0.0), (0.0, 29.0)]   # 左、右、后 三根长柱
Z_FLOOR = FOOT + WALL
Z_POST_TOP = Z_BAND - 0.25
Z_HEAD = 7.4        # M3 沉头螺丝头顶面的高度（沉头座）
fix = None


def u(a, b):
    return b if a is None else a + b


for (px, py) in POSTS:
    post = Pos(px, py, (Z_FLOOR - 0.5 + Z_POST_TOP) / 2) * Cylinder(4.5, Z_POST_TOP - Z_FLOOR + 0.5)
    post = post + Pos(px, py, (FOOT + 10) / 2) * Cylinder(6.0, 10 - FOOT)
    a = math.atan2(py, px)
    r_fin = r_in(Z_BASE + 0.5) - 0.35      # 定位筋：顶住出声带下沿的内壁
    fin_len = r_fin - 33.0
    fin = Pos(0, 0, (FOOT + 30) / 2) * Rot(0, 0, math.degrees(a)) * Pos(33.0 + fin_len / 2, 0, 0) * \
        Box(fin_len, 2.0, 30 - FOOT)
    fix = u(fix, post + fin)
# 喇叭槽：前后两块托板 + 挡边 + 两端挡块（喇叭从上面放进去）
fix = fix + Pos(0, -20.05, (FOOT + SPK_Z0 - 0.2) / 2) * Box(40, 5.1, SPK_Z0 - 0.2 - FOOT)
fix = fix + Pos(0, -22.25, (FOOT + 24.5) / 2) * Box(40, 0.9, 24.5 - FOOT)
fix = fix + Pos(0, -7.0, (FOOT + SPK_Z0 - 0.2) / 2) * Box(40, 4.0, SPK_Z0 - 0.2 - FOOT)
fix = fix + Pos(0, -4.25, (FOOT + 24.5) / 2) * Box(40, 1.5, 24.5 - FOOT)
# 正前方一条定位筋，管住出声带往后挪（左右后三根柱子上的筋管其余方向）
fix = fix + Pos(0, -(r_fin + 22.0) / 2, (FOOT + 28) / 2) * Box(2.0, r_fin - 22.0, 28 - FOOT)
# 喇叭左右不加挡块：出声带内壁离喇叭两角约 0.5 毫米，就是左右的挡边（挡块会挡住出声带往下套）
# USB 母座托架：下面一块垫，两边两堵墙
uy0 = USB_Y1 - USBJ_L
fix = fix + Pos(USB_X, (uy0 + USB_Y1) / 2 + 1, (FOOT + USB_Z - USBJ_H / 2) / 2) * \
    Box(USBJ_W + 4.8, USBJ_L + 2, USB_Z - USBJ_H / 2 - FOOT)
for sx in (-1, 1):
    fix = fix + Pos(USB_X + sx * (USBJ_W / 2 + CL_DROP + 1.0), (uy0 + USB_Y1) / 2 + 1, (FOOT + USB_Z + 2) / 2) * \
        Box(2.0, USBJ_L + 2, USB_Z + 2 - FOOT)
base_p = PARTS["print_base"][0] + (fix & OUTER)
# 开孔：三颗 M3 沉头螺丝的通孔（底面进，Ø6.8 让位孔 + 90° 沉头锥 + Ø3.4 通孔）
for (px, py) in POSTS:
    base_p = base_p - Pos(px, py, (FOOT + Z_POST_TOP) / 2) * Cylinder(1.7, Z_POST_TOP - FOOT + 2)
    base_p = base_p - Pos(px, py, (Z_HEAD - 0.6 + FOOT - 1) / 2) * Cylinder(3.4, Z_HEAD - 0.6 - FOOT + 1)
    base_p = base_p - Pos(px, py, Z_HEAD - 0.6) * Cone(3.4, 1.7, 1.7, align=None).moved(Location((0, 0, 0.85)))
# USB 插口：八边形，顶边平段 9 毫米（不超过 10 毫米搭桥），斜边 45°
oct_pts = [(-4.5, -3.25), (4.5, -3.25), (6.25, -1.5), (6.25, 1.5), (4.5, 3.25), (-4.5, 3.25), (-6.25, 1.5), (-6.25, -1.5)]
usb_cut = Pos(USB_X, USB_Y1 + 10, USB_Z) * Rot(90, 0, 0) * extrude(make_face(Polyline(*[(x, z, 0) for x, z in oct_pts], close=True)), 12, both=True)
base_p = base_p - usb_cut
assert len(base_p.solids()) == 1, len(base_p.solids())
PARTS["print_base"] = (base_p, COL["shell"])

# ======================= 固定：上壳 =======================
top_p = PARTS["print_top_shell"][0]
BOSS_H = 9.0
bw = None
for (px, py) in POSTS:
    a = math.atan2(py, px)
    boss = Pos(px, py, Z_BAND + BOSS_H / 2) * Cylinder(4.5, BOSS_H)
    web = Pos(0, 0, Z_BAND + BOSS_H / 2) * Rot(0, 0, math.degrees(a) + 2) * Pos(29 + 12, 0, 0) * Box(24, 2.4, BOSS_H)
    bw = u(bw, boss + web)
top_p = top_p + (bw & OUTER)
# 脸部：一圈筒壁 + 三个固定耳（左、右、上）
W_LUG = (W_FRAME[0] - 3.0, W_FRAME[0])
tube = cyl_w(R_BORE + 2.4, W_LUG[0], 60) - cyl_w(R_BORE - 0.8, W_LUG[0] - 1, 61)
# 按键正下方那一柱（按键帽、开关、托片的投影）不许有筒壁，否则上壳盖下来时会扫到按键
KEY_COL = Pos(0, 0, (Z_BAND + Z_SW0) / 2) * (Cylinder(10.5, Z_SW0 - Z_BAND) + Box(35, 9, Z_SW0 - Z_BAND))
top_p = top_p + ((F(tube) & OUTER & zslab(Z_BAND, Z_TOP + 5)) - KEY_COL)
top_p = top_p - F(cyl_w(R_BORE, W_LUG[0] - 0.5, 70))
LUG_ANG = (0, 180)   # 左右两个；上方的耳会落在按键正下方，去掉
R_SCREW = 38.6
for ang in LUG_ANG:
    lug = Rot(0, 0, ang) * Pos(30 + (R_BORE + 1.0 - 30) / 2, 0, (W_LUG[0] + W_LUG[1]) / 2) * Box(R_BORE + 1.0 - 30, 8, 3.0)
    top_p = top_p + F(lug)
    a = math.radians(ang)
    top_p = top_p - F(cyl_w(0.85, W_LUG[0] - 0.5, W_LUG[1] + 0.5, R_SCREW * math.cos(a), R_SCREW * math.sin(a)))
# 热熔铜螺母座：Ø4.0 深 6.5（从分缝面往上）
for (px, py) in POSTS:
    top_p = top_p - Pos(px, py, Z_BAND + 6.5 / 2 - 0.5) * Cylinder(2.0, 7.5)
assert len(top_p.solids()) == 1 and top_p.volume > 60000, top_p.volume
PARTS["print_top_shell"] = (top_p, COL["shell"])

# ======================= 小打印件 =======================
panel = cyl_w(R_BORE - CL_LOC, *W_PANEL) - cyl_w(SCREEN_D / 2 + CL_DROP, -5, 5)
add("print_face_panel", F(panel), COL["plate"])

frame = cyl_w(R_BORE - CL_LOC, *W_FRAME)
frame = frame - cyl_w(RING_OD / 2 + CL_DROP, W_POCKET, 5)          # 灯环槽
frame = frame - cyl_w(SCREEN_D / 2 + 1.0, -20, 5)                  # 屏幕过孔
frame = frame - Pos(0, 31.0, 0) * Box(8, 4, 30)                      # 灯环出线口（上方）
for sx in (-1, 1):
    for sy in (-1, 1):   # 主控板四颗 M2 自攻螺丝的底孔（从背面进，盲孔深 2.6）
        frame = frame - cyl_w(0.8, W_FRAME[0] - 0.5, W_FRAME[0] + 2.6, sx * BOARD_HOLE, sy * BOARD_HOLE)
for ang in LUG_ANG:      # 三颗 M2 沉头螺丝：Ø2.4 通孔 + 90° 沉头
    a = math.radians(ang)
    x, y = R_SCREW * math.cos(a), R_SCREW * math.sin(a)
    frame = frame - cyl_w(1.2, W_FRAME[0] - 1, W_FRAME[1] + 1, x, y)
    frame = frame - Pos(x, y, W_FRAME[1] - 0.35) * Cone(1.2, 2.0, 0.8)
add("print_face_frame", F(frame), COL["frame"])

cap = Pos(0, 0, Z_SW0 + TACT[2] + TACT[3] + 0.2 + 2.5) * Cylinder(6.0, 5.0)
cap = cap.fillet(1.0, cap.edges().sort_by(Axis.Z)[-1:])
Z_CAP0 = Z_SW0 + TACT[2] + TACT[3] + 0.2
cap = cap + Pos(0, 0, Z_CAP0 + 0.5) * Cylinder(8.4, 1.0)
add("print_button", cap, COL["accent"])

holder = Pos(0, 0, Z_SW0 - 0.75) * Cylinder(TUBE_R - CL_LOC, 1.5)
for sx in (-1, 1):
    holder = holder + Pos(sx * 13.5, 0, Z_SW0 - 0.75) * Cylinder(3.0, 1.5) + Pos(sx * 11.0, 0, Z_SW0 - 0.75) * Box(5, 6, 1.5)
    holder = holder - Pos(sx * 13.5, 0, Z_SW0 - 0.75) * Cylinder(1.2, 3)
for sx in (-1, 1):
    for sy in (-1, 1):   # 开关四只脚的穿线孔
        holder = holder - Pos(sx * 3.25, sy * 2.25, Z_SW0 - 0.75) * Cylinder(0.6, 3)
add("print_button_holder", holder, COL["frame"])

# ======================= 开孔：出声缝、散热缝 =======================
def slot_y(w, h, depth):
    """沿 Y 方向穿透的竖缝，上下两头削成 45° 尖顶（打印时不用搭桥）。"""
    hw = w / 2
    pts = [(0, -h / 2), (hw, -h / 2 + hw), (hw, h / 2 - hw), (0, h / 2), (-hw, h / 2 - hw), (-hw, -h / 2 + hw)]
    return extrude(make_face(Polyline(*[(x, z, 0) for x, z in pts], close=True)), depth / 2, both=True).rotate(Axis.X, 90)


band_p = PARTS["print_band"][0]
N_SLOT = 48
ZS0, ZS1 = Z_BASE + 4.0, Z_BAND - 4.0
cut = None
for j in range(N_SLOT):
    a = 360 * j / N_SLOT + 360 / N_SLOT / 2
    c = Rot(0, 0, a) * Pos(0, -r_out((ZS0 + ZS1) / 2) + 0.5, (ZS0 + ZS1) / 2) * slot_y(1.6, ZS1 - ZS0, 14)
    cut = u(cut, c)
band_p = band_p - cut
PARTS["print_band"] = (band_p, COL["band"])


# ======================= 配合试件（第一盘先打它） =======================
tf = Pos(0, 0, 5) * Box(56, 22, 10)
tf = tf - Pos(-22, 0, 10 - 3.25 + 0.01) * Cylinder(2.0, 6.5)        # M3 热熔铜螺母座 Ø4.0 深 6.5（从顶面）
tf = tf - Pos(-12, 0, 5) * Cylinder(1.7, 12)                           # M3 通孔 Ø3.4
tf = tf - Pos(-12, 0, 2.0) * Cylinder(3.4, 4.0)                        # M3 沉头让位孔（试件只测孔径）
tf = tf - Pos(-4, -5, 7) * Cylinder(0.85, 6.5) - Pos(-4, 5, 7) * Cylinder(0.8, 6.5)   # M2 自攻底孔 Ø1.7 / Ø1.6
tf = tf - Pos(13, 0, 5 + 2.5) * Box(SPK_T + 2 * CL_DROP, 30, 5.01)    # 喇叭槽宽 16.8
tf = tf - Pos(0, -11, 6.5) * Box(USBJ_W + 2 * CL_DROP, 4, 7.01)       # USB 母座托架宽
PARTS_TEST = {"print_test_fit": tf}

# ======================= 收尾：螺丝位置、structure.json、materials.json =======================
def fw(x, y, w):
    p = (FACE_LOC * Pos(x, y, w)).position
    return [round(p.X, 2), round(p.Y, 2), round(p.Z, 2)]


NV = [0, round(N_OUT.Y, 4), round(N_OUT.Z, 4)]
NB = [0, -NV[1], -NV[2]]
FASTENERS = [
    {"spec": "M3×5.7 热熔铜螺母（外径约 4.6，滚花）", "qty": 3, "into": "上壳分缝面上的三个螺丝柱，烙铁压入",
     "at": [[px, py, Z_BAND] for px, py in POSTS], "from": [0, 0, -1], "after": "print_top_shell"},
    {"spec": "M3×50 内六角沉头螺丝（ISO 10642）", "qty": 3, "into": "穿过底座的长柱，拧进上壳的热熔铜螺母",
     "at": [[px, py, Z_HEAD] for px, py in POSTS], "from": [0, 0, -1], "after": "print_top_shell"},
    {"spec": "M2×5 盘头自攻螺丝", "qty": 2, "into": "按键托片 → 上壳按键管两侧的耳（塑料）",
     "at": [[sx * 13.5, 0, Z_SW0 - 1.5] for sx in (-1, 1)], "from": [0, 0, -1], "after": "print_button_holder"},
    {"spec": "M2×4 盘头自攻螺丝", "qty": 4, "into": "主控板四角 → 脸部框背面（塑料，孔位是猜的）",
     "at": [fw(sx * BOARD_HOLE, sy * BOARD_HOLE, W_PCB[0]) for sx in (-1, 1) for sy in (-1, 1)],
     "from": NB, "after": "print_face_frame"},
    {"spec": "M2×10 沉头自攻螺丝", "qty": 2, "into": "脸部框 → 上壳脸部大孔里的三个固定耳（塑料）",
     "at": [fw(R_SCREW * math.cos(math.radians(a)), R_SCREW * math.sin(math.radians(a)), W_FRAME[1]) for a in LUG_ANG],
     "from": NV, "after": "print_face_frame"},
    {"spec": "环形双面胶（泡棉型，厚约 0.2，内径 72 外径 83）", "qty": 1, "into": "导光面板贴在脸部框外圈"},
    {"spec": "泡棉双面胶 10×20", "qty": 2, "into": "喇叭底面贴在底座的喇叭槽里"},
    {"spec": "热熔胶", "qty": 1, "into": "USB-C 母座固定在底座托架里"},
]

ORDER = [
    ("print_base", "底座", [0, 0, 1], "放在桌上，三根长柱朝上", None),
    ("misc_foot_1", "脚垫（左前）", [0, 0, -1], "", "自带背胶"),
    ("misc_foot_2", "脚垫（右前）", [0, 0, -1], "", "自带背胶"),
    ("misc_foot_3", "脚垫（右后）", [0, 0, -1], "", "自带背胶"),
    ("misc_foot_4", "脚垫（左后）", [0, 0, -1], "", "自带背胶"),
    ("misc_usb_jack", "底座背面的 USB-C 插口", [0, 0, 1], "套上出声带以后就够不着它的胶点了", "托架两边夹住 + 热熔胶"),
    ("print_band", "出声带（灰色有竖缝的环）", [0, 0, 1], "USB 插口被围住", "上下被底座和上壳夹住，四条定位筋管住前后左右"),
    ("speaker", "喇叭", [0, 0, 1], "", "前后挡边 + 两块泡棉双面胶，左右靠出声带内壁挡住"),
    ("print_button_holder", "顶部按键的托片", [0, 0, 1], "", "两颗 M2×5 自攻螺丝（实际在上壳里先装好）"),
    ("misc_tact_switch", "顶部按键开关", [0, 0, 1], "", "夹在托片和按键帽之间"),
    ("print_button", "顶部橙色按键帽", [0, 0, 1], "", "凸缘卡在壳里面，掉不出去"),
    ("print_top_shell", "上壳（米白蛋壳）", [0, 0, 1], "出声带、喇叭被封住；之后只能从脸部大孔往里够", "三颗 M3×50 沉头螺丝从底面拧进铜螺母"),
    ("main_board", "主控板（脸后面那块板）", NV, "", "四颗 M2×4 自攻螺丝拧在脸部框背面"),
    ("main_board_screen", "圆屏", NV, "", "是主控板的一部分，随板子一起装"),
    ("print_face_frame", "脸部框", NV, "主控板和所有插头被封住", "两颗 M2×10 沉头自攻螺丝（左右各一）"),
    ("led_ring", "灯环", NV, "", "放进脸部框的槽里，前面被导光面板压住"),
    ("print_face_panel", "正面导光面板", NV, "灯环和框上的螺丝被盖住", "环形双面胶"),
]


def write_json(size):
    printed = [
        {"file": "print_base.stl", "name": "底座", "material": "PLA 米白", "support": False, "orientation": "底面朝下"},
        {"file": "print_band.stl", "name": "出声带", "material": "PLA 灰色", "support": False, "orientation": "小口（下沿）朝下"},
        {"file": "print_top_shell.stl", "name": "上壳", "material": "PLA 米白", "support": True,
         "orientation": "分缝面朝下（开口朝下）；支撑只从打印床长，从下面大开口拆"},
        {"file": "print_face_panel.stl", "name": "正面导光面板", "material": "PETG 半透明白（磨砂）", "support": False, "orientation": "正面朝下"},
        {"file": "print_face_frame.stl", "name": "脸部框", "material": "PLA 米白", "support": False, "orientation": "背面朝下，灯环槽朝上"},
        {"file": "print_button.stl", "name": "顶部按键帽", "material": "PLA 橙色", "support": False, "orientation": "凸缘朝下"},
        {"file": "print_button_holder.stl", "name": "按键托片", "material": "PLA", "support": False, "orientation": "平放"},
        {"file": "print_test_fit.stl", "name": "配合试件（第一盘先打它）", "material": "PLA", "support": False, "orientation": "平放"},
    ]
    st = {
        "size_mm": size, "front": [0, -1, 0],
        "screen_area_mm": [SCREEN_AREA, SCREEN_AREA],
        "printed_parts": printed, "fasteners": FASTENERS,
        "assembly_order": [dict(name=n, label=l, **{"from": f}, note=no, **({"held_by": h} if h else {}))
                           for n, l, f, no, h in ORDER],
    }
    json.dump(st, open(os.path.join(HERE, "structure.json"), "w"), ensure_ascii=False, indent=1)
    kinds = {"print_band": "plastic", "print_face_panel": "plastic", "main_board": "pcb", "main_board_screen": "screen",
             "led_ring": "led", "speaker": "plastic", "misc_usb_jack": "metal", "misc_tact_switch": "plastic"}
    mat = {}
    for nm, (_, c) in PARTS.items():
        k = kinds.get(nm, "rubber" if nm.startswith("misc_foot") else "plastic")
        mat[nm] = {"kind": k, "color": [round(x, 3) for x in c]}
    json.dump(mat, open(os.path.join(HERE, "materials.json"), "w"), ensure_ascii=False, indent=1)
    assert set(n for n, *_ in ORDER) == set(PARTS), set(PARTS) ^ set(n for n, *_ in ORDER)


# ======================= 导出 =======================
# 每个打印件按打印时的摆法单独导出（底面贴 z=0）。值：把装配位置变成打印摆法的变换。
PRINT_POSE = {
    "print_base": lambda s: s,
    "print_band": lambda s: s,
    "print_top_shell": lambda s: s,                                        # 分缝面朝下，开口朝下
    "print_face_panel": lambda s: Rot(180, 0, 0) * (FACE_LOC.inverse() * s),  # 正面朝下（正面最光滑）
    "print_face_frame": lambda s: FACE_LOC.inverse() * s,                  # 背面朝下，灯环槽朝上
    "print_button": lambda s: s,                                           # 凸缘朝下
    "print_button_holder": lambda s: s,                                    # 平放
}


def export_all(stl=True):
    kids = []
    for nm, (s, c) in PARTS.items():
        s = s if isinstance(s, (Solid, Compound)) else s
        s.label = nm
        s.color = Color(*c)
        kids.append(s)
    comp = Compound(children=kids, label="egg_ai_speaker")
    export_step(comp, os.path.join(HERE, "assembly.step"))
    export_gltf(comp, os.path.join(HERE, "assembly.glb"), binary=True,
                linear_deflection=0.05, angular_deflection=0.2)
    if stl:
        for nm, f in PRINT_POSE.items():
            if nm not in PARTS:
                continue
            s = f(PARTS[nm][0])
            bb = s.bounding_box()
            s = Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * s
            export_stl(s, os.path.join(HERE, nm + ".stl"))
        for nm, s in PARTS_TEST.items():
            export_stl(s, os.path.join(HERE, nm + ".stl"))
    bb = comp.bounding_box()
    return [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]


if __name__ == "__main__":
    size = export_all()
    write_json(size)
    print("size", size, "face", round(FYC, 2), round(FZC, 2))
    for nm, (s, _) in PARTS.items():
        print(nm, round(s.volume, 0), s.is_valid)
