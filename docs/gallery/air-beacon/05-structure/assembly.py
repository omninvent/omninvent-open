"""第 5 步 结构：方向 A 圆角方塔，能打印、装得进去的外壳。
坐标：x 左右（宽），y 前后（-y 是正面），z 竖直（桌面 z=0）。单位毫米。
运行：python assembly.py  → assembly.step / assembly.glb / print_*.stl
"""
import math
from pathlib import Path
from build123d import *

OUT = Path(__file__).parent
C = (Align.CENTER, Align.CENTER, Align.MIN)

# ---------------- 外购件尺寸（出处） ----------------
OLED = (40.5, 37.5, 5.0)      # 微雪 1.3寸 OLED(B)：40.5×37.5 商品页；厚 5 是猜的（预留）
OLED_VIEW = (29.42, 14.7)     # 显示区，商品页；位置按模块正中，猜的
RING_OD, RING_ID, RING_T = 47.0, 26.0, 3.5  # 灯环外径/内径 零售页（另一家写外径 46）；厚 3.5 猜的（含灯珠）
MCU = (18.0, 23.5, 8.0)       # ESP32-C3-Zero 18×23.5 板子资料（另一处写 17×24）；厚 8 猜的（含 USB-C 座）
CO2 = (32.0, 8.0, 27.0)       # STCC4 模块 32×27×8 全是猜的（商品页没写，按同类模块预留）
LIGHT = (30.0, 20.0, 6.0)     # 光线模块 30×20 商品页；厚 6 猜的
PWR = (30.0, 20.0, 10.0)      # 自己做的洞洞板分线板 约 30×20（第 4 步定），高 10 含电容，猜的
FOOT_D, FOOT_H = 8.0, 2.0     # 自粘硅胶脚垫，猜的常见规格

# ---------------- 外形与配合参数 ----------------
W, D, R = 66.0, 62.0, 12.0    # 外轮廓 宽×深，竖边圆角
T = 2.0                       # 壁厚
Z_BASE = FOOT_H               # 底板底面 2
BASE_H = 3.0
Z_BAND = Z_BASE + BASE_H      # 灯带底 5
ZR = 11.5                     # 上壳下沿 = 灯带顶
TOP = 87.0                    # 总高
TOPIN = TOP - T               # 顶内表面 85
BAND_IN = 0.4                 # 灯带比外壳缩进 0.4，形成一圈细分缝
DECK_T = 2.0
FIT = 0.25                    # 定位配合每边
DROP = 0.4                    # 外购件“掉进”槽里每边
M3_CLR, M3_INSERT, M3_CB_D, M3_CB_H = 3.4, 4.0, 6.5, 5.0
SCREEN_ZC = 60.0              # 屏幕中心高度

# 螺丝位置：前两颗在两侧（避开屏幕），后两颗在后角
SCREWS = [(-24.0, -16.0, (-1, 0)), (24.0, -16.0, (1, 0)),
          (-23.83, 21.83, (-0.7071, 0.7071)), (23.83, 21.83, (0.7071, 0.7071))]

# 面板（深色前面板，插在前框后面）
PX = 22.5                     # 面板半宽
PY0, PY1 = -28.8, -26.8       # 面板前后面
P_Z0 = ZR + 0.2
SLOT_D = 0.8                  # 顶壁里给面板上沿留的槽深
P_Z1 = TOPIN + SLOT_D - 0.2
OPEN_X = 19.0                 # 前框开口半宽（两边各留 2 毫米框）

# 屏幕模块位置（贴泡棉胶后离面板 0.8）
OL_Y0 = PY1 + 0.8
OL_Z0 = SCREEN_ZC - OLED[1] / 2

# 主控、分线板、光线、二氧化碳位置
MCU_X, MCU_Y1 = 7.0, 28.0      # USB 口朝后，离后壁内面 1
MCU_Z0 = ZR + 3.1
USB_ZC = MCU_Z0 + 1.0 + 1.6                # 猜的：板厚 1 + 座子半高 1.6
PWR_C = (-2.0, -12.0)
PWR_Z0 = ZR + 2.1
LIGHT_C = (0.0, -10.0)
CO2_Y0 = 29.0 - 3.0 - CO2[1]              # 离后壁 3 毫米走风
CO2_Z1 = TOPIN - 0.3


