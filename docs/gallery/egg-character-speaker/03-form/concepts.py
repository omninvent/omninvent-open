"""第 3 步：三个外形方向（参数化）。
坐标：X 左右（宽），Y 前后（-Y 是正面，屏幕朝 -Y），Z 竖直向上。单位毫米。
关键零件按真实尺寸放成方块/圆柱；尺寸没查到的用“占位包络”，在 PARTS 里写明。
运行：python concepts.py  → 生成 concept_a/b/c 的 .glb 和 .step，并打印装得下的检查结果。
"""
import json, math, os, sys
import numpy as np
from build123d import (Box, Cylinder, Compound, Color, Edge, Face, Wire, Line, Spline,
                       Plane, Axis, Pos, Rot, Location, revolve, scale, export_gltf, export_step)

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- 关键零件（来自 02-plan/plan.json） ----------------
PARTS = {
    # 一体板：plan 里尺寸 unknown。按 1.85 版官方写的 55×55 当上限包络（1.46 版应更小），厚 15 为假设。
    "board": dict(w=55.0, h=55.0, t=15.0, src="占位包络：长宽按 1.85 版 55×55 毫米取上限，厚 15 毫米是假设，到货要量"),
    # 屏幕玻璃+显示模组：直径和厚度未查到，按 40 毫米直径、7 毫米厚占位
    "screen": dict(d=40.0, t=7.2, src="占位：玻璃外径约 40 毫米为估计，未查到"),
    # 灯环：厂家页外径 70、内径 49；厚度没写，按 4 毫米占位
    "ring": dict(od=70.0, id=49.0, t=4.0, src="外径/内径来自厂家页；厚 4 毫米是假设"),
    # 喇叭：库里尺寸 70×30×16
    "speaker": dict(l=70.0, h=30.0, t=16.0, src="零件库"),
}
WALL = 3.0      # 壁厚
SEAM = 0.5      # 分缝宽
FOOT_H = 1.5    # 脚垫高度（离桌面）
RECESS = 0.4    # 面板、屏幕比外壳低多少

# ---------------- 颜色 ----------------
def C(r, g, b, a=1.0):
    return (r, g, b, a)
BLACK_SCREEN = C(0.02, 0.02, 0.025)
PART_COLOR = C(0.35, 0.6, 0.35)   # 内部零件（被外壳挡住，看不到）
SPK_COLOR = C(0.15, 0.15, 0.15)
FOOT = C(0.18, 0.18, 0.18)

# ---------------- 外形轮廓工具 ----------------
def egg_points(width, top, k, r_bottom):
    """蛋形：大头朝上。返回 (r,z) 轮廓点，从底部圆角开始到顶点。"""
    phis = np.linspace(math.pi * 0.98, 0, 400)
    raw = [(math.sin(p) * (1 + k * math.cos(p)), -math.cos(p)) for p in phis]  # z 向上
    rmax = max(r for r, _ in raw)
    A = (width / 2) / rmax
    # 找到半径 = r_bottom 的那一刻（下部）当作底面
    pts = [(A * r, z) for r, z in raw]
    i0 = next(i for i, (r, z) in enumerate(pts) if r >= r_bottom)
    zb = pts[i0][1]
    h_unit = top / (pts[-1][1] - zb)  # 让高度 = top
    pts = [(r, (z - zb) * h_unit) for r, z in pts[i0:]]
    return pts


def build_profile(key_pts, start_tan=(1, 0), end_tan=(-1, 0)):
    """key_pts: [(r,z),...] 从底面内侧一点开始，到 (0, top) 结束。返回外轮廓样条 Edge。"""
    vpts = [(r, 0, z) for r, z in key_pts]
    # 端点切线不按全长放大（scale=False），否则顶点处会鼓出一个包
    return Edge.make_spline(vpts, tangents=[(start_tan[0], 0, start_tan[1]), (end_tan[0], 0, end_tan[1])], scale=False)


def solid_from_spline(sp):
    p0 = sp.position_at(0)
    p1 = sp.position_at(1)
    w = Wire([sp, Line((p1.X, 0, p1.Z), (0, 0, p0.Z)) if abs(p1.X) > 1e-6 else Line((0, 0, p1.Z), (0, 0, p0.Z)),
              Line((0, 0, p0.Z), (p0.X, 0, p0.Z))])
    return revolve(Face(w), Axis.Z, 360)


