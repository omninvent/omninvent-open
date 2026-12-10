"""Quick check: points inside each opening must be 'open' (not inside any shell part);
the last point per concept sits in solid wall and must read 'blocked'."""
from pathlib import Path
from build123d import import_step, Vector
from concepts import Face, BOARD_H

d = Path(__file__).resolve().parent


def w(f, x, s, n):
    y, z = f.world_yz(s, n)
    return (x, y, z)


fa, fb, fc = Face(12), Face(8, origin=(0, 8.0, 34.0)), Face(10)
checks = {
    'a': ([w(fa, 0, 40 + BOARD_H / 2, -1.5), w(fa, 0, 22, -1.5), w(fa, 40, 120, -20.5),
           w(fa, 30, 18, -20.5)], w(fa, 50, 22, -1.5)),
    'b': ([w(fb, 0, 10 + BOARD_H / 2, -1.5), (0, 1.0, 17.0), (56, 24, 33), (36, 45, 12)],
          (60, 1.0, 17.0)),
    'c': ([w(fc, 0, 41 + BOARD_H / 2, -1.5), w(fc, 0, 41 + BOARD_H / 2, -4.0), w(fc, 0, 25, -4.0),
           w(fc, -50, 122, -22)], w(fc, 0, 5, -1.5)),
}
names = {'a': 2, 'b': 4, 'c': 3}   # how many shell solids come first in each file
for c, (pts, wall) in checks.items():
    s = list(import_step(str(d / f'concept_{c}.step')).solids())[:names[c]]
    for p in pts + [wall]:
        hit = any(x.is_inside(Vector(*p)) for x in s)
        print(c, tuple(round(v, 1) for v in p), 'blocked' if hit else 'open')