def rrect(w, d, r):
    return RectangleRounded(w, d, r)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=C)


def cyl(x, y, z0, h, d):
    return Pos(x, y, z0) * Cylinder(d / 2, h, align=C)


# ======================= 打印件 =======================
def make_shell():
    outer = extrude(Pos(0, 0, ZR) * rrect(W, D, R), TOP - ZR)
    # 顶边斜角：水平 1.2、竖直 2（约 59°），倒着打这一圈不算悬空
    topf = outer.faces().sort_by(Axis.Z)[-1]
    outer = chamfer(topf.edges(), length=1.2, length2=2.0, reference=topf)
    inner = extrude(Pos(0, 0, ZR - 1) * rrect(W - 2 * T, D - 2 * T, R - T), TOPIN - ZR + 1)
    s = outer - inner
    # 螺丝柱：铜螺母柱 Φ8，用一道筋连到侧壁，顶端 55° 斜面（倒着打不用支撑）
    for (x, y, (dx, dy)) in SCREWS:
        col = cyl(x, y, ZR, 40.0, 8.0)
        ang = math.degrees(math.atan2(dy, dx))
        web = Pos(x, y, ZR) * Rot(0, 0, ang) * Box(9.0, 3.0, 40.0, align=(Align.MIN, Align.CENTER, Align.MIN))
        b = col + web
        th = math.radians(55)
        n = Vector(-dx * math.sin(th), -dy * math.sin(th), math.cos(th))
        pl = Plane(origin=(x, y, ZR + 25.0 - 4.0), z_dir=n)
        b -= pl * Box(200, 200, 100, align=C)
        b = b & extrude(Pos(0, 0, ZR) * rrect(W - 1, D - 1, R - 0.5), TOP - ZR)     # 不穿出外表面
        s += b
        s -= cyl(x, y, ZR - 0.5, 6.5, M3_INSERT)                       # 铜螺母孔 Φ4 深 6
    # 二氧化碳模块：两侧导槽墙 + 前挡唇 + 后面两条靠筋（离后壁 3 毫米走风）
    zc0 = CO2_Z1 - CO2[2] - 2.0
    for sx in (-1, 1):
        s += box(*sorted((sx * 16.4, sx * 17.6)), CO2_Y0 - 1.4, 29.5, zc0, TOPIN + 0.5)
        s += box(*sorted((sx * 15.0, sx * 17.6)), CO2_Y0 - 1.4, CO2_Y0 - 0.4 + 0.0, zc0, TOPIN + 0.5)
        s += box(*sorted((sx * 11.0, sx * 13.0)), CO2_Y0 + CO2[1] + 0.4, 29.5, zc0, TOPIN + 0.5)
    # 光线模块：顶内面挂下来的四面挡边
    lx, ly = LIGHT_C
    lz0 = TOPIN - LIGHT[2] - 0.3 + 1.5
    for sx in (-1, 1):
        s += box(*sorted((sx * (LIGHT[0] / 2 + DROP), sx * (LIGHT[0] / 2 + DROP + 1.2))), ly - 8, ly + 8, lz0, TOPIN + 0.5)
    s += box(lx - 10, lx + 10, ly - LIGHT[1] / 2 - DROP - 1.2, ly - LIGHT[1] / 2 - DROP, lz0, TOPIN + 0.5)
    s += box(lx - 10, lx + 10, ly + LIGHT[1] / 2 + DROP, ly + LIGHT[1] / 2 + DROP + 1.2, lz0, TOPIN + 0.5)
    # 前框开口（面板从下面推进去，开口下面敞开，倒着打没有搭桥）
    s -= box(-OPEN_X, OPEN_X, -D / 2 - 1, -28.0, ZR - 1, TOPIN)
    # 顶壁里给面板上沿的槽
    s -= box(-PX - 0.2, PX + 0.2, -29.0, PY1 + 0.2, TOPIN - 1, TOPIN + SLOT_D)
    # 顶部格栅（二氧化碳模块正上方）
    for x in range(-15, 16, 5):
        s -= Pos(x, 21.0, TOPIN - 0.5) * extrude(SlotCenterToCenter(8.4, 1.6, rotation=90), T + 1.0)
    # 光线窗 Φ4
    s -= cyl(lx, ly, TOPIN - 0.5, T + 1.0, 4.0)
    # 背面通气竖缝（二氧化碳模块高度）
    for x in (-14, -7, 0, 7, 14):
        s -= Pos(x, D / 2, 69.0) * extrude(Plane.XZ * SlotCenterToCenter(12.4, 1.6, rotation=90), 4, both=True)
    # USB-C 口 12.5×7（两端全圆）
    s -= Pos(MCU_X, D / 2, USB_ZC) * extrude(Plane.XZ * SlotCenterToCenter(5.5, 7.0), 4, both=True)
    # 外壳倒着打，孔的下沿变成“天花板”。原来下沿平的一段加圆弧近 10.7 毫米会下垂，
    # 改成 60° 斜边收成尖顶，平的一段只剩约 8 毫米；孔只变大，不碰插头。
    th = math.radians(60)
    tx, tz = 2.75 + 3.5 * math.sin(th), -3.5 * math.cos(th)        # 斜边和端圆相切的点
    zf = (ZR + 1.0) - USB_ZC                                        # 平段离外壳下沿留 1 毫米
    xf = tx - (tz - zf) / math.tan(th)
    gable = Polygon((-tx, 0), (-tx, tz), (-xf, zf), (xf, zf), (tx, tz), (tx, 0), align=None)
    s -= Pos(MCU_X, D / 2, USB_ZC) * extrude(Plane.XZ * gable, 4, both=True)
    return s