def offset_spline(sp, d, n=90):
    """把外轮廓向里平移 d，得到内轮廓。"""
    pts = []
    for u in np.linspace(0, 1, n):
        p = sp.position_at(u); t = sp.tangent_at(u)
        nx, nz = -t.Z, t.X  # 向内法线
        L = math.hypot(nx, nz)
        pts.append((p.X + d * nx / L, p.Z + d * nz / L))
    pts[-1] = (0.0, pts[-1][1])
    pts[0] = (pts[0][0], sp.position_at(0).Z + d)
    # 去掉太密的点和贴近中轴的点，避免样条打圈
    end = (0.0, pts[-1][1])
    clean = [pts[0]]
    for q in pts[1:-1]:
        if q[0] > 2.5 and math.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 3:
            clean.append(q)
    clean.append(end)
    return build_profile(clean)


def sample_r(sp, n=600):
    zs, rs = [], []
    for u in np.linspace(0, 1, n):
        p = sp.position_at(u); zs.append(p.Z); rs.append(p.X)
    zs, rs = np.array(zs), np.array(rs)
    def r_at(z):
        # 取这一高度上最大的半径（轮廓可能不单调）
        idx = np.where(np.abs(zs - z) < 0.6)[0]
        return float(rs[idx].max()) if len(idx) else 0.0
    return r_at


def halfspace_z(z_lo, z_hi):
    return Pos(0, 0, (z_lo + z_hi) / 2) * Box(400, 400, z_hi - z_lo)


def stadium_y(w, h, depth, x, y, z):
    """沿 Y 方向的跑道形开孔（接口、散热缝）。"""
    r = h / 2
    core = Pos(x, y, z) * Box(max(w - h, 0.01), depth, h)
    c1 = Pos(x - (w - h) / 2, y, z) * Rot(90, 0, 0) * Cylinder(r, depth)
    c2 = Pos(x + (w - h) / 2, y, z) * Rot(90, 0, 0) * Cylinder(r, depth)
    return core + c1 + c2


def cyl_y(r, y0, y1, x=0, z=0):
    """沿 Y 轴的圆柱，从 y0 到 y1。"""
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, abs(y1 - y0))


