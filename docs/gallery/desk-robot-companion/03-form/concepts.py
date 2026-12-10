"""第 3 步 外形：三个方向的参数化草模。
坐标：X 左右，Y 前后（脸朝 -Y），Z 竖直向上，桌面 z=0。单位毫米。
运行：python concepts.py  → 生成 concept_a/b/c 的 .step 和 .glb，并打印装不装得下。
"""
import json
import math
import os

from build123d import (Axis, Box, Color, Compound, Cylinder, Ellipse, Pos,
                       RectangleRounded, Rot, SlotOverall, Sphere, export_gltf,
                       export_step, extrude, scale)

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- 关键零件尺寸（来自 02-plan/plan.json） ----------
SCREEN = (31.5, 39.0)      # 1.69 寸屏模块长宽（资料页）
SCREEN_T = 5.0             # 厚度 unknown，先留 5mm 的位置
SERVO = (22.8, 12.2, 28.5)  # SG90 本体 长/宽/高（零件库）
MIC = (14.0, 14.0, 3.0)    # 麦克风模块 14×14，厚度 unknown，先留 3mm
ESP = (58.0, 13.0, 29.0)   # 开发板尺寸 unknown，按常见 ESP32 开发板先留 58×29，厚 13（含排针）

WALL = 2.0
GAP = 0.5        # 分缝宽
BIG = 400


# ---------- 基础形状 ----------
def fil(part, r, edges):
    try:
        return part.fillet(r, edges)
    except Exception:
        return part


def oval_prism(a, b, h, r_top, r_bot):
    """椭圆柱，z 从 0 到 h，上下边倒圆。a/b 为半轴。"""
    p = extrude(Ellipse(a, b), amount=h)
    zs = p.edges().group_by(Axis.Z)
    p = fil(p, r_top, zs[-1])
    p = fil(p, r_bot, p.edges().group_by(Axis.Z)[0])
    return p


def ellipsoid(a, b, c):
    return scale(Sphere(1), by=(a, b, c))


def egg(a, b, c, h):
    """椭球截出中间一段，z 从 0 到 h。"""
    e = ellipsoid(a, b, c)
    e = e & Box(BIG, BIG, h)
    return Pos(0, 0, h / 2) * e


def face_prism(kind, w, hgt, d, r_corner, r_edge):
    """头：正面轮廓沿 Y 拉伸，前后边倒小圆角。前面在 y=-d/2，中心在原点。"""
    if kind == "stadium":
        sk = SlotOverall(w, hgt)
    else:
        sk = RectangleRounded(w, hgt, r_corner)
    p = Rot(90, 0, 0) * extrude(sk, amount=d)          # y 从 0 到 -d
    p = Pos(0, d / 2, 0) * p
    fs = p.faces().sort_by(Axis.Y)
    p = fil(p, r_edge, fs[0].edges())
    p = fil(p, r_edge, p.faces().sort_by(Axis.Y)[-1].edges())
    return p


def face_sketch(kind, w, hgt, r):
    if kind == "stadium":
        return SlotOverall(w, hgt)
    if kind == "ellipse":
        return Ellipse(w / 2, hgt / 2)
    return RectangleRounded(w, hgt, r)


def plate_at_front(sk, y_front, depth):
    """把 XY 草图立起来贴在正面，从 y_front 往后 depth。"""
    p = Rot(90, 0, 0) * extrude(sk, amount=-depth)  # y 从 0 到 +depth
    return Pos(0, y_front, 0) * p


def split_z(shell, z0):
    lo = shell & Pos(0, 0, z0 - BIG / 2) * Box(BIG, BIG, BIG)
    hi = shell & Pos(0, 0, z0 + GAP + BIG / 2) * Box(BIG, BIG, BIG)
    return lo, hi


def split_y(shell, y0):
    fr = shell & Pos(0, y0 - BIG / 2, 0) * Box(BIG, BIG, BIG)
    bk = shell & Pos(0, y0 + GAP + BIG / 2, 0) * Box(BIG, BIG, BIG)
    return fr, bk


def box_at(dx, dy, dz, cx, cy, cz):
    return Pos(cx, cy, cz) * Box(dx, dy, dz)


