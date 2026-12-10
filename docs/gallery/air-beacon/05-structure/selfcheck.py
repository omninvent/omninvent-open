"""自查：按装配顺序沿来的方向推进去，看路上撞不撞；每个打印件贴床面积、高度、悬空面积（粗算）。"""
import sys, math
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from assembly import *
from build123d import *

ORDER = [("print_shell", (0, 0, 1)), ("light_dfr0026", (0, 0, -1)), ("stcc4_dfr", (0, 0, -1)),
         ("oled_13_sh1106", (0, 0, -1)), ("print_front", (0, 0, -1)), ("esp32_c3_zero", (0, 0, -1)),
         ("pwr_split", (0, 0, -1)), ("print_deck", (0, 0, -1)), ("ws2812_ring12", (0, 0, -1)),
         ("print_band", (0, 0, -1)), ("print_base", (0, 0, -1))] + [(f"foot_pad_{i}", (0, 0, -1)) for i in range(1, 5)]

if __name__ == "__main__":
    shapes = {n: one_solid(fn()) for n, (fn, h) in PRINTED.items()}
    shapes.update({n: one_solid(s) for n, s in make_buy().items()})
    done = []
    for n, f in ORDER:
        s = shapes[n]
        for k in range(1, 121):
            m = Pos(f[0] * k, f[1] * k, f[2] * k) * s
            hit = []
            for o in done:
                if not m.bounding_box().overlaps(shapes[o].bounding_box()):
                    continue
                r = m.intersect(shapes[o])
                v = sum(x.volume for x in r.solids()) if r is not None else 0
                if v > 1:
                    hit.append((o, round(v, 1)))
            if hit:
                print("  撞", n, "vs", hit, "在", k, "mm")
                break
        done.append(n)
    print("推进检查完")
    items = list(PRINTED.items()) + [("print_test_fit", (make_test_fit, "as_is"))]
    for n, (fn, how) in items:
        s = to_bed(one_solid(fn()), how)
        bed = ov = 0
        for fc in s.faces():
            try:
                nz = fc.normal_at().Z
            except Exception:
                continue
            c = fc.center()
            if nz < -0.99 and c.Z < 0.01:
                bed += fc.area
            elif nz < -0.7071 and c.Z > 0.01:
                ov += fc.area
        hz = s.bounding_box().size.Z
        print(n, "贴床 cm2", round(bed / 100, 1), "高", round(hz, 1), "上限", round(10 * math.sqrt(bed), 1),
              "悬空 cm2", round(ov / 100, 2))