# ---------------- 通用装配 ----------------
def make_concept(cfg):
    sy = cfg.get("sy", 1.0)
    outer_sp = build_profile(cfg["profile"])
    inner_sp = offset_spline(outer_sp, WALL)
    outer = solid_from_spline(outer_sp)
    inner = solid_from_spline(inner_sp)
    if sy != 1.0:
        outer = scale(outer, by=(1, sy, 1))
        inner = scale(inner, by=(1, sy, 1))
    r_out = sample_r(outer_sp)
    r_in = sample_r(inner_sp)
    top = outer_sp.position_at(1).Z
    shell = outer - inner

    # ---- 正面：圆形面板（磨砂导光）+ 屏幕 ----
    zf, Rf = cfg["face_z"], cfg["face_r"]
    # 面板所在平面：取面板外圈一周上外壳最靠后的一点，保证一圈都有边
    F = min(sy * math.sqrt(max(r_out(zf + Rf * math.sin(a)) ** 2 - (Rf * math.cos(a)) ** 2, 0))
            for a in np.linspace(0, 2 * math.pi, 120))
    yP = -F + RECESS                      # 面板正面
    shell = shell - cyl_y(Rf, -300, yP + 2.0, 0, zf)          # 面板座
    shell = shell - cyl_y(Rf - 3, yP + 1.9, yP + 12, 0, zf)  # 透光口，留 3 毫米台阶托住面板
    plate = cyl_y(Rf - 0.3, yP, yP + 2.0, 0, zf) - cyl_y(PARTS["screen"]["d"] / 2 + 0.5, -300, 300, 0, zf)
    screen = cyl_y(PARTS["screen"]["d"] / 2, yP + RECESS, yP + RECESS + PARTS["screen"]["t"], 0, zf)
    rg = PARTS["ring"]
    ring = cyl_y(rg["od"] / 2, yP + 2.6, yP + 2.6 + rg["t"], 0, zf) - cyl_y(rg["id"] / 2, -300, 300, 0, zf)
    bd = PARTS["board"]
    yb0 = yP + RECESS + PARTS["screen"]["t"] + 0.2
    board = Pos(0, yb0 + bd["t"] / 2, zf) * Box(bd["w"], bd["t"], bd["h"])

    # ---- 喇叭 ----
    sp = PARTS["speaker"]
    if cfg["speaker"] == "front":      # 竖放，喇叭口朝前下方的织物带
        zs0 = cfg["spk_z"]
        ext = min(sy * math.sqrt(max(r_in(z) ** 2 - (sp["l"] / 2 + 1) ** 2, 0)) for z in np.linspace(zs0, zs0 + sp["h"], 15))
        ys = -ext + 1.5
        speaker = Pos(0, ys + sp["t"] / 2, zs0 + sp["h"] / 2) * Box(sp["l"], sp["t"], sp["h"])
    else:                               # 平放，喇叭口朝下，声音从下半圈织物出来
        zs0 = cfg["spk_z"]
        speaker = Pos(0, cfg.get("spk_y", 0), zs0 + sp["t"] / 2) * Box(sp["l"], sp["h"], sp["t"])

    # ---- 顶部按键（静音/唤醒），直径 12，四周 0.3 缝，行程约 1.5 ----
    btn_r = 6.0
    shell = shell - Pos(0, 0, top - 6) * Cylinder(btn_r + 0.3, 20)
    button = Pos(0, 0, top - 1.8) * Cylinder(btn_r, 3.0)
    button = button.fillet(0.8, button.edges().sort_by(Axis.Z)[-1:])

    # ---- 背面：USB-C 口、散热缝 ----
    zu = cfg["usb_z"]
    shell = shell - stadium_y(12.5, 7.0, 40, 0, sy * r_out(zu), zu)
    for i in range(5):
        zv = zf - 12 + i * 6
        shell = shell - stadium_y(22, 2.2, 30, 0, sy * r_out(zv) - 2, zv)

    # ---- 分件：按高度切开，分缝 0.5 ----
    cuts = cfg["cuts"]  # 从下到上的分缝高度
    bounds = [-1] + cuts + [top + 50]
    pieces = []
    for i in range(len(bounds) - 1):
        lo = bounds[i] + (SEAM / 2 if i > 0 else 0)
        hi = bounds[i + 1] - (SEAM / 2 if i < len(bounds) - 2 else 0)
        pieces.append(shell & halfspace_z(lo, hi))

    # ---- 织物出声带：带上做一圈竖缝，表面向里收 0.6 ----
    band_idx = cfg.get("band_idx")
    if band_idx is not None:
        band = pieces[band_idx]
        z_lo, z_hi = bounds[band_idx] + SEAM / 2, bounds[band_idx + 1] - SEAM / 2
        # 表面收 0.6：用略小的外形求交
        o2 = solid_from_spline(offset_spline(outer_sp, 0.6))
        if sy != 1.0:
            o2 = scale(o2, by=(1, sy, 1))
        try:
            b2 = band & o2
            if b2.volume > 0.5 * band.volume:
                band = b2
        except Exception:
            pass
        n = cfg.get("slots", 48)
        hz = (z_hi - z_lo) - 6
        zc = (z_lo + z_hi) / 2
        rmax = max(r_out(z) for z in np.linspace(z_lo, z_hi, 10))
        for j in range(n):
            a = 360 * j / n
            th = math.radians(90 + a)  # 这条缝所在的方向
            re = rmax * sy / math.sqrt((sy * math.cos(th)) ** 2 + math.sin(th) ** 2)
            band = band - (Rot(0, 0, a) * Pos(0, re, zc) * Box(1.6, 30, hz))
        pieces[band_idx] = band

    # ---- 脚垫 ----
    rb = cfg["profile"][0][0]
    feet = []
    for j in range(4):
        a = math.radians(45 + 90 * j)
        rr = rb - 6
        feet.append(Pos(rr * math.cos(a), sy * rr * math.sin(a), -FOOT_H / 2) * Cylinder(4.5, FOOT_H))

    lift = Pos(0, 0, FOOT_H)
    col = cfg["colors"]
    items = []
    for i, p in enumerate(pieces):
        nm = cfg["piece_names"][i]
        items.append((lift * p, nm, col["band"] if i == band_idx else col["shell"]))
    items += [
        (lift * plate, "正面导光面板（磨砂）", col["plate"]),
        (lift * screen, "圆屏玻璃", BLACK_SCREEN),
        (lift * button, "顶部按键", col["accent"]),
        (lift * ring, "灯环（内部）", PART_COLOR),
        (lift * board, "圆屏一体板（内部，占位包络）", PART_COLOR),
        (lift * speaker, "喇叭（内部）", SPK_COLOR),
    ]
    for j, f in enumerate(feet):
        items.append((lift * f, f"脚垫{j+1}", FOOT))

    # ---- 装得下检查：内部零件不能伸出外壳内腔 ----
    inner_l = lift * inner
    fit = {}
    for shape, nm, _ in items:
        if "内部" in nm:
            out = shape - inner_l
            v = out.volume if out is not None else 0
            fit[nm] = round(v, 1)
    bb = Compound([s for s, _, _ in items]).bounding_box()
    size = [round(bb.size.X, 1), round(bb.size.Y, 1), round(bb.size.Z, 1)]
    return items, fit, size