# ---------- 三个方向的参数 ----------
CONCEPTS = {
    "a": dict(
        name="小电视头·暖白",
        base=dict(kind="oval", a=45, b=39, h=35, r=10),
        body=dict(kind="oval", a=29, b=24, h=37, r_top=9, r_bot=12),
        neck=dict(a=14, b=11, h=6),
        head=dict(kind="rrect", w=62, hgt=58, d=42, r_corner=14, r_edge=3.5),
        fin=dict(len=24, wid=13, t=4),
        colors=dict(shell=(0.93, 0.91, 0.87), accent=(0.62, 0.71, 0.63)),
        color_names="暖白外壳 + 灰绿点缀（鳍、脖子）",
    ),
    "b": dict(
        name="胶囊头·奶茶色",
        base=dict(kind="round", a=44, b=44, h=35, r=12),
        body=dict(kind="round", a=28, b=28, h=37, r_top=10, r_bot=12),
        neck=dict(a=13, b=13, h=6),
        head=dict(kind="stadium", w=78, hgt=52, d=40, r_corner=0, r_edge=3.5),
        fin=dict(len=24, wid=12, t=4),
        colors=dict(shell=(0.85, 0.78, 0.69), accent=(0.77, 0.48, 0.36)),
        color_names="奶茶米色外壳 + 陶土橙点缀",
    ),
    "c": dict(
        name="鹅卵石·雾蓝",
        base=dict(kind="oval", a=45, b=40, h=35, r=12),
        body=dict(kind="egg", a=32, b=26, c=24, h=35),
        neck=dict(a=12, b=10, h=4),
        head=dict(kind="ellipsoid", a=36, b=25, c=34, cut=15),
        fin=dict(len=24, wid=14, t=4),
        colors=dict(shell=(0.66, 0.74, 0.80), accent=(0.95, 0.93, 0.89)),
        color_names="雾蓝外壳 + 奶白点缀",
    ),
}


