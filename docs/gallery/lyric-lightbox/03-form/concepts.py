"""第 3 步：三个外形方向（草图）。
运行：python concepts.py  → 生成 concept_a/b/c 的 .step 和 .glb，并打印装没装下。

坐标：x 左右（宽），y 前后（前面是 -y，屏幕朝前），z 上下。单位毫米。
零件方块：
  - 喇叭 70×30×16、18650 电芯 18×18×65、充电板 25×16 是零件库里的真实尺寸。
  - 屏幕板、经典 ESP32 板、功放板、彩灯环、电池座、开关在零件库里尺寸是 unknown，
    这里放的是“故意放大一点的预留框”（RESERVE），不是真实尺寸，第 5 步要拿厂家图纸换掉。
"""
import json, math, sys
from pathlib import Path
from build123d import (Box, Cylinder, Pos, Rot, Color, Compound, Location,
                       export_step, export_gltf, Axis, fillet)

OUT = Path(__file__).parent
WALL = 3.0

# ---------- 零件尺寸（x 宽, y 厚, z 高，按“站着朝前”的姿态） ----------
SCREEN_BOARD = (100, 14, 66)   # RESERVE：参考同尺寸 3.5 寸屏模块约 92×61，厚度 unknown
SCREEN_GLASS = (74, 2, 49)     # 3.5 寸 3:2 屏的可视区，由对角线算出，只为上色
DEVKIT = (30, 15, 60)          # RESERVE：经典 ESP32 开发板，库里 unknown
AMP = (30, 25, 8)              # RESERVE：MAX98357 功放板，库里 unknown
SPEAKER = (70, 16, 30)         # 库里：70×30×16
HOLDER = (80, 22, 22)          # RESERVE：单节 18650 电池座（电芯 65×18×18 是库里真实值）
CHARGER = (25, 8, 16)          # 库里 25×16，厚度 unknown，按 8 预留
SWITCH = (15, 10, 10)          # RESERVE：拨动开关
RING_D, RING_T = 60, 5         # RESERVE：12 颗彩灯环，外径 unknown

C_PCB = Color(0.15, 0.45, 0.25)
C_BLACK = Color(0.02, 0.02, 0.03)
C_SPK = Color(0.25, 0.25, 0.27)
C_BAT = Color(0.20, 0.35, 0.75)
C_RING = Color(0.95, 0.95, 0.95)
C_CLEAR = Color(0.85, 0.92, 1.0, 0.3)


def box_at(size, lo):
    """lo = 方块最小角坐标"""
    x, y, z = size
    return Pos(lo[0] + x / 2, lo[1] + y / 2, lo[2] + z / 2) * Box(x, y, z)


def part(name, solid, color):
    solid.label, solid.color = name, color
    return solid


def screen_parts(x0, y0, z0):
    """屏幕板：黑色玻璃在前（-y），板子在后"""
    gx, gy, gz = SCREEN_GLASS
    bx, by, bz = SCREEN_BOARD
    glass = box_at(SCREEN_GLASS, (x0 + (bx - gx) / 2, y0, z0 + (bz - gz) / 2))
    board = box_at(SCREEN_BOARD, (x0, y0 + gy, z0))
    return [part("屏幕(黑)", glass, C_BLACK), part("屏幕板 ESP32-S3 [预留框]", board, C_PCB)]


def ring_at(cx, cy, z0):
    r = Pos(cx, cy, z0 + RING_T / 2) * (Cylinder(RING_D / 2, RING_T) - Cylinder(RING_D / 2 - 8, RING_T))
    return part("彩灯环 [预留框]", r, C_RING)


def rounded_box(x, y, z, r, z0=0):
    b = Pos(0, 0, z0 + z / 2) * Box(x, y, z)
    return fillet(b.edges(), r)


def split(shell, zs, height, colors, names):
    """在 zs 高度把外壳分成上下两件"""
    big = 400
    lower = shell & (Pos(0, 0, zs / 2 - 1) * Box(big, big, zs + 2))
    upper = shell & (Pos(0, 0, zs + (height - zs) / 2 + 1) * Box(big, big, height - zs + 2))
    lower = Pos(0, 0, 0) * lower
    return [part(names[0], lower, colors[0]), part(names[1], upper, colors[1])]


