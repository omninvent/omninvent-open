"""第 5 步：结构。方向 A「软方块」做成能打印、能装的外壳。
运行：python 05-structure/assembly.py
坐标：正面（屏）朝 -y；z 竖直，桌面 z=0，单位毫米。左右按“站在成品后面朝前看”：+x 是左，-x 是右。
"""
import json, math, os
from build123d import *

HERE = os.path.dirname(os.path.abspath(__file__))

# ================= 参数区 =================
# --- 外壳（03-form 方向 A） ---
W, D = 88.0, 64.0          # 机身长、宽（03-form）
RV = 14.0                  # 竖边圆角（03-form references）
WALL = 2.4                 # 侧壁厚
FLOOR = 2.0                # 底板厚
TOP_T = 2.0                # 磨砂顶盖顶板厚（透光层）
FOOT_H = 1.5               # 硅胶脚垫高（猜的，常见 10×1.5 毫米圆垫）
Z0 = FOOT_H                # 外壳底面
Z_TRAY = 12.75             # 底壳上沿
SEAM = 0.5                 # 分缝宽（看得见的细缝）
Z_BODY0 = Z_TRAY + SEAM    # 13.25 主体下沿
Z_BODY1 = 49.25            # 主体上沿
Z_CAP0 = Z_BODY1 + SEAM    # 49.75 顶盖下沿
H = 56.0                   # 顶盖顶面
LIP_H, LIP_T, FIT = 2.0, 1.2, 0.25     # 止口高、厚，定位配合每边间隙
Z_LIP_TOP = Z_TRAY + LIP_H             # 14.75 底壳止口顶
Z_REB = Z_LIP_TOP + FIT                # 15.0 主体下沿内侧让位槽顶
INX, INY, INR = W / 2 - WALL, D / 2 - WALL, RV - WALL   # 内腔半长 41.6、半宽 29.6、内圆角 11.6

# --- 托板（编码器和灯环装在上面） ---
PL_Z0, PL_T = 47.0, 3.0    # 托板底面、厚
PL_INSET = 2.0             # 托板外缘离内壁
PL_FRONT_Y = -24.4         # 托板前沿（让开屏）
LEDGE_X, LEDGE_Y = 36.5, 4.0           # 托板螺丝位置（左右各一）

# --- 买来的零件（尺寸出处见注释） ---
RING_C = (0.0, 2.0)        # 灯环和旋钮的中心
RING_OD, RING_ID = 47.0, 26.0          # 灯环外径/内径：DFRobot 尺寸图
RING_PCB, RING_LED = 1.6, 1.6          # 灯环板厚、灯珠高：猜的（常见 1.6 板 + 5050 灯珠），到货要量
SCR_W, SCR_H, SCR_PCB = 40.5, 37.5, 1.6               # 屏模块板：40.5×37.5 微雪尺寸图；板厚猜的
SCR_GLASS = (35.0, 22.0, 1.4)          # 屏玻璃外形：猜的（1.3 寸常见），到货要量
SCR_AA = (29.42, 14.7)                 # 屏发光区：微雪尺寸图
SCR_HOLE = (35.5, 32.5, 2.2)           # 安装孔距：微雪尺寸图；孔径没标，2.2 是猜的
MCU_L, MCU_W, MCU_PCB = 23.5, 18.0, 1.0               # ESP32-C3-Zero：23.5×18 微雪尺寸图；板厚猜的
USB_W, USB_D, USB_H, USB_OVER = 9.0, 7.4, 3.2, 0.7    # 板上 USB-C 座：常见规格，伸出板边 0.7 是猜的
ENC_BW, ENC_BD, ENC_BH = 12.0, 12.4, 6.5              # 编码器本体：猜的（厂家只写 11 毫米规格）
ENC_BUSH_D, ENC_BUSH_H = 7.0, 5.0      # 螺纹套 M7、长 5：猜的
ENC_SHAFT_D, ENC_SHAFT_FLAT, ENC_SHAFT_L = 6.0, 4.5, 20.0   # 轴径 6（D 形，平面处 4.5 猜的），轴长 20 厂家值（从安装面算）
SPK_L, SPK_W, SPK_T = 35.0, 20.0, 3.5  # 小喇叭：DFRobot 商品页
PB_L, PB_W, PB_T = 30.0, 20.0, 1.6     # 配电洞洞板：04-wiring 估的 30×20
KNOB_D, KNOB_H = 26.0, 14.0