def build(cid, P):
    c = P["colors"]
    shells, inner_parts, others = [], [], []   # (名字, 形体, 颜色)
    shell_col = Color(*c["shell"])
    acc_col = Color(*c["accent"])
    dark = Color(0.06, 0.06, 0.07)
    part_col = Color(0.35, 0.55, 0.85)

    # ---------- 脚垫 + 底座 ----------
    B = P["base"]
    z0 = 1.5                        # 脚垫高 1.5，产品离桌面 1.5mm
    bh = B["h"]
    if B["kind"] == "round":
        outer = oval_prism(B["a"], B["a"], bh, B["r"], 1.5)
        inner = oval_prism(B["a"] - WALL, B["a"] - WALL, bh - WALL, B["r"] - WALL, 0.5)
    else:
        outer = oval_prism(B["a"], B["b"], bh, B["r"], 1.5)
        inner = oval_prism(B["a"] - WALL, B["b"] - WALL, bh - WALL, B["r"] - WALL, 0.5)
    outer = Pos(0, 0, z0) * outer
    inner = Pos(0, 0, z0) * inner
    base_env = outer
    base_shell = outer - inner
    bb = B["b"] if B["kind"] != "round" else B["a"]
    # 背面：电源线出口 Φ7、重启按钮帽孔 Φ6.6（按钮帽 Φ6，四周缝 0.3）
    base_shell = base_shell - Pos(0, bb, z0 + 9) * Rot(90, 0, 0) * Cylinder(3.5, 12)
    base_shell = base_shell - Pos(0, bb, z0 + 22) * Rot(90, 0, 0) * Cylinder(3.3, 12)
    # 顶面：转台孔（舵机输出轴和走线）
    base_shell = base_shell - Pos(0, 0, z0 + bh) * Cylinder(7, 8)
    # 底面分缝：底板 2.5mm 厚，下面 4 颗螺丝孔
    plate, cover = split_z(base_shell, z0 + 2.5)
    for sx, sy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
        plate = plate - Pos(sx * (B["a"] - 9) * 0.75, sy * (bb - 9) * 0.75, z0) * Cylinder(1.3, 10)
    plate = plate - Pos(0, 0, z0) * Box(30, 6, 0.6)   # 底面铭牌浅槽
    shells += [("底座上壳", cover, shell_col), ("底座底板", plate, shell_col)]
    cap = Pos(0, bb - 1.2, z0 + 22) * Rot(90, 0, 0) * Cylinder(3.0, 4.0)
    others.append(("重启按钮帽", cap, acc_col))
    for sx, sy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
        foot = Pos(sx * (B["a"] - 12), sy * (bb - 11), 0.72) * Cylinder(4, 1.44)
        others.append(("脚垫", foot, Color(0.25, 0.25, 0.25)))

    zin = z0 + 2.6
    inner_parts.append(("开发板(留位)", box_at(*ESP, 0, 15.5, zin + ESP[2] / 2), part_col))
    inner_parts.append(("转头舵机", box_at(SERVO[1], SERVO[0], SERVO[2], 0, -5.5, zin + SERVO[2] / 2), part_col))
    base_top = z0 + bh

    # ---------- 身体 ----------
    D = P["body"]
    zb = base_top + 1.0
    if D["kind"] == "egg":
        bo = egg(D["a"], D["b"], D["c"], D["h"])
        bi = egg(D["a"] - WALL, D["b"] - WALL, D["c"] - WALL, D["h"] - 2 * WALL)
        bi = Pos(0, 0, WALL) * bi
        ba, bbb = D["a"] * math.sqrt(1 - (D["h"] / 2 / D["c"]) ** 2 * 0.0), D["b"]
        side_x = D["a"]
    else:
        b_ = D["a"] if D["kind"] == "round" else D["b"]
        bo = oval_prism(D["a"], b_, D["h"], D["r_top"], D["r_bot"])
        bi = Pos(0, 0, WALL) * oval_prism(D["a"] - WALL, b_ - WALL, D["h"] - 2 * WALL,
                                          D["r_top"] - WALL, D["r_bot"] - WALL)
        side_x = D["a"]
    bo = Pos(0, 0, zb) * bo
    bi = Pos(0, 0, zb) * bi
    body_env = bo
    body_shell = bo - bi
    zc = zb + D["h"] / 2
    # 鳍的轴孔 Φ5，顶面脖子孔
    for sx in (1, -1):
        body_shell = body_shell - Pos(sx * side_x, 0, zc + 1) * Rot(0, 90, 0) * Cylinder(2.5, 12)
    body_shell = body_shell - Pos(0, 0, zb + D["h"]) * Cylinder(6, 8)
    body_shell = body_shell - Pos(0, 0, zb) * Cylinder(6, 8)
    lo, hi = split_z(body_shell, zb + D["h"] * 0.38)
    shells += [("身体下壳", lo, shell_col), ("身体上壳", hi, shell_col)]
    # 两个摆鳍舵机：前后错开、左右反向，轴朝外
    for sx, sy in [(1, -7.0), (-1, 7.0)]:
        inner_parts.append(("摆鳍舵机", box_at(SERVO[2], SERVO[1], SERVO[0], sx * 3.75, sy, zc + 1), part_col))
    # 鳍：扁的水滴形，左右是同一个零件（镜像装），离身体 0.8mm
    F = P["fin"]
    for sx in (1, -1):
        x_in = side_x + 0.8
        fin = oval_prism(F["len"] / 2, F["wid"] / 2, F["t"], 1.8, 1.8)
        fin = Rot(0, 90, 0) * (Pos(F["len"] / 2 - 6, 0, 0) * fin)   # 长边朝下，转轴离上端 6mm
        bbx = fin.bounding_box()
        fin = Pos(-bbx.min.X if sx > 0 else -bbx.max.X, 0, 0) * fin
        fin = Pos(sx * x_in, 0, zc + 1) * Rot(25, 0, 0) * fin       # 往后斜 25°，像收着的小鳍
        others.append(("鳍", fin, acc_col))
    body_top = zb + D["h"]

    # ---------- 脖子 ----------
    N = P["neck"]
    zn = body_top + 0.5
    neck = Pos(0, 0, zn) * oval_prism(N["a"], N["b"], N["h"], 1.0, 1.0)
    others.append(("脖子", neck, acc_col))

    # ---------- 头 ----------
    H = P["head"]
    zh = zn + N["h"] + 0.5
    if H["kind"] == "ellipsoid":
        a, b, cc, cut = H["a"], H["b"], H["c"], H["cut"]
        ho = ellipsoid(a, b, cc) & Pos(0, -cut + BIG / 2, 0) * Box(BIG, BIG, BIG)
        hi_ = ellipsoid(a - WALL, b - WALL, cc - WALL) & Pos(0, -cut + WALL + BIG / 2, 0) * Box(BIG, BIG, BIG)
        # 让头底面平一点，好坐在脖子上
        flat = cc * 0.93
        ho = ho & Pos(0, 0, -flat + BIG / 2) * Box(BIG, BIG, BIG)
        ho = ho & Pos(0, 0, cc * 0.98 - BIG / 2) * Box(BIG, BIG, BIG)   # 头顶削一个小平面，避开椭球极点
        hi_ = hi_ & Pos(0, 0, -flat + WALL + BIG / 2) * Box(BIG, BIG, BIG)
        k = math.sqrt(1 - (cut / b) ** 2)
        fw, fh = 2 * a * k, 2 * cc * k
        face_kind, inset, rr = "ellipse", 3.5, 0
        y_front = -cut
        hz_off = flat
        half_w = a
        side_x_head = a
    else:
        w, hgt, d = H["w"], H["hgt"], H["d"]
        ho = face_prism(H["kind"], w, hgt, d, H["r_corner"], H["r_edge"])
        hi_ = face_prism(H["kind"], w - 2 * WALL, hgt - 2 * WALL, d - 2 * WALL,
                         max(H["r_corner"] - WALL, 1), max(H["r_edge"] - WALL, 0.8))
        fw, fh = w, hgt
        face_kind, inset, rr = H["kind"], 5.0, H["r_corner"] - 5.0
        y_front = -d / 2
        hz_off = hgt / 2
        half_w = w / 2
        side_x_head = w / 2
    hzc = zh + hz_off           # 头中心高度
    ho = Pos(0, 0, hzc) * ho
    hi_ = Pos(0, 0, hzc) * hi_
    head_env = ho
    head_shell = ho - hi_
    # 脸：显示面板凹进 1.2，面板上表面比外壳低 0.4
    pw, ph = fw - 2 * inset, fh - 2 * inset
    psk = face_sketch(face_kind, pw, ph, max(rr, 2))
    pocket = Pos(0, 0, hzc) * plate_at_front(psk, y_front - 1, 2.2)
    head_shell = head_shell - pocket
    win = Pos(0, 0, hzc) * plate_at_front(RectangleRounded(SCREEN[0] - 1, SCREEN[1] - 1, 4.5), y_front, 6)
    head_shell = head_shell - win
    psk2 = face_sketch(face_kind, pw - 0.3, ph - 0.3, max(rr - 0.15, 1.9))
    panel = Pos(0, 0, hzc) * plate_at_front(psk2, y_front + 0.4, 0.7)
    others.append(("脸面板(黑)", panel, dark))
    mic_dz = 0.0 if H["kind"] == "stadium" else 4.0
    # 两侧耳朵：麦克风孔，7 个 Φ1.2
    for sx in (1, -1):
        for (u, v) in [(0, 0), (3, 0), (-3, 0), (1.5, 2.6), (-1.5, 2.6), (1.5, -2.6), (-1.5, -2.6)]:
            head_shell = head_shell - Pos(sx * side_x_head, u, hzc + mic_dz + v) * Rot(0, 90, 0) * Cylinder(0.6, 14)
    # 底部脖子孔
    head_shell = head_shell - Pos(0, 0, zh) * Cylinder(6, 8)
    fr, bk = split_y(head_shell, 8.0)
    shells += [("头前壳", fr, shell_col), ("头后壳", bk, shell_col)]
    # 头里：屏、点头舵机、两个麦克风
    yi = y_front + WALL + 0.1
    inner_parts.append(("屏幕模块", box_at(SCREEN[0], SCREEN_T, SCREEN[1], 0, yi + SCREEN_T / 2, hzc), part_col))
    sy0 = yi + SCREEN_T + 2
    inner_parts.append(("点头舵机", box_at(SERVO[2], SERVO[1], SERVO[0], 0, sy0 + SERVO[1] / 2, hzc - 8), part_col))
    for sx in (1, -1):
        if H["kind"] == "ellipsoid":
            mx = 25.5
        elif H["kind"] == "stadium":
            ri = H["hgt"] / 2 - WALL
            mx = (H["w"] / 2 - H["hgt"] / 2) + math.sqrt(ri ** 2 - (MIC[1] / 2 + mic_dz) ** 2) - MIC[2] / 2 - 0.4
        else:
            mx = side_x_head - WALL - 0.1 - MIC[2] / 2
        inner_parts.append(("麦克风", box_at(MIC[2], MIC[0], MIC[1], sx * mx, 0, hzc + mic_dz), part_col))

    envs = [base_env, body_env, head_env]
    return shells, inner_parts, others, envs