def make_front():
    p = box(-PX, PX, PY0, PY1, P_Z0, P_Z1)
    # 屏幕窗 31×17（显示区 29.42×14.7 每边加约 0.8～1.1），圆角 1
    p -= Pos(0, PY0 - 1, SCREEN_ZC) * extrude(Plane.XZ * RectangleRounded(31.0, 17.0, 1.0), -(T + 2))
    # 屏幕模块下托条 + 两侧挡边（深 3）
    p += box(-15, 15, PY1 - 0.5, PY1 + 3.0, OL_Z0 - 0.2 - 1.6, OL_Z0 - 0.2)
    for sx in (-1, 1):
        p += box(*sorted((sx * (OLED[0] / 2 + DROP), sx * (OLED[0] / 2 + DROP + 1.2))), PY1 - 0.5, PY1 + 3.8,
                 OL_Z0 - 1.8, OL_Z0 + OLED[1] - 6.0)
    return p


def make_deck():
    zt = ZR
    d = extrude(Pos(0, 0, zt - DECK_T) * rrect(W - 2 * (T + BAND_IN) - 2 * FIT, D - 2 * (T + BAND_IN) - 2 * FIT,
                                              R - T - BAND_IN - FIT), DECK_T)
    for (x, y, _) in SCREWS:
        d -= cyl(x, y, zt - DECK_T - 1, DECK_T + 2, M3_CLR)
    d -= cyl(-10.0, 6.0, zt - DECK_T - 1, DECK_T + 2, 8.0)          # 灯环的线从这里上来
    # 面板下沿后面的挡块
    d += box(-10, 10, PY1 + 0.2, PY1 + 1.4, zt - 0.5, zt + 3.5)
    # 主控板托：两条边托 + 前挡 + 两侧挡边（USB 口那头靠后壁）
    bx0, bx1 = MCU_X - MCU[0] / 2, MCU_X + MCU[0] / 2
    by0 = MCU_Y1 - MCU[1]
    d += box(bx0, bx0 + 1.5, by0 + 0.5, MCU_Y1 - 0.5, zt - 0.5, MCU_Z0 - 0.1)
    d += box(bx1 - 1.5, bx1, by0 + 0.5, MCU_Y1 - 0.5, zt - 0.5, MCU_Z0 - 0.1)
    d += box(bx0 + 2, bx1 - 2, by0 - DROP - 1.2, by0 - DROP, zt - 0.5, MCU_Z0 + 2.5)
    d += box(bx0 - DROP - 1.2, bx0 - DROP, by0 + 2, MCU_Y1 - 2, zt - 0.5, MCU_Z0 + 1.5)
    d += box(bx1 + DROP, bx1 + DROP + 1.2, by0 + 2, MCU_Y1 - 2, zt - 0.5, MCU_Z0 + 1.5)
    # 分线板：两条垫条 + 一圈矮挡边
    px, py = PWR_C
    hx, hy = PWR[0] / 2, PWR[1] / 2
    for yy in (py - hy + 1.0, py + hy - 2.5):
        d += box(px - hx + 2, px + hx - 2, yy, yy + 1.5, zt - 0.5, PWR_Z0 - 0.1)
    fence = box(px - hx - DROP - 1.2, px + hx + DROP + 1.2, py - hy - DROP - 1.2, py + hy + DROP + 1.2, zt - 0.5, PWR_Z0 + 1.5) \
        - box(px - hx - DROP, px + hx + DROP, py - hy - DROP, py + hy + DROP, zt - 1, PWR_Z0 + 2)
    fence -= box(px - 6, px + 6, py + hy - 1, py + hy + 3, zt - 1, PWR_Z0 + 2)   # 后边开口走线
    d += fence
    return d