# --- 摆放 ---
SCR_Z0 = 16.2                          # 屏模块下沿（落在挡块上）
SCR_GLASS_Y = -INY + 0.1               # 屏玻璃前面离前壁内面 0.1
SCR_ZC = SCR_Z0 + SCR_H / 2            # 34.95 屏中心高
MCU_C = (-20.6, 29.6 - 0.3 - USB_OVER - MCU_L / 2)   # 主控中心，USB 朝后
MCU_Z0 = Z0 + FLOOR + 1.5              # 主控板底面（垫在两条筋上）
SPK_C = (10.6, INY - 0.5 - SPK_W / 2)  # 喇叭中心，出声面朝后
SPK_Z0 = Z0 + FLOOR + 1.5
PB_C = (-2.0, -14.0)                   # 配电小板中心
PB_Z0 = Z0 + FLOOR + 2.0
ENC_MOUNT_Z = PL_Z0                    # 编码器安装面贴托板底面
CORNER_D, BOSS_R = 8.1, 4.0            # 角上螺丝柱：离内圆角中心 8.1，半径 4（铜螺母周围 2 毫米壁）
CORNERS = [(sx * (INX - INR + CORNER_D / math.sqrt(2)), sy * (INY - INR + CORNER_D / math.sqrt(2)))
           for sx in (-1, 1) for sy in (-1, 1)]
FEET = [(sx * 24.0, sy * 18.0) for sx in (-1, 1) for sy in (-1, 1)]


# ================= 小工具 =================
def rr(w, d, r):
    return RectangleRounded(w, d, r)


def inner_prof(o=0.0):
    """内腔轮廓向外偏 o（负数向里）。"""
    return rr(2 * INX + 2 * o, 2 * INY + 2 * o, INR + o)


def slab(face, z0, z1, taper=0):
    return extrude(Pos(0, 0, z0) * face, amount=z1 - z0, taper=taper)