def grille(cx, cz, y_wall, nx, nz, pitch=5.0, d=2.6, depth=12):
    holes = None
    for i in range(nx):
        for j in range(nz):
            h = Pos(cx + (i - (nx - 1) / 2) * pitch, y_wall, cz + (j - (nz - 1) / 2) * pitch) * Rot(90, 0, 0) * Cylinder(d / 2, depth)
            holes = h if holes is None else holes + h
    return holes


def slot(cx, cy, cz, sx, sy, sz):
    return Pos(cx, cy, cz) * Box(sx, sy, sz)


# ---------------- 方向 A：立式光盒（深灰底座 + 透明罩） ----------------
def concept_a():
    W, D, H, SPLIT = 116, 84, 146, 40
    outer = rounded_box(W, D, H, 10)
    inner = rounded_box(W - 2 * WALL, D - 2 * WALL, H - 2 * WALL, 7, z0=WALL)
    shell = outer - inner
    shell -= grille(0, 21, -D / 2, 12, 5)                      # 喇叭格栅（底座正面）
    shell -= slot(27.5, D / 2, 16, 10, 12, 4)                  # USB-C 口（背面）
    shell -= slot(-30, D / 2, 15, 10, 12, 5)                   # 电源开关拨杆（背面）
    shell -= Pos(0, 0, H) * Cylinder(4, 12)                    # 顶上一个小透气/出光孔
    shells = split(shell, SPLIT, H, [Color(0.23, 0.23, 0.25), C_CLEAR], ["底座(深灰)", "透明罩"])
    comps = [
        part("喇叭", box_at(SPEAKER, (-35, -37, 8)), C_SPK),
        part("电池座1 [预留框]", box_at(HOLDER, (-40, -20, 4)), C_BAT),
        part("电池座2 [预留框]", box_at(HOLDER, (-40, 4, 4)), C_BAT),
        part("充电升压板", box_at(CHARGER, (15, 30, 8)), C_PCB),
        part("拨动开关 [预留框]", box_at(SWITCH, (-37.5, 28, 10)), C_BLACK),
        part("功放板 [预留框]", box_at(AMP, (-40, 0, 27)), C_PCB),
        part("经典 ESP32 板 [预留框]", box_at(DEVKIT, (10, -10, 50)), C_PCB),
        *screen_parts(-50, -36, 62),
        ring_at(0, 0, 134),
    ]
    inner_box = (W - 2 * WALL, D - 2 * WALL, H - 2 * WALL)
    return dict(id="a", name="立式光盒", size=(W, D, H), shells=shells, comps=comps, inner=inner_box,
                note="像一盏小台灯：下面 40 毫米高的深灰底座装电池、喇叭、充电板，喇叭格栅朝前；上面整个是透明亚克力罩，屏幕立在里面，彩灯环在顶上往上打光。分缝在底座顶边。USB-C 和电源开关在背面。")


# ---------------- 方向 B：横放小电视（米白底托 + 透明上壳） ----------------
def concept_b():
    W, D, H, SPLIT = 176, 72, 104, 30
    outer = rounded_box(W, D, H, 12)
    inner = rounded_box(W - 2 * WALL, D - 2 * WALL, H - 2 * WALL, 9, z0=WALL)
    shell = outer - inner
    shell -= grille(55, 60, -D / 2, 5, 13)                     # 喇叭格栅（正面右侧竖排）
    shell -= slot(62.5, D / 2, 38, 10, 12, 4)                  # USB-C 口（背面）
    shell -= slot(30, D / 2, 45, 10, 12, 5)                    # 电源开关（背面）
    shells = split(shell, SPLIT, H, [Color(0.93, 0.90, 0.83), C_CLEAR], ["底托(米白)", "透明上壳"])
    comps = [
        *screen_parts(-75, -32, 25),
        part("喇叭(竖放)", box_at((30, 16, 70), (40, -30, 25)), C_SPK),
        part("电池座1 [预留框]", box_at(HOLDER, (-80, 4, 6)), C_BAT),
        part("电池座2 [预留框]", box_at(HOLDER, (2, 4, 6)), C_BAT),
        part("经典 ESP32 板(平放) [预留框]", box_at((60, 30, 15), (-70, -12, 30)), C_PCB),
        part("功放板 [预留框]", box_at(AMP, (10, -2, 30)), C_PCB),
        part("充电升压板", box_at(CHARGER, (50, 24, 30)), C_PCB),
        part("拨动开关 [预留框]", box_at(SWITCH, (22.5, 22, 40)), C_BLACK),
        ring_at(-20, 0, 92),
    ]
    return dict(id="b", name="横放小电视", size=(W, D, H), shells=shells, comps=comps,
                inner=(W - 2 * WALL, D - 2 * WALL, H - 2 * WALL),
                note="横着放，像一台迷你复古电视：屏幕在左，右边一竖排喇叭孔。下面 30 毫米高的米白底托装两节电池，上面是透明壳，看得见里面的板子。正面最宽，摆在桌上最像音箱。")


