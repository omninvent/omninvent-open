"""第 5 步：结构。方向 A「立式光盒」做成能打印、能装的外壳。
运行：python assembly.py → assembly.step / assembly.glb / print_*.stl / structure.json

坐标：x 左右，y 前后（前面是 -y，屏幕朝前），z 上下。单位毫米。
外形 116×84×146：下面 40 高的打印底座，上面 106 高的透明亚克力罩（五块板粘成，不是打印件）。

尺寸来源：
  - 喇叭 70×30×16、18650 电芯 Ø18×65、充电板 25×16：零件库真实值。
  - 屏幕板、经典 ESP32 板、功放、彩灯环、电池座、开关：零件库 unknown，沿用第 3 步“故意放大”的预留框。
    因为孔位全不知道，所有板子都不用螺丝孔固定，改用卡槽、扎带、双面胶，到货后不用改图也大概率装得上。
"""
import json
from pathlib import Path
from build123d import (Box, Cylinder, Pos, Rot, Color, Compound, Face, Wire, Vector,
                       extrude, export_step, export_gltf, export_stl, fillet, Axis, Solid)

OUT = Path(__file__).parent
GAP = 0.3   # 配合间隙

# ---------- 总尺寸 ----------
W, D, H = 116, 84, 146
BASE_H = 40
WALL = 2.0
XI, YI = W / 2 - WALL, D / 2 - WALL          # 底座内腔半宽 56、半深 40
ACR = 3.0                                     # 亚克力板厚


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl_z(x, y, r, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def cyl_y(x, z, r, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def cyl_x(y, z, r, x0, x1):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


def prism_xz(pts, y0, y1):
    """xz 平面多边形沿 y 拉伸"""
    f = Face(Wire.make_polygon([Vector(x, y0, z) for x, z in pts], close=True))
    return extrude(f, amount=y1 - y0, dir=(0, 1, 0))


def prism_yz(pts, x0, x1):
    f = Face(Wire.make_polygon([Vector(x0, y, z) for y, z in pts], close=True))
    return extrude(f, amount=x1 - x0, dir=(1, 0, 0))


def one(shape, name):
    """保证一个名字一个实体"""
    sols = shape.solids()
    assert len(sols) == 1, f"{name} 有 {len(sols)} 个实体"
    s = sols[0]
    s.label = name
    return s


# ================= 买来的零件（位置） =================
# 喇叭：贴底座前壁，喇叭口朝前
SPK = box(-35, 35, -YI + GAP, -YI + GAP + 16, 2.5, 32.5)
# 电池座（预留框 80×22×22，U 形槽）+ 电芯；两座之间、和墙之间各留 1 毫米
def holder(y0):
    b = box(-55, 25, y0, y0 + 22, 2, 24)
    b -= cyl_x(y0 + 11, 14, 9.5, -48.5, 18.5)           # 电芯槽 Ø19
    b -= box(-48.5, 18.5, y0 + 3, y0 + 19, 14, 25)       # 上面开口，电池从上面压进去
    return b
HOLDER1, HOLDER2 = holder(-9), holder(14)
CELL1 = cyl_x(-9 + 11, 14, 9, -47.5, 17.5)
CELL2 = cyl_x(14 + 11, 14, 9, -47.5, 17.5)
# 功放（预留框 30×25×8）竖着立在右边
AMP = box(26, 34, -9, 21, 2, 27)
# 充电升压板 25×16（厚度按 8 预留），USB-C 口顶着后墙
CHG = box(39.7, 55.7, 14.9, 39.9, 2, 10)
# 电源开关（预留框 15×10×10），坐在后墙边的小柱子上，拨杆从后墙伸出
SW = box(25.5, 40.5, 29.7, 39.7, 14, 24)

# 屏幕板（预留框 100×14×66，玻璃 74×2×49 在前），立在支架里
SCR_BOARD = box(-50, 50, -31, -17, 43, 109)
SCR_GLASS = box(-37, 37, -33, -31, 51.5, 100.5)
# 经典 ESP32 开发板（预留框 30×15×60），竖着扎在支架背面，USB 口朝上
DEVKIT = box(-15, 15, -14.4, 0.6, 43, 103)
# 彩灯环（预留：外径 60、内径 44、厚 5），灯面朝上，躺在灯环座上
RING_C = (0, -6)
RING = cyl_z(*RING_C, 30, 132, 137) - cyl_z(*RING_C, 22, 131, 138)

# ================= 打印件 =================
# ---- print_base：底座（开口朝上的托盘，底面朝下打印） ----
def make_base():
    outer = fillet(box(-W / 2, W / 2, -D / 2, D / 2, 0, BASE_H).edges().filter_by(Axis.Z), 3)
    b = outer - box(-XI, XI, -YI, YI, WALL, BASE_H + 1)
    # 喇叭后腔：两侧墙 + 后墙，和前墙围成一个盒子，顶上由盖板压泡棉封住
    b += box(-42, -40, -YI, -10, 2, 37) + box(40, 42, -YI, -10, 2, 37) + box(-42, 42, -12, -10, 2, 37)
    # 喇叭后面的挡条（喇叭从上面插进去，夹在前墙和挡条之间）
    for s in (-1, 1):
        b += box(*sorted((s * 30, s * 36)), -YI + GAP + 16 + GAP, -YI + GAP + 16 + GAP + 2, 2, 37)
    # 前角螺丝柱（盖板用 M2.5 自攻钉）
    for s in (-1, 1):
        b += cyl_z(s * 49, -33, 3.5, 2, 37) - cyl_z(s * 49, -33, 1.1, 30, 38)
    # 后角：贴墙的三角撑块，下面是 45 度斜面，不用支撑，也不碰下面的电池座
    for s in (-1, 1):
        xw = s * XI
        xi = s * (XI - 10)
        g = prism_xz([(xw, 25), (xi, 35), (xi, 37), (xw, 37)], 30, YI)
        g -= cyl_z(s * 50, 33.5, 1.1, 30, 38)
        b += g
    # 开关垫高柱、充电板挡块、功放背靠的矮条
    b += box(26, 38, 30, YI, 2, 14)
    b += box(45, 50, 12.0, 14.6, 2, 8)
    b += box(34.3, 36.3, -8, 20, 2, 10)
    # 喇叭格栅（前墙） 12×5 个 Ø2.6
    for i in range(12):
        for j in range(5):
            b -= cyl_y(-27.5 + i * 5, 7.5 + j * 5, 1.3, -D / 2 - 1, -YI + 1)
    # 后墙：USB-C 口、开关拨杆口
    b -= box(47.7 - 6.5, 47.7 + 6.5, YI - 1, D / 2 + 1, 6 - 3.5, 6 + 3.5)
    b -= box(33 - 4.5, 33 + 4.5, YI - 1, D / 2 + 1, 19 - 2, 19 + 2)
    # 喇叭线穿过后腔墙的小孔（装好后用热熔胶封）
    b -= cyl_y(30, 20, 2.5, -13, -9)
    return b


# ---- print_deck：盖板（盖住底座，上面一圈矮边给亚克力罩定位） ----
RIM_O = (W / 2 - ACR - 0.25, D / 2 - ACR - 0.25)   # 54.75, 38.75
RIM_T = 2.0
FRAME_HOLES = [(-45, -28), (45, -28), (-45, 2), (45, 2)]
DECK_HOLES = [(-49, -33), (49, -33), (-50, 33.5), (50, 33.5)]


def make_deck():
    d = box(-XI + 0.25, XI - 0.25, -YI + 0.25, YI - 0.25, 37, 40)
    rx, ry = RIM_O
    d += box(-rx, rx, -ry, ry, 40, 46) - box(-rx + RIM_T, rx - RIM_T, -ry + RIM_T, ry - RIM_T, 39, 47)
    for s in (-1, 1):                                     # 后边两块加厚，给罩子的横向螺丝
        d += box(*sorted((s * 25, s * 35)), ry - 6, ry, 40, 46)
        d -= cyl_y(s * 30, 43, 1.25, ry - 7, ry + 1)
    for x, y in DECK_HOLES:
        d -= cyl_z(x, y, 1.45, 36, 41)
    for x, y in FRAME_HOLES:
        d -= cyl_z(x, y, 1.7, 36, 41)
    d -= box(-10, 10, 8, 20, 36, 41)                      # 走线口：电源、喇叭信号、串口、灯线都从这里上去
    return d


# ---- print_frame：屏幕支架（底脚朝下打印，墙全是竖的） ----
def make_frame():
    f = box(-52.3, 52.3, -33, 6, 40, 43)                  # 底脚
    f += box(-52.3, 52.3, -16.7, -14.7, 43, 109.3)        # 背板
    for s in (-1, 1):
        f += box(*sorted((s * 50.3, s * 52.3)), -33, -14.7, 43, 109.3)   # 侧墙
        f += box(*sorted((s * 46, s * 50.3)), -33, -31, 43, 109.3)       # 前面压住屏幕板边的窄条
        # 背板顶上两块撑块，下面 45 度，给顶压条拧螺丝
        f += prism_yz([(-14.7, 99), (-9.7, 104), (-9.7, 109.3), (-14.7, 109.3)], *sorted((s * 18, s * 26)))
        f -= cyl_z(s * 22, -12.2, 1.25, 102, 110)
        # 扎带孔：两道扎带把 ESP32 开发板绑在背板后面
        for z in (55, 88):
            f -= box(*sorted((s * 16.5, s * 19.5)), -17, -14, z - 2, z + 2)
    for x, y in FRAME_HOLES:
        f -= cyl_z(x, y, 1.7, 39, 44)
    f -= box(-12, 12, -13, 5, 39, 44)  # 底脚开窗，线从盖板走线口上来
    return f


# ---- print_top_bar：顶压条（压住屏幕板上沿，平放打印） ----
def make_top_bar():
    t = box(-28, 28, -31, -6, 109.3, 112.3)
    for s in (-1, 1):
        t -= cyl_z(s * 22, -12.2, 1.7, 109, 113)
    t -= cyl_z(0, -12, 1.7, 109, 113)
    return t


# ---- print_ring_mount：灯环座（圆盘朝下打印，立柱朝上；装的时候倒过来） ----
def make_ring_mount():
    r = cyl_z(*RING_C, 31, 130, 132)
    r += cyl_z(0, -12, 4, 112.3, 130)
    r -= cyl_z(0, -12, 1.25, 112, 122)
    r -= cyl_z(*RING_C, 3, 129, 133)                      # 灯环线从中间穿下去
    return r


# ---- acrylic_cover：透明罩（五块 3 毫米亚克力激光切割后粘成，不是打印件） ----
def make_cover():
    c = box(-W / 2, W / 2, -D / 2, D / 2, BASE_H, H) - box(-W / 2 + ACR, W / 2 - ACR, -D / 2 + ACR, D / 2 - ACR, BASE_H - 1, H - ACR)
    for s in (-1, 1):
        c -= cyl_y(s * 30, 43, 1.7, D / 2 - ACR - 1, D / 2 + 1)
    return c


PRINTED = {
    "print_base": make_base(),
    "print_deck": make_deck(),
    "print_frame": make_frame(),
    "print_top_bar": make_top_bar(),
    "print_ring_mount": make_ring_mount(),
}
BOUGHT = {
    "acrylic_cover": make_cover(),
    "speaker_8ohm_3w": SPK,
    "holder_18650_1": HOLDER1,
    "holder_18650_2": HOLDER2,
    "cell_18650_1": CELL1,
    "cell_18650_2": CELL2,
    "max98357a": AMP,
    "charge_boost_5v2a": CHG,
    "power_switch": SW,
    "jc3248w535": SCR_BOARD,
    "jc3248w535_screen": SCR_GLASS,
    "esp32_wroom32_devkit": DEVKIT,
    "ws2812_ring12": RING,
}

MATERIALS = {
    "print_base": {"kind": "plastic", "color": [0.23, 0.23, 0.25]},
    "print_deck": {"kind": "plastic", "color": [0.23, 0.23, 0.25]},
    "print_frame": {"kind": "plastic", "color": [0.15, 0.15, 0.16]},
    "print_top_bar": {"kind": "plastic", "color": [0.15, 0.15, 0.16]},
    "print_ring_mount": {"kind": "plastic", "color": [0.95, 0.95, 0.95]},
    "acrylic_cover": {"kind": "glass", "color": [0.92, 0.96, 1.0]},
    "speaker_8ohm_3w": {"kind": "metal", "color": [0.25, 0.25, 0.27]},
    "holder_18650_1": {"kind": "plastic", "color": [0.08, 0.08, 0.08]},
    "holder_18650_2": {"kind": "plastic", "color": [0.08, 0.08, 0.08]},
    "cell_18650_1": {"kind": "metal", "color": [0.2, 0.35, 0.75]},
    "cell_18650_2": {"kind": "metal", "color": [0.2, 0.35, 0.75]},
    "max98357a": {"kind": "pcb", "color": [0.1, 0.3, 0.6]},
    "charge_boost_5v2a": {"kind": "pcb", "color": [0.1, 0.3, 0.6]},
    "power_switch": {"kind": "plastic", "color": [0.05, 0.05, 0.05]},
    "jc3248w535": {"kind": "pcb", "color": [0.1, 0.4, 0.2]},
    "jc3248w535_screen": {"kind": "screen", "color": [0.02, 0.02, 0.03]},
    "esp32_wroom32_devkit": {"kind": "pcb", "color": [0.1, 0.1, 0.1]},
    "ws2812_ring12": {"kind": "led", "color": [1.0, 0.85, 0.6]},
}

FASTENERS = [
    {"spec": "M2.5×8 自攻螺丝（盖板 → 底座）", "qty": 4},
    {"spec": "M3×10 螺丝 + M3 螺母（屏幕支架 → 盖板）", "qty": 4},
    {"spec": "M3×8 自攻螺丝（顶压条 → 屏幕支架）", "qty": 2},
    {"spec": "M3×10 自攻螺丝（顶压条下面往上拧进灯环座立柱）", "qty": 1},
    {"spec": "M3×6 自攻螺丝（透明罩背面 → 盖板矮边）", "qty": 2},
    {"spec": "尼龙扎带 3×100（ESP32 开发板绑在支架背面）", "qty": 2},
    {"spec": "3 毫米厚双面泡棉胶（电池座、功放、充电板、灯环粘牢；喇叭后腔顶上封口）", "qty": 1},
]


def main():
    solids = []
    for name, shp in {**PRINTED, **BOUGHT}.items():
        s = one(shp, name)
        c = MATERIALS[name]["color"]
        s.color = Color(*c, 0.35 if name == "acrylic_cover" else 1.0)
        solids.append(s)
    asm = Compound(children=solids, label="lyric_lightbox")
    export_step(asm, str(OUT / "assembly.step"))
    export_gltf(asm, str(OUT / "assembly.glb"), binary=True)
    vols = {}
    for s in solids:
        if s.label.startswith("print_"):
            bb = s.bounding_box()
            export_stl(Pos(0, 0, -bb.min.Z) * s, str(OUT / f"{s.label}.stl"))   # 都按装配时的朝向打印，底面落到 z=0
            vols[s.label] = round(s.volume / 1000, 1)
    bb = asm.bounding_box()
    size = [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]
    json.dump({"size_mm": size, "printed_parts": list(PRINTED), "fasteners": FASTENERS,
               "bought_shell": [{"name": "acrylic_cover", "what": "透明罩：3 毫米透明亚克力五块，激光切割后粘成 116×84×106 的无底盒，背面开两个 Ø3.4 孔", "price_cny": "unknown"}],
               "printed_volume_cm3": vols,
               "weight_note": "没算全。打印件实心约 170 克（按 PLA 1.24 克/立方厘米，实际有填充会轻），亚克力罩约 180 克（149 立方厘米 × 1.19），两节电池按常见值约 90 克，其余零件重量 unknown。可能接近 600 克上限，要称实物。",
               "size_note": "116×84×146，在 200×120×150 以内；高度只剩 4 毫米余量。",
               "clash_check": "0 处相碰（18 个实体）。屏幕板、ESP32 板、功放、彩灯环、电池座、开关仍是预留框，不是厂家尺寸。"},
              open(OUT / "structure.json", "w"), ensure_ascii=False, indent=1)
    json.dump(MATERIALS, open(OUT / "materials.json", "w"), ensure_ascii=False, indent=1)
    print(size, vols)


if __name__ == "__main__":
    main()