def cyl(r, z0, z1, x=0, y=0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def one(shape):
    """合成一个实体；不是一个就报错。"""
    sol = shape.solids()
    if len(sol) != 1:
        raise RuntimeError(f"应为 1 个实体，实际 {len(sol)}")
    return sol[0]


OUTER = rr(W, D, RV)

# ================= 打印件 =================
def make_tray():
    """底壳：底板 + 一圈矮墙 + 墙上内侧止口。"""
    s = slab(OUTER, Z0, Z_TRAY) - slab(inner_prof(), Z0 + FLOOR, Z_TRAY + 1)
    s = chamfer(s.edges().group_by(Axis.Z)[0], length=2.0, length2=1.0)   # 底边斜角（竖 2 横 1，不用支撑）
    lip = slab(inner_prof(LIP_T), Z_TRAY - 0.5, Z_LIP_TOP) - slab(inner_prof(), Z_TRAY - 1, Z_LIP_TOP + 1)
    lip -= box(-4.0, 4.0, INY - 1, INY + 5, Z_TRAY - 1, Z_LIP_TOP + 1)      # 防呆缺口：对主体背面的凸键
    s = s + lip
    zf = Z0 + FLOOR - 0.5
    # 角上螺丝柱（M3 过孔 + 底面 90 度沉头，斜的沉头孔不用支撑）
    for (x, y) in CORNERS:
        s += cyl(BOSS_R, zf, Z_REB, x, y)
    for (x, y) in CORNERS:
        s -= cyl(1.7, Z0 - 1, Z_REB + 1, x, y)
        s -= Pos(x, y, Z0 - 0.01) * Cone(3.3, 1.6, 1.7, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # 主控小槽：三面挡边（每边 0.4 间隙）+ 两条垫筋，USB 那头顶着后壁
    mx, my = MCU_C
    ax0, ax1 = mx - MCU_W / 2 - 0.4, mx + MCU_W / 2 + 0.4
    ay0 = my - MCU_L / 2 - 0.4
    zt = MCU_Z0 + MCU_PCB + 1.0
    s += box(ax0 - 1.2, ax0, ay0 - 1.2, INY + 0.5, zf, zt) + box(ax1, ax1 + 1.2, ay0 - 1.2, INY + 0.5, zf, zt)
    s += box(ax0 - 1.2, ax1 + 1.2, ay0 - 1.2, ay0, zf, zt)
    for dx in (-6, 6):
        s += box(mx + dx - 1, mx + dx + 1, ay0 + 1.5, my + MCU_L / 2 - 1, zf, MCU_Z0)
    # 喇叭小槽：垫高 1.5，左右前三面挡边，出声面贴后壁
    sx, sy = SPK_C
    bx0, bx1 = sx - SPK_L / 2 - 0.4, sx + SPK_L / 2 + 0.4
    by0 = sy - SPK_W / 2 - 0.4
    s += box(bx0 + 0.4, bx1 - 0.4, by0 + 0.4, INY + 0.5, zf, SPK_Z0)
    s += box(bx1, bx1 + 1.2, by0 - 1.2, INY + 0.5, zf, SPK_Z0 + 2.5)
    s += box(bx0 - 1.2, bx0, by0 - 1.2, INY + 0.5, zf, SPK_Z0 + 0.8)          # 这一边矮，让开引线焊片
    s += box(bx0 - 1.2, bx1 + 1.2, by0 - 1.2, by0, zf, SPK_Z0 + 2.5)
    # 配电小板：两条垫筋 + 四角挡块
    px, py = PB_C
    for dy in (-1, 1):
        s += box(px - PB_L / 2 + 1, px + PB_L / 2 - 1, py + dy * (PB_W / 2 - 1.5) - 1, py + dy * (PB_W / 2 - 1.5) + 1, zf, PB_Z0)
    for cx in (-1, 1):
        for cy in (-1, 1):
            x0 = px + cx * (PB_L / 2 + 0.4)
            y0 = py + cy * (PB_W / 2 + 0.4)
            s += box(min(x0, x0 + cx * 2), max(x0, x0 + cx * 2), min(y0 - cy * 4, y0 + cy * 2), max(y0 - cy * 4, y0 + cy * 2), zf, PB_Z0 + PB_T + 1.0) \
                - box(px - PB_L / 2 - 0.4, px + PB_L / 2 + 0.4, py - PB_W / 2 - 0.4, py + PB_W / 2 + 0.4, zf, PB_Z0 + 5)
    # 背面开孔：USB-C（两头圆，顶上平的一段只有 5.5 毫米）、出声竖槽
    uzc = MCU_Z0 + MCU_PCB + USB_H / 2
    s -= Pos(mx, INY + WALL / 2, uzc) * Rot(90, 0, 0) * extrude(SlotOverall(13.0, 7.5), amount=6, both=True)
    for i in range(8):
        gx = sx - 11.2 + i * 3.2
        s -= box(gx - 0.8, gx + 0.8, INY - 1, D / 2 + 1, SPK_Z0, SPK_Z0 + 4.5)
    return s


def make_body():
    """主体：上下通的套筒，下沿内侧让出止口的位置。"""
    s = slab(OUTER, Z_BODY0, Z_BODY1) - slab(inner_prof(), Z_BODY0 - 1, Z_BODY1 + 1)
    reb = inner_prof(LIP_T + FIT)
    cut = slab(reb, Z_BODY0 - 0.5, Z_REB) + slab(reb, Z_REB, Z_REB + 2.6, taper=30)
    s = s - cut
    # 屏窗：比发光区每边大约 1 毫米；窗顶 31 毫米宽，立着打时窗里加一小块支撑
    ww, wh = SCR_AA[0] + 2.1, SCR_AA[1] + 2.3
    wz0, wz1 = SCR_ZC - wh / 2, SCR_ZC + wh / 2
    s -= Pos(0, -INY - WALL / 2, SCR_ZC) * Rot(90, 0, 0) * extrude(rr(ww, wh, 1.5), amount=4, both=True)
    # 屏的滑槽：左右各一条，屏从上面插下去，落在下面的挡块上
    by_back = SCR_GLASS_Y + SCR_GLASS[2] + SCR_PCB
    for sx in (-1, 1):
        g0, g1 = sorted((sx * (SCR_W / 2 + 0.4), sx * 24.0))
        s += box(g0, g1, -INY - 1.95, by_back + 1.6, Z_REB, Z_BODY1 - 0.5)
        l0, l1 = sorted((sx * 18.75, sx * 24.0))
        s += box(l0, l1, by_back + 0.4, by_back + 1.6, Z_REB, Z_BODY1 - 0.5)
        t0, t1 = sorted((sx * 17.0, sx * 24.0))
        s += box(t0, t1, -INY - 1.95, by_back + 1.6, Z_REB, SCR_Z0)
    # 角上螺丝柱：下面压 M3 热熔铜螺母，接底壳上来的螺丝
    for (x, y) in CORNERS:
        s += cyl(BOSS_R, Z_REB, 25.0, x, y)
        k = 1.4 / math.sqrt(2)                       # 往角里补一块，和让位槽上方的壁连成一体，不留细缝
        s += cyl(BOSS_R, Z_REB, 25.0, x + math.copysign(k, x), y + math.copysign(k, y))
    for (x, y) in CORNERS:
        s -= cyl(2.0, Z_REB - 1, Z_REB + 6.0, x, y)
    # 托板的两个支座：顶上压 M3 铜螺母；下面是陡锥，立着打不用支撑
    for sx in (-1, 1):
        x, y = sx * LEDGE_X, LEDGE_Y
        s += cyl(5.7, PL_Z0 - 6, PL_Z0, x, y)
        s += Pos(x, y, PL_Z0 - 6 - 6.5) * Cone(0.8, 5.7, 6.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
        s -= cyl(2.0, PL_Z0 - 5.5, PL_Z0 + 1, x, y)
    s = s & slab(OUTER, Z_BODY0 - 1, Z_BODY1 + 1)   # 锥伸出外面的部分去掉
    # 防呆凸键：背面正中，插进底壳止口的缺口
    s += box(-3.75, 3.75, INY - 1.0, INY + LIP_T + FIT + 0.5, Z_BODY0, Z_REB + 0.5)
    return s


def make_plate():
    s = slab(inner_prof(-PL_INSET), PL_Z0, PL_Z0 + PL_T)
    s -= box(-50, 50, -50, PL_FRONT_Y, PL_Z0 - 1, PL_Z0 + PL_T + 1)
    x, y = RING_C
    zt = PL_Z0 + PL_T
    s += cyl(RING_OD / 2 + 1.7, zt - 0.5, zt + 1.7, x, y) - cyl(RING_OD / 2 + 0.5, zt - 1, zt + 2, x, y)   # 灯环定位圈
    for sx in (-1, 1):
        s += cyl(2.3, zt - 0.5, H - TOP_T, x + sx * 10.0, y)                # 顶盖螺丝柱（M2 自攻）
    s -= cyl(ENC_BUSH_D / 2 + 0.4, PL_Z0 - 1, zt + 1, x, y)                  # 编码器螺纹套孔
    for sx in (-1, 1):
        s -= cyl(0.85, PL_Z0 + 1.0, H, x + sx * 10.0, y)
        s -= cyl(1.75, PL_Z0 - 1, zt + 1, sx * LEDGE_X, LEDGE_Y)            # M3 过孔
    s -= Pos(x, y + 18.0, PL_Z0 - 1) * extrude(SlotOverall(9.0, 3.5), amount=PL_T + 2)   # 灯环线从这里穿下去
    return s


def make_cap():
    """磨砂顶盖：一个浅盒子，顶面透光。顶边做陡斜角，倒着打不用支撑。"""
    s = slab(OUTER, Z_CAP0, H)
    s = chamfer(s.edges().group_by(Axis.Z)[-1], length=3.0, length2=1.5)
    s = s - slab(inner_prof(), Z_CAP0 - 1, H - TOP_T)
    # 止口：左右和后面伸进主体（前面让开屏）；和顶盖壁之间用斜面连接，倒着打不悬空
    lip = slab(inner_prof(-FIT), Z_CAP0 - LIP_H, Z_CAP0 + 0.5) - slab(inner_prof(-FIT - LIP_T), Z_CAP0 - LIP_H - 1, Z_CAP0 + 1)
    ring = slab(inner_prof(0.5), Z_CAP0 - 0.01, Z_CAP0 + 2.5) - slab(inner_prof(-FIT - LIP_T), Z_CAP0 - 0.02, Z_CAP0 + 2.5, taper=-30)
    s += (lip + ring) - box(-50, 50, -50, -INY + 3.0, Z_CAP0 - 5, H + 1)
    x, y = RING_C
    s -= cyl(3.75, H - 5, H + 1, x, y)                                     # 旋钮轴孔
    for sx in (-1, 1):                                                     # 两颗 M2 沉头螺丝，藏在旋钮下面
        s -= cyl(1.1, H - 5, H + 1, x + sx * 10.0, y)
        s -= Pos(x + sx * 10.0, y, H - 0.9) * Cone(1.1, 2.0, 0.91, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return s


def make_knob():
    x, y = RING_C
    z0 = H + 0.5
    k = cyl(KNOB_D / 2, z0, z0 + KNOB_H, x, y)
    k = fillet(k.edges().group_by(Axis.Z)[-1], 3.0)
    k = chamfer(k.edges().group_by(Axis.Z)[0], 0.6)
    bore = cyl(ENC_SHAFT_D / 2 + 0.05, z0 - 1, z0 + 11.0, x, y)             # D 形孔，压在轴上（松紧按试件定）
    bore -= box(x - 5, x + 5, y + ENC_SHAFT_FLAT - ENC_SHAFT_D / 2 + 0.1, y + 5, z0 - 2, z0 + 12)
    k -= bore
    for i in range(24):                                                    # 侧面竖纹，手感
        k -= Pos(x, y, 0) * Rot(0, 0, i * 15 + 7.5) * Pos(KNOB_D / 2, 0, z0 + 2.0) * \
            Box(1.0, 1.0, KNOB_H - 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    k -= box(x - 0.8, x + 0.8, y - KNOB_D / 2 + 2.5, y - 4.0, z0 + KNOB_H - 0.6, z0 + KNOB_H + 1)   # 指示刻线（朝前）
    return k


# ================= 买来的零件 =================
def make_screen():
    """屏模块：板 + 玻璃 + 背面下沿的 8 针排针（针朝后）。立在 xz 平面，玻璃朝前。"""
    gy = SCR_GLASS_Y
    gw, gh, gt = SCR_GLASS
    by0 = gy + gt                                   # 板前面
    pcb = box(-SCR_W / 2, SCR_W / 2, by0, by0 + SCR_PCB, SCR_Z0, SCR_Z0 + SCR_H)
    for sx in (-1, 1):
        for sz in (-1, 1):
            pcb -= Pos(sx * SCR_HOLE[0] / 2, by0 + SCR_PCB / 2, SCR_ZC + sz * SCR_HOLE[1] / 2) * \
                Rot(90, 0, 0) * Cylinder(SCR_HOLE[2] / 2, SCR_PCB + 1)
    glass = box(-gw / 2, gw / 2, gy, by0 + 0.3, SCR_ZC - gh / 2, SCR_ZC + gh / 2)
    hz = SCR_Z0 + 2.5
    hdr = box(-10.16, 10.16, by0 + SCR_PCB - 0.3, by0 + SCR_PCB + 2.5, hz - 1.25, hz + 1.25)
    for i in range(8):
        hdr += box(-8.89 + i * 2.54 - 0.32, -8.89 + i * 2.54 + 0.32, by0 + SCR_PCB, by0 + SCR_PCB + 8.5, hz - 0.32, hz + 0.32)
    return pcb + glass + hdr


def make_mcu():
    """ESP32-C3-Zero：板 + 芯片 + 陶瓷天线 + 板上 USB-C（朝后伸出板边）。"""
    x, y = MCU_C
    z1 = MCU_Z0 + MCU_PCB
    pcb = box(x - MCU_W / 2, x + MCU_W / 2, y - MCU_L / 2, y + MCU_L / 2, MCU_Z0, z1)
    pcb = fillet(pcb.edges().filter_by(Axis.Z), 1.0)
    for i in range(9):                              # 两侧半孔焊盘的位置（画成小缺口）
        for sx in (-1, 1):
            pcb -= cyl(0.45, MCU_Z0 - 1, z1 + 1, x + sx * MCU_W / 2, y - 10.16 + i * 2.54)
    chip = box(x - 2.5, x + 2.5, y - 4.5, y + 0.5, z1 - 0.2, z1 + 0.9)
    ant = box(x - 1.6, x + 1.6, y - 10.5, y - 9.0, z1 - 0.2, z1 + 1.0)
    uy1 = y + MCU_L / 2 + USB_OVER
    usb = box(x - USB_W / 2, x + USB_W / 2, uy1 - USB_D, uy1, z1 - 0.2, z1 + USB_H)
    usb = fillet(usb.edges().filter_by(Axis.Y), 1.2)
    return pcb + chip + ant + usb


def make_encoder():
    """EC11 编码器：本体在托板下面，螺纹套和 D 形轴穿上去，脚朝下。"""
    x, y = RING_C
    m = ENC_MOUNT_Z
    b = box(x - ENC_BW / 2, x + ENC_BW / 2, y - ENC_BD / 2, y + ENC_BD / 2, m - ENC_BH, m)
    bush = cyl(ENC_BUSH_D / 2, m - 0.5, m + ENC_BUSH_H, x, y)
    shaft = cyl(ENC_SHAFT_D / 2, m + ENC_BUSH_H - 0.5, m + ENC_SHAFT_L, x, y)
    shaft -= box(x - 5, x + 5, y + ENC_SHAFT_FLAT - ENC_SHAFT_D / 2, y + 5, m + ENC_SHAFT_L - 12, m + ENC_SHAFT_L + 1)
    pins = Part()
    for px in (-2.5, 0, 2.5):
        pins += box(x + px - 0.4, x + px + 0.4, y - 5.6, y - 4.8, m - ENC_BH - 3.5, m - ENC_BH + 0.5)
    for px in (-2.5, 2.5):
        pins += box(x + px - 0.4, x + px + 0.4, y + 4.8, y + 5.6, m - ENC_BH - 3.5, m - ENC_BH + 0.5)
    return b + bush + shaft + pins


def make_ring():
    """12 灯圆环：环形板 + 12 颗 5050 灯珠朝上。"""
    x, y = RING_C
    z0 = PL_Z0 + PL_T
    r = cyl(RING_OD / 2, z0, z0 + RING_PCB, x, y) - cyl(RING_ID / 2, z0 - 1, z0 + RING_PCB + 1, x, y)
    rm = (RING_OD + RING_ID) / 4
    for i in range(12):
        a = math.radians(i * 30)
        r += Pos(x + rm * math.cos(a), y + rm * math.sin(a), z0 + RING_PCB - 0.2) * Rot(0, 0, i * 30) * \
            Box(5.0, 5.0, RING_LED + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return r


def make_speaker():
    x, y = SPK_C
    s = box(x - SPK_L / 2, x + SPK_L / 2, y - SPK_W / 2, y + SPK_W / 2, SPK_Z0, SPK_Z0 + SPK_T)
    s = fillet(s.edges().filter_by(Axis.Z), 1.5)
    s -= box(x - 12, x + 12, y + SPK_W / 2 - 0.6, y + SPK_W / 2 + 1, SPK_Z0 + 1.0, SPK_Z0 + SPK_T - 1.0)  # 侧面出声口
    s += box(x - SPK_L / 2 - 2.5, x - SPK_L / 2 + 0.5, y - 3, y - 1, SPK_Z0 + 1, SPK_Z0 + 2.2)            # 引线焊片
    return s


def make_perfboard():
    """配电小板：洞洞板 + 电解电容（躺倒）+ 二极管/三极管/电阻的大致位置。"""
    x, y = PB_C
    z1 = PB_Z0 + PB_T
    b = box(x - PB_L / 2, x + PB_L / 2, y - PB_W / 2, y + PB_W / 2, PB_Z0, z1)
    cap = Pos(x - 6, y + 4, z1 + 2.8) * Rot(0, 90, 0) * Cylinder(3.15, 11)    # 100µF 躺倒放
    to92 = box(x + 6, x + 10.5, y + 2, y + 5.5, z1 - 0.2, z1 + 4.5)
    res = box(x - 10, x + 10, y - 6, y - 4, z1 - 0.2, z1 + 2.0)
    dio = box(x + 2, x + 12, y - 1, y + 0.6, z1 - 0.2, z1 + 2.5)
    return b + cap + to92 + res + dio


def make_foot(x, y):
    f = cyl(5.0, 0, FOOT_H, x, y)
    return fillet(f.edges().group_by(Axis.Z)[0], 0.6)


# ================= 导出 =================
PARTS = {}      # 名字 -> 实体
COLORS = {}     # 名字 -> (r,g,b)


def add(name, shape, rgb):
    s = one(shape)
    s.label = name
    s.color = Color(*rgb)
    PARTS[name] = s
    COLORS[name] = rgb


BODY_C, CAP_C, KNOB_C = (0.93, 0.91, 0.87), (0.98, 0.97, 0.95), (0.55, 0.53, 0.50)


def build():
    add("print_bottom", make_tray(), BODY_C)
    add("print_body", make_body(), BODY_C)
    add("print_plate", make_plate(), (0.96, 0.96, 0.94))
    add("print_cap", make_cap(), CAP_C)
    add("print_knob", make_knob(), KNOB_C)
    add("oled_13_sh1106", make_screen(), (0.04, 0.04, 0.05))
    add("esp32_c3_zero", make_mcu(), (0.08, 0.08, 0.10))
    add("ec11_alps", make_encoder(), (0.78, 0.78, 0.80))
    add("ws2812_ring12", make_ring(), (1.0, 0.78, 0.50))
    add("speaker_8ohm_1w", make_speaker(), (0.18, 0.18, 0.20))
    add("aux_electronics", make_perfboard(), (0.20, 0.45, 0.28))
    for (x, y) in FEET:
        tag = ("front" if y < 0 else "rear") + "_" + ("left" if x > 0 else "right")   # 左右按站在成品后面看
        add(f"aux_foot_{tag}", make_foot(x, y), (0.15, 0.15, 0.15))


def export_all():
    asm = Compound(label="focus_timer", children=list(PARTS.values()))
    export_step(asm, os.path.join(HERE, "assembly.step"))
    export_gltf(asm, os.path.join(HERE, "assembly.glb"), binary=True,
                linear_deflection=0.05, angular_deflection=0.2)
    bb = asm.bounding_box()
    return [round(bb.size.X, 2), round(bb.size.Y, 2), round(bb.size.Z, 2)]


# ================= 打印摆法、试件 =================
PRINT_SETUP = {   # 名字: (中文名, 材料, 摆法说明, 变换)
    "print_bottom": ("底壳", "PLA 米白", "底面朝下", lambda s: s.moved(Location((0, 0, -Z0)))),
    "print_body": ("主体套筒", "PLA 米白", "下沿朝下立着打", lambda s: s.moved(Location((0, 0, -Z_BODY0)))),
    "print_plate": ("内部托板", "PLA 白", "平的底面朝下", lambda s: s.moved(Location((0, 0, -PL_Z0)))),
    "print_cap": ("磨砂顶盖", "PLA 本色半透明（透光）", "顶面朝下倒着打", lambda s: (Rot(180, 0, 0) * s).moved(Location((0, 0, H)))),
    "print_knob": ("旋钮", "PLA 暖灰", "底面朝下（D 形孔朝下）", lambda s: s.moved(Location((0, 0, -(H + 0.5))))),
}


def make_test_fit():
    """配合小试件（第一盘先打它，约十几分钟）：铜螺母座孔、M3 过孔、旋钮 D 形孔、屏板滑槽、主控槽一角。"""
    t = box(0, 44, 0, 22, 0, 4)
    t += cyl(BOSS_R, 3.5, 10, 7, 7)                       # 铜螺母座：孔径 4.0
    t += box(28, 44, 0, 8, 3.5, 7)                        # 屏板滑槽：槽宽 1.6+0.4
    t -= cyl(2.0, 4.0, 11, 7, 7)
    t -= cyl(1.7, -1, 5, 7, 16)                           # M3 过孔 3.4
    t += cyl(4.5, 3.5, 12, 18, 13)                        # 旋钮 D 形孔
    bore = cyl(ENC_SHAFT_D / 2 + 0.05, 5.0, 13, 18, 13) - box(10, 26, 13 + ENC_SHAFT_FLAT - ENC_SHAFT_D / 2 + 0.1, 20, 4, 14)
    t -= bore
    t -= box(27, 45, 3.0, 3.0 + SCR_PCB + 0.4, 4.0, 8)
    t -= box(30, 41, 11, 22 - 1.2, 2.0, 5)                # 主控槽一角：18+0.8 的槽的一段
    return one(t)


def export_prints():
    out = []
    for name, (label, mat, ori, tf) in PRINT_SETUP.items():
        s = tf(PARTS[name])
        bb = s.bounding_box()
        s = s.moved(Location((0, 0, -bb.min.Z)))
        export_stl(s, os.path.join(HERE, f"{name}.stl"))
        out.append({"file": f"{name}.stl", "name": label, "material": mat, "support": name == "print_body", "orientation": ori})
        if name == "print_body":
            out[-1]["support_note"] = "只在正面屏窗里加一小块支撑（从窗的下沿长到窗顶，约 31×17 毫米），打完从外面用尖嘴钳掰掉；壳里面不加支撑"
    export_stl(make_test_fit(), os.path.join(HERE, "print_test_fit.stl"))
    return out


# ================= 螺丝、装配顺序 =================
def fasteners():
    rx, ry = RING_C
    up, down = [0, 0, 1], [0, 0, -1]
    r = lambda v: [round(c, 2) for c in v]
    return [
        {"spec": "M3 热熔铜螺母（外径约 4.5、长 4）", "qty": 6, "into": "主体的打印塑料（烙铁压入）",
         "at": [r((x, y, Z_REB)) for (x, y) in CORNERS] + [r((sx * LEDGE_X, LEDGE_Y, PL_Z0)) for sx in (-1, 1)],
         "from": down, "after": "print_body", "note": "四角 4 颗从下往上压，托板支座 2 颗从上往下压；实际在装任何电子件之前先压好"},
        {"spec": "M3×18 沉头螺丝（90 度）", "qty": 4, "into": "主体角上的铜螺母", "at": [r((x, y, Z0)) for (x, y) in CORNERS],
         "from": down, "after": "print_body", "note": "从底面拧，穿过底壳的螺丝柱；藏在底面"},
        {"spec": "M3×8 圆柱头螺丝", "qty": 2, "into": "托板支座里的铜螺母", "at": [r((sx * LEDGE_X, LEDGE_Y, PL_Z0 + PL_T)) for sx in (-1, 1)],
         "from": up, "after": "print_plate", "note": "从顶上拧，盖顶盖之前"},
        {"spec": "M7 螺母和垫片（编码器自带）", "qty": 1, "into": "编码器螺纹套", "at": [r((rx, ry, PL_Z0 + PL_T))],
         "from": up, "after": "print_plate", "note": "把编码器锁在托板上"},
        {"spec": "M2×6 沉头自攻螺丝", "qty": 2, "into": "托板上的塑料螺丝柱（自攻，很少拆）", "at": [r((rx + sx * 10.0, ry, H)) for sx in (-1, 1)],
         "from": up, "after": "print_cap", "note": "藏在旋钮下面，拔下旋钮才看得见"},
        {"spec": "双面泡棉胶（约 1 毫米厚）", "qty": 3, "into": "主控、喇叭、配电小板底下", "note": "没有固定位置，不写坐标"},
    ]


def assembly_order():
    up, down = [0, 0, 1], [0, 0, -1]
    o = [
        ("print_bottom", "底壳", down, "先放在桌上，开口朝上", None),
        ("aux_foot_front_left", "左前脚垫", down, "", "背胶"),
        ("aux_foot_front_right", "右前脚垫", down, "", "背胶"),
        ("aux_foot_rear_left", "左后脚垫", down, "", "背胶"),
        ("aux_foot_rear_right", "右后脚垫", down, "", "背胶"),
        ("esp32_c3_zero", "底壳里的主控板", up, "USB 口对准背面的孔", "三面挡边 + USB 口卡在后壁孔里 + 一小块泡棉胶"),
        ("speaker_8ohm_1w", "底壳里的小喇叭", up, "出声面贴着背面的出声槽", "三面挡边 + 泡棉胶"),
        ("aux_electronics", "底壳里的配电小板", up, "合上主体以后它就在主体下面，焊点还从上面够得着", "四角挡块 + 泡棉胶"),
        ("print_body", "主体套筒", up, "盖住底壳；四颗底面螺丝拧上后，主控、喇叭、配电小板就封在里面了", "四颗 M3×18 沉头螺丝拧进铜螺母"),
        ("oled_13_sh1106", "正面的小屏", up, "顺着两条滑槽从上面插到底；盖上顶盖后它就取不出来了", "左右滑槽 + 底下挡块，顶上被顶盖压住"),
        ("ec11_alps", "旋钮编码器", up, "和托板一起从上面放进去（先在桌上锁好）", "M7 螺母锁在托板上"),
        ("print_plate", "内部托板", up, "盖住屏的上沿后面、编码器的脚", "两颗 M3×8 螺丝拧进支座的铜螺母"),
        ("ws2812_ring12", "灯环", up, "套过旋钮轴，落进托板上的定位圈", "定位圈 + 顶盖从上面压住"),
        ("print_cap", "磨砂顶盖", up, "盖上后灯环、屏、托板螺丝都封在里面", "两颗 M2×6 自攻螺丝，藏在旋钮下面"),
        ("print_knob", "旋钮", up, "压在轴上，盖住两颗顶盖螺丝", "D 形孔压配在轴上"),
    ]
    res = []
    for name, label, frm, note, held in o:
        e = {"name": name, "label": label, "from": frm, "note": note}
        if held:
            e["held_by"] = held
        res.append(e)
    return res


if __name__ == "__main__":
    build()
    size = export_all()
    prints = export_prints()
    names = [e["name"] for e in assembly_order()]
    assert sorted(names) == sorted(PARTS), set(names) ^ set(PARTS)
    structure = {
        "size_mm": size,
        "front": [0, -1, 0],
        "screen_area_mm": list(SCR_AA),
        "printed_parts": prints,
        "test_fit": {"file": "print_test_fit.stl", "note": "第一盘先打它：铜螺母座孔、M3 过孔、旋钮 D 形孔、屏板滑槽、主控槽一角，都合适再打外壳"},
        "fasteners": fasteners(),
        "assembly_order": assembly_order(),
    }
    json.dump(structure, open(os.path.join(HERE, "structure.json"), "w"), ensure_ascii=False, indent=1)
    kinds = {"print_bottom": "plastic", "print_body": "plastic", "print_plate": "plastic", "print_cap": "plastic",
             "print_knob": "plastic", "oled_13_sh1106": "screen", "esp32_c3_zero": "pcb", "ec11_alps": "metal",
             "ws2812_ring12": "led", "speaker_8ohm_1w": "metal", "aux_electronics": "pcb"}
    mats = {n: {"kind": kinds.get(n, "rubber"), "color": list(COLORS[n])} for n in PARTS}
    json.dump(mats, open(os.path.join(HERE, "materials.json"), "w"), ensure_ascii=False, indent=1)
    print("size", size, "parts", len(PARTS))