# ---------------- 方向 C：圆柱灯笼（雾白底座 + 透明圆筒） ----------------
def concept_c():
    R, H, SPLIT = 58, 148, 40
    outer = fillet((Pos(0, 0, H / 2) * Cylinder(R, H)).edges(), 8)
    inner = fillet((Pos(0, 0, H / 2) * Cylinder(R - WALL, H - 2 * WALL)).edges(), 5)
    shell = outer - inner
    shell -= grille(0, 21, -R, 11, 5, depth=20)                 # 喇叭格栅（底座正面弧面）
    shell -= slot(0.5, R - 2, 18, 10, 12, 4)                    # USB-C 口（背面）
    shell -= slot(-27.5, R - 4, 15, 10, 14, 5)                  # 电源开关（背面偏左）
    shells = split(shell, SPLIT, H, [Color(0.96, 0.95, 0.93), C_CLEAR], ["底座(雾白)", "透明圆筒"])
    comps = [
        part("喇叭", box_at(SPEAKER, (-35, -38, 6)), C_SPK),
        part("电池座1 [预留框]", box_at(HOLDER, (-40, -18, 4)), C_BAT),
        part("电池座2 [预留框]", box_at(HOLDER, (-40, 6, 4)), C_BAT),
        part("充电升压板", box_at(CHARGER, (-12, 40, 10)), C_PCB),
        part("拨动开关 [预留框]", box_at(SWITCH, (-35, 30, 10)), C_BLACK),
        part("功放板 [预留框]", box_at(AMP, (-40, -15, 27)), C_PCB),
        part("经典 ESP32 板 [预留框]", box_at(DEVKIT, (10, -5, 50)), C_PCB),
        *screen_parts(-50, -24, 62),
        ring_at(0, 0, 134),
    ]
    return dict(id="c", name="圆柱灯笼", size=(2 * R, 2 * R, H), shells=shells, comps=comps,
                inner=None, R_in=R - WALL,
                note="一个透明圆筒，像小灯笼：底座雾白，装电池和喇叭，格栅在正面弧面上；屏幕平平地立在圆筒里，从外面看会有一点弧面变形。圆筒最难做：亚克力要热弯或买现成管子。")


def check_fit(c):
    """零件之间不重叠、零件和外壳不重叠、尺寸不超上限"""
    problems = []
    comps, shells = c["comps"], c["shells"]
    allp = comps + shells
    for i in range(len(allp)):
        for j in range(i + 1, len(allp)):
            if i >= len(comps) and j >= len(comps):
                continue
            v = (allp[i] & allp[j]).volume
            if v > 1:
                problems.append(f"{allp[i].label} 碰 {allp[j].label} {v:.0f}mm3")
    lim = sorted([200, 120, 150])
    if any(a > b for a, b in zip(sorted(c["size"]), lim)):
        problems.append(f"超出大小上限 {c['size']}")
    return problems


def main():
    req = json.load(open(OUT.parent / "01-need" / "need.json"))
    concepts = [concept_a(), concept_b(), concept_c()]
    summary = []
    for c in concepts:
        everything = Compound(children=c["shells"] + c["comps"], label=f"concept_{c['id']}")
        export_step(everything, str(OUT / f"concept_{c['id']}.step"))
        export_gltf(everything, str(OUT / f"concept_{c['id']}.glb"), binary=True)
        probs = check_fit(c)
        summary.append(dict(id=c["id"], name=c["name"], size_mm=list(c["size"]), fits=not probs, problems=probs))
        print(c["id"], c["name"], c["size"], "OK" if not probs else probs)
    json.dump(summary, open(OUT / "fit_check.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