def make_band():
    o = rrect(W - 2 * BAND_IN, D - 2 * BAND_IN, R - BAND_IN)
    i = rrect(W - 2 * (BAND_IN + T), D - 2 * (BAND_IN + T), R - BAND_IN - T)
    return extrude(Pos(0, 0, Z_BAND) * o, ZR - Z_BAND) - extrude(Pos(0, 0, Z_BAND - 1) * i, ZR - Z_BAND + 2)


def make_base():
    b = extrude(Pos(0, 0, Z_BASE) * rrect(W, D, R), BASE_H)
    botf = b.faces().sort_by(Axis.Z)[0]
    b = chamfer(botf.edges(), length=0.6, length2=1.0, reference=botf)   # 底边陡斜角，贴床那圈不悬空
    post_top = ZR - DECK_T
    for (x, y, _) in SCREWS:
        b += cyl(x, y, Z_BAND - 0.5, post_top - Z_BAND + 0.5, 9.5)
    # 灯环定位凸台 Φ25（灯环内孔 26，猜公差 0.2，每边留 0.4）
    b += cyl(0, 0, Z_BAND - 0.5, 2.0, RING_ID - 0.2 - 2 * DROP)
    # 灯带定位块（四边中间，贴灯带内面留 0.25）
    bi_x = W / 2 - BAND_IN - T - FIT
    bi_y = D / 2 - BAND_IN - T - FIT
    b += box(-bi_x, -bi_x + 1.5, -5, 5, Z_BAND - 0.5, Z_BAND + 2)
    b += box(bi_x - 1.5, bi_x, -5, 5, Z_BAND - 0.5, Z_BAND + 2)
    b += box(-5, 5, -bi_y, -bi_y + 1.5, Z_BAND - 0.5, Z_BAND + 2)
    b += box(-5, 5, bi_y - 1.5, bi_y, Z_BAND - 0.5, Z_BAND + 2)
    # 灯环底下的走线槽（焊盘位置不知道，留一条径向槽）
    b -= Pos(0, 0, Z_BAND - 1.2) * Rot(0, 0, 150) * Box(27, 3, 3, align=(Align.MIN, Align.CENTER, Align.MIN))
    # 螺丝孔：沉孔 Φ6.5 深 5，再用 60° 斜面收到 Φ3.4（正着打不用支撑）
    for (x, y, _) in SCREWS:
        b -= cyl(x, y, Z_BASE - 0.5, M3_CB_H + 0.5, M3_CB_D)
        b -= Pos(x, y, Z_BASE + M3_CB_H) * Cone(M3_CB_D / 2, M3_CLR / 2, 1.6, align=C)
        b -= cyl(x, y, Z_BASE, post_top - Z_BASE + 1, M3_CLR)
    return b