def export(items, stem):
    children = []
    for s, nm, c in items:
        s.label = nm
        s.color = Color(*c)
        children.append(s)
    comp = Compound(children=children, label=stem)
    export_step(comp, os.path.join(HERE, stem + ".step"))
    export_gltf(comp, os.path.join(HERE, stem + ".glb"), binary=True,
                linear_deflection=0.05, angular_deflection=0.15)


# ---------------- 三个方向 ----------------
def cfg_a():
    W, TOP = 104.0, 146.0
    pts = egg_points(W, TOP, k=0.16, r_bottom=36)
    prof = [(33.0, 0.0)] + [p for p in pts if p[1] > 4][::12] + [(0.0, TOP)]
    return dict(
        profile=prof, face_z=95, face_r=40, speaker="front", spk_z=19,
        cuts=[16, 51], band_idx=1, usb_z=9, slots=56,
        piece_names=["底座（带 USB-C 口）", "织物出声带（套在外面的环）", "上壳（脸）"],
        colors=dict(shell=C(0.93, 0.91, 0.86), band=C(0.64, 0.63, 0.60), plate=C(0.97, 0.97, 0.96, 0.88),
                    accent=C(0.91, 0.55, 0.33)),
    )


def cfg_b():
    # 球形头 + 平滑收腰颈部 + 低矮圆座；喇叭平放在圆座里，圆座侧面一圈织物出声
    R, zc = 50.0, 82.0
    sph = []
    for deg in np.linspace(145, 0, 16):
        p = math.radians(deg)
        sph.append((R * math.sin(p), zc + R * math.cos(p)))
    sph = [p for p in sph if p[0] > 12]
    prof = [(40.0, 0.0), (43.6, 3.5), (44.0, 12.0), (43.4, 22.0), (38.0, 28.5), (29.0, 33.5)] + sph + [(0.0, zc + R)]
    return dict(
        profile=prof, face_z=84, face_r=40, speaker="down", spk_z=5, spk_y=0,
        cuts=[9, 28], band_idx=1, usb_z=5.2, slots=64,
        piece_names=["底盘（带 USB-C 口和脚垫）", "圆座织物出声带（套在外面的环）", "球形头（脸，连颈部）"],
        colors=dict(shell=C(0.20, 0.21, 0.23), band=C(0.36, 0.37, 0.39), plate=C(0.92, 0.92, 0.93, 0.88),
                    accent=C(0.80, 0.80, 0.78)),
    )


def cfg_c():
    W, TOP = 108.0, 144.0
    pts = egg_points(W, TOP, k=0.10, r_bottom=38)
    prof = [(35.0, 0.0)] + [p for p in pts if p[1] > 4][::12] + [(0.0, TOP)]
    return dict(
        profile=prof, sy=0.76, face_z=93, face_r=40, speaker="front", spk_z=17,
        cuts=[14, 49], band_idx=1, usb_z=9, slots=56,
        piece_names=["底座（带 USB-C 口）", "织物出声带（套在外面的环）", "上壳（脸）"],
        colors=dict(shell=C(0.96, 0.96, 0.95), band=C(0.80, 0.73, 0.62), plate=C(0.98, 0.98, 0.98, 0.88),
                    accent=C(0.62, 0.46, 0.32)),
    )


if __name__ == "__main__":
    which = sys.argv[1:] or ["a", "b", "c"]
    report = {}
    for k in which:
        cfg = {"a": cfg_a, "b": cfg_b, "c": cfg_c}[k]()
        items, fit, size = make_concept(cfg)
        export(items, f"concept_{k}")
        report[k] = dict(size_mm=size, outside_volume_mm3=fit)
        print(k, json.dumps(report[k], ensure_ascii=False))
    with open(os.path.join(HERE, "fit_report.json"), "w") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