def check_fit(shells, inner_parts, envs):
    problems = []
    env = envs[0] + envs[1] + envs[2]
    for n, p, _ in inner_parts:
        out = (p - env).volume
        if out > 0.5:
            problems.append(f"{n} 有 {out:.0f}mm³ 露在外壳外")
        for sn, s, _ in shells:
            v = (p & s).volume
            if v > 0.05:
                problems.append(f"{n} 和 {sn} 相碰 {v:.1f}mm³")
    return problems


def main():
    out = {"concepts": [], "chosen": "a"}
    for cid, P in CONCEPTS.items():
        shells, inner_parts, others, envs = build(cid, P)
        problems = check_fit(shells, inner_parts, envs)
        kids = []
        for n, s, col in shells + others + inner_parts:
            s.label, s.color = n, col
            kids.append(s)
        asm = Compound(children=kids, label=f"concept_{cid}")
        bb = asm.bounding_box()
        size = [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]
        export_step(asm, os.path.join(HERE, f"concept_{cid}.step"))
        export_gltf(asm, os.path.join(HERE, f"concept_{cid}.glb"), binary=True,
                    linear_deflection=0.05, angular_deflection=0.2)
        print(cid, P["name"], size, "OK" if not problems else problems)
        out["concepts"].append({"id": cid, "name": P["name"], "size_mm": size,
                                "fits": not problems, "problems": problems})
    with open(os.path.join(HERE, "_fit.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