def make_test_fit():
    """第一盘先打：铜螺母孔、沉孔螺丝柱、灯环定位凸台、面板插槽。"""
    t = box(-30, 30, -16, 16, 0, 2)
    t += cyl(-14, 0, 1.5, 2.0, RING_ID - 0.2 - 2 * DROP)                       # 灯环套上试
    t += cyl(10, 8, 1.5, 8.5, 8.0) - cyl(10, 8, 4.0, 7, M3_INSERT)              # 铜螺母孔
    post = cyl(10, -8, 1.5, 6.0, 9.5)
    t += post
    t -= cyl(10, -8, -0.5, M3_CB_H + 0.5, M3_CB_D)
    t -= Pos(10, -8, M3_CB_H) * Cone(M3_CB_D / 2, M3_CLR / 2, 1.6, align=C)
    t -= cyl(10, -8, 0, 9, M3_CLR)
    blk = box(19, 28, -12, 12, 1.5, 8)
    blk -= box(23.5 - 1.2, 23.5 + 1.2, -13, 13, 2.5, 9)                          # 2.4 宽槽，插面板边试
    t += blk
    return t


# ======================= 外购件（按尺寸放到位） =======================
def make_buy():
    parts = {}
    o = box(-OLED[0] / 2, OLED[0] / 2, OL_Y0, OL_Y0 + OLED[2], OL_Z0, OL_Z0 + OLED[1])
    parts["oled_13_sh1106"] = o
    ring = cyl(0, 0, Z_BAND, RING_T, RING_OD) - cyl(0, 0, Z_BAND - 1, RING_T + 2, RING_ID)
    parts["ws2812_ring12"] = ring
    parts["esp32_c3_zero"] = box(MCU_X - MCU[0] / 2, MCU_X + MCU[0] / 2, MCU_Y1 - MCU[1], MCU_Y1, MCU_Z0, MCU_Z0 + MCU[2])
    px, py = PWR_C
    parts["pwr_split"] = box(px - PWR[0] / 2, px + PWR[0] / 2, py - PWR[1] / 2, py + PWR[1] / 2, PWR_Z0, PWR_Z0 + PWR[2])
    lx, ly = LIGHT_C
    parts["light_dfr0026"] = box(lx - LIGHT[0] / 2, lx + LIGHT[0] / 2, ly - LIGHT[1] / 2, ly + LIGHT[1] / 2,
                                 TOPIN - 0.3 - LIGHT[2], TOPIN - 0.3)
    parts["stcc4_dfr"] = box(-CO2[0] / 2, CO2[0] / 2, CO2_Y0, CO2_Y0 + CO2[1], CO2_Z1 - CO2[2], CO2_Z1)
    for i, (x, y) in enumerate([(-20, -22), (20, -22), (-14, 22), (14, 22)]):
        parts[f"foot_pad_{i + 1}"] = cyl(x, y, 0, FOOT_H, FOOT_D)
    return parts


def one_solid(s):
    sol = s.solids() if hasattr(s, "solids") else [s]
    sol = sorted(sol, key=lambda q: -q.volume)
    if len(sol) > 1:
        print("  注意：有零碎实体被丢掉", [round(q.volume, 2) for q in sol[1:]])
    return sol[0]


PRINTED = {
    "print_shell": (make_shell, "flip"),
    "print_front": (make_front, "front_down"),
    "print_deck": (make_deck, "as_is"),
    "print_band": (make_band, "as_is"),
    "print_base": (make_base, "as_is"),
}


def to_bed(s, how):
    if how == "flip":
        s = Rot(180, 0, 0) * s
    elif how == "front_down":
        s = Rot(90, 0, 0) * s
    bb = s.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * s


if __name__ == "__main__":
    shapes = {}
    for name, (fn, how) in PRINTED.items():
        s = one_solid(fn())
        shapes[name] = s
        export_stl(to_bed(s, how), str(OUT / f"{name}.stl"))
        print(name, "ok", round(s.volume / 1000, 1), "cm3")
    tf = one_solid(make_test_fit())
    export_stl(to_bed(tf, "as_is"), str(OUT / "print_test_fit.stl"))
    for name, s in make_buy().items():
        shapes[name] = one_solid(s)
    kids = []
    for name, s in shapes.items():
        s.label = name
        kids.append(s)
    comp = Compound(children=kids, label="assembly")
    export_step(comp, str(OUT / "assembly.step"))
    export_gltf(comp, str(OUT / "assembly.glb"), binary=True)
    bb = comp.bounding_box()
    print("包围盒", round(bb.size.X, 2), round(bb.size.Y, 2), round(bb.size.Z, 2))
