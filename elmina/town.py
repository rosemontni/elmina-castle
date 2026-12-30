"""The town of Elmina beside the castle, for the layer of the 1770s (owner: Claude). Called by furnish.py.
  extent and main lanes   E, map of 1799 (4.VEL 781), likely error 18 to 28 m
  one storey, ridged roofs   E, print of 1745; thatch E for older houses (Hyland), stone walls and lanes just wide enough to walk E 1821 (Hutton)
  every single house, its courtyard, doors and palms   I
"""
from math import cos, hypot, pi, radians, sin
from random import Random

from mathutils import Matrix, Vector, noise

import render
from terrain import LINES, inland

ABOUT = 'A house of the town. The map of 1799 gives the extent of the town and its main lanes; a print of 1745 shows low houses with ridged roofs. Each house is imagined.'


def inside(ring, x, y):
    k = False
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            k = not k
    return k


def away(path, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1, max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def house(F, long, deep, high, seed, wash):
    """Walls about .4 m thick with a door towards -y, small shuttered openings and a hipped or gabled roof of thatch. Origin in the middle, on the ground."""
    rng, s = Random(seed), F.Shape()
    wall, a, b = 'TOWN_WASH' if wash else 'TOWN_WALL', long / 2, deep / 2
    door, dw, dh = rng.uniform(-.2, .2) * long, .85, 1.75
    n = 10
    ring = []                                                       # outline with a slightly uneven face
    for (x0, y0), (x1, y1) in (((-a, -b), (a, -b)), ((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b))):
        ring += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    wob = lambda x, y, z: Vector((x, y, z)) + noise.noise_vector(Vector((x * .8 + seed, y * .8, z * .8))) * .05
    s.rings([[tuple(wob(x * k, y * k, z)) for x, y in ring] for z, k in ((-1.6, 1.02), (0, 1.015), (high * .5, 1.0), (high + .03, .99))], wall, ends=False)
    s.slab([(door - dw / 2, -.1), (door + dw / 2, -.1), (door + dw / 2, dh), (door - dw / 2, dh)], -b - .055, -b + .1, 'DARKNESS')
    for e in (-1, 1):
        s.slab([(door + e * (dw / 2 + .05) - .05, -.1), (door + e * (dw / 2 + .05) + .05, -.1), (door + e * (dw / 2 + .05) + .05, dh + .1), (door + e * (dw / 2 + .05) - .05, dh + .1)], -b - .09, -b + .05, 'OAK')
    if rng.random() < .6:                                           # the leaf stands open
        s.slab([(0, 0), (.8, 0), (.8, dh - .03), (0, dh - .03)], -.02, .02, 'OAK', Matrix.Translation((door + dw / 2, -b - .08, 0)) @ Matrix.Rotation(radians(-rng.uniform(15, 75)), 4, 'Z'))
    for e in (-1, 1):
        x = door + e * long * .3
        if abs(x) < a - .5:
            s.slab([(x - .24, 1.05), (x + .24, 1.05), (x + .24, 1.55), (x - .24, 1.55)], -b - .05, -b + .1, 'DARKNESS')
    out, rise, gable = .42, deep * rng.uniform(.42, .55), rng.random() < .35
    A, B, top = a + out, b + out, high + rise + .15
    cut = 0 if gable else B * rng.uniform(.55, .8)
    nu, nv = 26, 9
    edge = {}
    for e in (-1, 1):                                               # two long slopes
        rows, under = [], []
        for j in range(nv + 1):
            v = j / nv
            half = A - cut * v
            r, q = [], []
            for i in range(nu + 1):
                x = half * (2 * i / nu - 1)
                y, z = e * B * (1 - v), high - .22 + (top - high + .22) * v - .10 * sin(pi * v) + .08 * sin(pi * v) * abs(x / half) ** 2
                w = noise.noise(Vector((x * 1.7 + seed, y * 1.7, 3))) * .07 + noise.noise(Vector((x * 6, y * 3, seed))) * .035
                r.append((x, y + e * w * .5, z + w)); q.append((x * .985, y * .97, z - .2 * (1 - v * .5)))
            rows.append(r); under.append(q)
        edge[e] = [(r[0], r[-1]) for r in rows]
        s.rings(rows, 'THATCH', closed=False, ends=False)
        s.rings(under, 'THATCH', closed=False, ends=False)
        s.add(rows[0] + under[0], [(i, i + 1, nu + 2 + i, nu + 1 + i) for i in range(nu)], 'THATCH')
        if gable:
            for c in (0, nu):
                s.add([r[c] for r in rows] + [r[c] for r in under], [(j, j + 1, nv + 2 + j, nv + 1 + j) for j in range(nv)], 'THATCH')
    for e in (-1, 1):
        if gable:
            s.add([(e * a, -b, high), (e * a, b, high), (e * a, 0, top - .3)], [(0, 1, 2)], wall)
            continue
        rows = []
        for j in range(nv + 1):
            v = j / nv
            rows.append([(e * (A - cut * v) + noise.noise(Vector((t * 5, v * 5, seed + e))) * .05, B * (1 - v) * t, high - .22 + (top - high + .22) * v - .06 * sin(pi * v) * (1 - t * t) + noise.noise(Vector((t * 7, v * 7, seed))) * .05) for t in (2 * i / 10 - 1 for i in range(11))])
        for j, r in enumerate(rows):                                # the hip meets the ends of the long slopes
            for q in (-1, 1):
                last = r[0] if q < 0 else r[-1]
                gap = Vector(edge[q][j][0 if e < 0 else 1]) - Vector(last)
                n = len(r) // 2
                for i in range(n + 1):
                    c = n + q * i
                    r[c] = tuple(Vector(r[c]) + gap * (i / n) ** 3)
        s.rings(rows, 'THATCH', closed=False, ends=False)
        s.add(rows[0] + [(x * .985, y * .97, z - .2) for x, y, z in rows[0]], [(i, i + 1, 12 + i, 11 + i) for i in range(10)], 'THATCH')
    L = A - cut
    s.tube([(-L - .1, 0, top - .02)] + [(L * k / 6, 0, top + .03 + .03 * noise.noise(Vector((k, seed, 0)))) for k in range(-5, 6)] + [(L + .1, 0, top - .02)], .13, 'THATCH', n=8)
    return s.done('House %d' % seed, 'I', ABOUT, 40)


def palm(F, seed):
    rng, s = Random(seed), F.Shape()
    h, lean, way = rng.uniform(8, 13), rng.uniform(.8, 2.6), rng.uniform(0, 2 * pi)
    trunk = [(cos(way) * lean * (k / 9) ** 1.7, sin(way) * lean * (k / 9) ** 1.7, h * k / 9 - .4) for k in range(10)]
    s.tube(trunk, [.24 - .11 * min(1, k / 5) for k in range(10)], 'PALM_TRUNK', n=10)
    head = Vector(trunk[-1])
    for k in range(22):
        a, up = 2.4 * k + rng.uniform(-.2, .2), radians(68 - 5.4 * k + rng.uniform(-6, 6))
        L, d = rng.uniform(3.0, 3.9), Vector((cos(a), sin(a), 0))
        p, ang, pts = head.copy(), up, []
        for i in range(13):
            pts.append(p.copy())
            p = p + (d * cos(ang) + Vector((0, 0, sin(ang)))) * L / 12
            ang -= radians(7.5)
        side = d.cross(Vector((0, 0, 1)))
        s.tube(pts, [.035 - .0024 * i for i in range(13)], 'PALM_LEAF', n=4)
        for i in range(2, 12):
            for q in (0, .5):
                c = pts[i].lerp(pts[i + 1], q)
                w = .85 * sin(pi * min(1, (i + q) / 13 + .12)) ** .8
                f = (pts[i + 1] - pts[i]).normalized()
                for e in (-1, 1):
                    t = c + side * e * w * .8 + f * w * .45 - Vector((0, 0, w * .42))
                    s.add([tuple(c - f * .05), tuple(c + f * .05), tuple(t)], [(0, 1, 2)], 'PALM_LEAF')
    return s.done('Palm %d' % seed, 'I', 'Palms by the houses; one old drawing of Elmina shows a palm. Where they stood is imagined.', 30)


def add(F):
    """F is the module furnish."""
    rng = Random(1799)
    ring, lanes = LINES['town_extent_partial'], [(LINES[k], w) for k, w in (('main_lane_from_gate', 3.2), ('main_lane_west', 2.6), ('cross_lane_near_town_centre', 2.2), ('cross_lane_west', 2.0), ('lane_near_bridge', 2.2))]
    link = [LINES['main_lane_from_gate'][-1], LINES['main_lane_west'][0]]
    lanes.append((link, 2.4))
    from life import PATHS
    lanes += [(PATHS[0][0], 6), (PATHS[4][0], 5), (PATHS[5][0], 4)]      # the ways to the bridge and to the beach stay open
    sizes = [(4.2, 3.1), (5.2, 3.3), (6.4, 3.5), (7.6, 3.7), (9.0, 3.9)]
    kinds = [[house(F, *z, 2.35 + .12 * k, 10 * i + k, k == 2) for k in range(4)] for i, z in enumerate(sizes)]
    free = lambda x, y, r: inside(ring, x, y) and inland(x, y) > r + 5 and all(away(p, x, y) > w / 2 + r for p, w in lanes)
    count = 0

    def build(x, y, turn, i):
        nonlocal count
        L, D = sizes[i]
        corners = [(x + cos(turn) * u - sin(turn) * v, y + sin(turn) * u + cos(turn) * v) for u in (-L / 2 - .3, 0, L / 2 + .3) for v in (-D / 2 - .3, D / 2 + .3)]
        if not all(free(*c, 0) for c in corners):
            return False
        z = min(render.ground(*c) for c in corners)
        z = z * .5 + .5 * sum(render.ground(*c) for c in corners) / 6
        F.stand(rng.choice(kinds[i]), x, y, z, turn, name='House')
        count += 1
        return True

    def plot(x0, x1, y0, y1, tilt):
        """Houses round a small court."""
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        at = lambda u, v: (cx + cos(tilt) * u - sin(tilt) * v, cy + sin(tilt) * u + cos(tilt) * v)
        fit = lambda room: max((i for i, z in enumerate(sizes) if z[0] + .9 <= room), default=None)
        for v, turn, room in ((h / 2, 0, w), (-h / 2, pi, w), (w / 2, -pi / 2, h - 8.2), (-w / 2, pi / 2, h - 8.2)):
            if rng.random() < .1:
                continue
            left = -room / 2
            while True:
                i = fit(room / 2 - left)
                if i is None:
                    break
                i = max(0, i - rng.choice((0, 0, 1)))
                L, D = sizes[i]
                u = left + L / 2 + .45
                p = at(u, v - D / 2 if v > 0 else v + D / 2) if turn in (0, pi) else at(v - D / 2 if v > 0 else v + D / 2, u)
                build(*p, tilt + turn + radians(rng.uniform(-2, 2)), i)
                left += L + .9

    def divide(x0, x1, y0, y1):
        w, h = x1 - x0, y1 - y0
        if max(w, h) < 21 or max(w, h) < 27 and rng.random() < .3:
            return plot(x0, x1, y0, y1, radians(rng.uniform(-5, 5)))
        gap, k = rng.uniform(1.3, 2.4), rng.uniform(.4, .6)
        if w > h:
            divide(x0, x0 + w * k - gap / 2, y0, y1); divide(x0 + w * k + gap / 2, x1, y0, y1)
        else:
            divide(x0, x1, y0, y0 + h * k - gap / 2); divide(x0, x1, y0 + h * k + gap / 2, y1)
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    divide(min(xs), max(xs), min(ys), max(ys))
    trees, n = [palm(F, 900 + k) for k in range(5)], 0
    taken = [o.matrix_world.translation.xy / F.K for o in F.layer().objects if o.name.startswith('House')]
    while n < 46:
        x, y = rng.uniform(-130, 95), rng.uniform(-430, -40)
        if inland(x, y) < 5 or not inside(ring, x, y) and away(ring + ring[:1], x, y) > 30 or any(abs(x - q.x) < 3.2 and abs(y - q.y) < 3.2 for q in taken) or any(away(p, x, y) < 2 for p, _ in lanes) or y > -62 and abs(x) < 40:
            continue
        F.stand(rng.choice(trees), x, y, render.ground(x, y), rng.uniform(0, 6.28), s=rng.uniform(.85, 1.15), name='Palm')
        n += 1
    print('town:', count, 'houses', flush=True)
