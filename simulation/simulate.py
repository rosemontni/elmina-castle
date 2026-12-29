"""How many people fit in the rooms of confinement at Elmina Castle: a packing simulation.

Usage:  python simulate.py [runs]        (needs numpy and numba)
Writes: results.csv, results.json, layouts.json

Bodies are rigid outlines seen from above (function outline): standing, sitting with the knees drawn up, lying on the
side, and lying flat on the back. They may touch but not overlap, and they do not squeeze. The figures draw the same outlines.
"rows" places people side by side in rows, all one way or every other person turned round.
"free" starts from random places and directions and pushes bodies apart.
In both, a person who cannot be placed without overlap is taken out.
"""
import csv, json, sys, math, os
from multiprocessing import Pool
import numpy as np
from numba import njit

SEED = 1482
RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
TOL = 0.003           # m: the packing stops at this overlap between bodies drawn PAD wider and longer than they are
PAD = 0.006           # m: so that the bodies themselves do not overlap at all
ASKED = [300, 400, 500, 1000]

ROOMS = {             # length, width in metres; who was held there
    # measured twice, independently, on the plan of 1774: beneath 31; beneath 31 and on to stair 32; beneath 31 and 33
    "larger_19.2": (19.2, 4.6, "M"), "larger_25.6": (25.6, 4.7, "M"), "larger_45.7": (45.7, 4.9, "M"),
    "women_2.0": (11.1, 2.0, "F"), "women_3.4": (11.1, 3.4, "F"),
    # measured on the floor plan of 1987 by Joustra and Six
    "larger_1987": (28.5, 4.5, "M"), "part_17.7": (17.7, 4.5, "M"), "part_10.6": (10.6, 4.5, "M"), "women_1987": (8.1, 3.0, "F")}
READINGS = {          # reading: larger room, women's room
    "under_31": ("larger_19.2", "women_2.0"), "to_stair_32": ("larger_25.6", "women_2.0"),
    "under_31_33": ("larger_45.7", "women_2.0"), "under_31_33_scan": ("larger_45.7", "women_3.4")}
MODERN = {"plan_1987": ("larger_1987", "women_1987"),                           # counted in holding.py and nested.py only
          "plan_1987_divided": ("part_17.7", "part_10.6", "women_1987")}        # if the thin line on the plan of 1987 is a wall

# Stature: African-born adults, Trinidad 1813 (Higman 1979, in Flores Guzman 2013, table 3).
# Proportions: Accra 2017 (Tetteh et al.) and south-eastern Nigeria 2017 (Oduma and Oluka).
STATURE = {"M": 1.633, "F": 1.539}
STATURE_SD = {"M": 0.07 / 1.70, "F": 0.09 / 1.60}          # share of the mean, Accra
SHOULDER_ACCRA = {"M": 0.45 / 1.70, "F": 0.43 / 1.60}      # share of stature
SHOULDER_NIGERIA = {"M": 50.8 / 168.3, "F": 46.3 / 163.2}
SHOULDER_SD = {"M": 0.04 / 0.45, "F": 0.04 / 0.43}
DEPTH = 25 / 49                                            # chest depth / shoulder breadth
KNEE = {"M": 55.4 / 168.3, "F": 51.1 / 163.2}              # buttock to knee, share of stature
SITTING = {"M": 0.83 / 1.70, "F": 0.79 / 1.60}
BODIES = {"main": 0.5, "narrow": 0.0, "broad": 1.0}        # 0 = Accra shoulders, 1 = Nigeria
POSTURES = ["stand", "sit", "lie_side", "lie_back"]


def people(rng, n, sex, body="main", scale=1.0):
    """Stature, shoulder breadth, chest depth and buttock-knee length of n adults (m)."""
    z1 = np.clip(rng.normal(size=n), -2, 2); z2 = np.clip(rng.normal(size=n), -2, 2)
    h = STATURE[sex] * (1 + STATURE_SD[sex] * z1)
    k = BODIES[body]
    r = SHOULDER_ACCRA[sex] * (1 - k) + SHOULDER_NIGERIA[sex] * k
    own = math.sqrt(SHOULDER_SD[sex] ** 2 - STATURE_SD[sex] ** 2)
    w = h * r * (1 + own * z2)
    return np.c_[h, w, w * DEPTH, h * KNEE[sex]] * scale


def footprint(p, posture):
    """Floor size (a across the body, b front to back or head to foot) for each person."""
    h, w, d, k = p.T
    return {"stand": (w, d), "sit": (w, k), "lie_back": (w, h), "lie_side": (d, h)}[posture]


HIP = 0.81                                                 # hip breadth sitting / shoulder breadth, Accra, mean of men and women


def oval(cx, cy, rx, ry, p=2.0):
    q = 2 * np.pi * np.arange(12) / 12; c, s = np.cos(q), np.sin(q)
    return np.c_[cx + rx * np.sign(c) * abs(c) ** (2 / p), cy + ry * np.sign(s) * abs(s) ** (2 / p)]


def both(right):
    """Mirror the right-hand corners (top to bottom) to make a counterclockwise shape."""
    r = np.array(right, float); return np.r_[r[:, :] * [-1, 1], r[::-1]]


def outline(posture):
    """Body outline from above, as convex parts, in shares of the floor size (a, b); (0, 0) is the middle.
    Standing and sitting people face +y. Lying people have the head at +y; on the side they face +x.
    The first part is the head when lying. When standing or sitting the head is above the body and adds nothing."""
    hip = HIP / 2
    if posture == "stand": return [oval(0, 0, .5, .5, 2.6)]
    if posture == "sit":
        return [oval(0, -.28, .5, .22, 2.6), both([(hip * .8, .5), (hip, .42), (hip, -.2), (hip * .8, -.3)])]
    if posture == "lie_back":
        return [oval(0, .435, .168, .065), both([(.2, .385), (.5, .33), (.5, .05), (.42, -.02)]),
                both([(hip, .04), (hip, -.05), (.27, -.47), (.2, -.5)])]
    return [oval(0, .435, .40, .065), both([(.28, .385), (.5, .30), (.5, .02), (.42, -.04)]),
            both([(.42, .04), (.40, -.08), (.27, -.42), (.25, -.5)]),
            np.array([(-.25, -.5), (.45, -.5), (.45, -.475), (.2, -.45), (-.25, -.45)])]


HEAD = {"stand": oval(0, 0, .168, .41), "sit": oval(0, -.28, .168, .18)}      # drawn only: inside the body outline


def template(posture):
    parts = outline(posture); T = np.zeros((len(parts), 12, 2)); m = np.zeros(len(parts), np.int64)
    for i, q in enumerate(parts): T[i, :len(q)] = q; m[i] = len(q)
    return T, m


@njit(cache=True)
def overlap(P, Q, m, n):
    """Least push that separates two convex shapes: depth and direction from P to Q."""
    best = 1e9; bx = by = 0.0
    for k in range(m + n):
        if k < m: e0, e1 = P[k], P[(k + 1) % m]
        else: e0, e1 = Q[k - m], Q[(k - m + 1) % n]
        ax, ay = e1[1] - e0[1], e0[0] - e1[0]
        L = math.hypot(ax, ay)
        if L < 1e-9: continue
        ax /= L; ay /= L
        p0 = q0 = 1e9; p1 = q1 = -1e9
        for i in range(m):
            v = P[i, 0] * ax + P[i, 1] * ay; p0 = min(p0, v); p1 = max(p1, v)
        for i in range(n):
            v = Q[i, 0] * ax + Q[i, 1] * ay; q0 = min(q0, v); q1 = max(q1, v)
        d1, d2 = p1 - q0, q1 - p0
        if d1 <= 0 or d2 <= 0: return 0.0, 0.0, 0.0
        if d1 < best: best = d1; bx = ax; by = ay
        if d2 < best: best = d2; bx = -ax; by = -ay
    return best, bx, by


@njit(cache=True)
def place(X, a, b, T, m, C, K, r):
    """Corners C, part centres K and part radii r of every body."""
    for i in range(len(X)):
        c, s = math.cos(X[i, 2]), math.sin(X[i, 2])
        for p in range(len(m)):
            kx = ky = 0.0
            for k in range(m[p]):
                u, v = T[p, k, 0] * a[i], T[p, k, 1] * b[i]
                x = X[i, 0] + u * c - v * s; y = X[i, 1] + u * s + v * c
                C[i, p, k, 0] = x; C[i, p, k, 1] = y; kx += x; ky += y
            kx /= m[p]; ky /= m[p]; q = 0.0
            for k in range(m[p]): q = max(q, (C[i, p, k, 0] - kx) ** 2 + (C[i, p, k, 1] - ky) ** 2)
            K[i, p, 0] = kx; K[i, p, 1] = ky; r[i, p] = math.sqrt(q)


@njit(cache=True)
def relax(X, a, b, T, m, L, W, steps, turn, worst):
    """Push overlapping bodies apart, off each other and off the walls. Bodies are rigid."""
    n = len(X); np_ = len(m); C = np.zeros((n, np_, 12, 2)); K = np.zeros((n, np_, 2)); r = np.zeros((n, np_))
    R = np.zeros(n)
    for i in range(n):
        for p in range(np_):
            for k in range(m[p]): R[i] = max(R[i], math.hypot(T[p, k, 0] * a[i], T[p, k, 1] * b[i]))
    F = np.zeros((n, 3)); top = 0.0
    order = np.argsort(X[:, 0]); rmax = R.max()
    for it in range(steps):
        F[:] = 0; worst[:] = 0
        place(X, a, b, T, m, C, K, r)
        for i in range(1, n):
            j = i; o = order[i]
            while j > 0 and X[order[j - 1], 0] > X[o, 0]:
                order[j] = order[j - 1]; j -= 1
            order[j] = o
        for ii in range(n):
            i = order[ii]
            for jj in range(ii + 1, n):
                j = order[jj]
                dx = X[j, 0] - X[i, 0]
                if dx > R[i] + rmax: break
                dy = X[j, 1] - X[i, 1]; rr = R[i] + R[j]
                if dx * dx + dy * dy >= rr * rr: continue
                d = 0.0; ux = uy = 0.0; pi = pj = 0
                for p in range(np_):
                    for q in range(np_):
                        gx = K[j, q, 0] - K[i, p, 0]; gy = K[j, q, 1] - K[i, p, 1]; g = r[i, p] + r[j, q]
                        if gx * gx + gy * gy >= g * g: continue
                        e, ex, ey = overlap(C[i, p], C[j, q], m[p], m[q])
                        if e > d: d = e; ux = ex; uy = ey; pi = p; pj = q
                if d <= 0: continue
                worst[i] = max(worst[i], d); worst[j] = max(worst[j], d)
                F[i, 0] -= .5 * d * ux; F[i, 1] -= .5 * d * uy
                F[j, 0] += .5 * d * ux; F[j, 1] += .5 * d * uy
                if turn > 0:
                    for q, sgn, p in ((i, 1.0, pi), (j, -1.0, pj)):
                        bv = -1e9; cx = cy = 0.0
                        for k in range(m[p]):
                            v = sgn * (C[q, p, k, 0] * ux + C[q, p, k, 1] * uy)
                            if v > bv: bv = v; cx = C[q, p, k, 0]; cy = C[q, p, k, 1]
                        rx, ry = cx - X[q, 0], cy - X[q, 1]
                        F[q, 2] += turn * (-sgn) * .5 * d * (rx * uy - ry * ux) / (R[q] ** 2)
        for i in range(n):
            lo0 = hi0 = lo1 = hi1 = 0.0
            for p in range(np_):
                for k in range(m[p]):
                    lo0 = max(lo0, -C[i, p, k, 0]); hi0 = max(hi0, C[i, p, k, 0] - L)
                    lo1 = max(lo1, -C[i, p, k, 1]); hi1 = max(hi1, C[i, p, k, 1] - W)
            F[i, 0] += lo0 - hi0; F[i, 1] += lo1 - hi1
            worst[i] = max(worst[i], lo0, hi0, lo1, hi1)
            X[i, 0] += F[i, 0]; X[i, 1] += F[i, 1]; X[i, 2] += F[i, 2]
        top = worst.max()
        if top < 0.9 * TOL: break
    return top


def settle(X, a, b, T, m, L, W, turn, first=1500, each=150):
    """Relax, then take out the most overlapped people until nobody overlaps."""
    keep = np.arange(len(X)); worst = np.zeros(len(X)); steps = first
    while True:
        top = relax(X, a, b, T, m, L, W, steps, turn, worst)
        if top < TOL: return X, keep
        out = max(1, int(round(.004 * len(X))))
        k = np.sort(np.argsort(-worst)[out:])
        X, a, b, keep, worst = X[k].copy(), a[k], b[k], keep[k], worst[k].copy()
        steps = each


GRID = 0.01


def profile(T, m):
    """Reach of the outline to the left and right at 200 heights from foot (0) to head (1), in shares of a."""
    v = np.linspace(-.5, .5, 201); lo = np.full(201, 9.0); hi = np.full(201, -9.0)
    for p in range(len(m)):
        q = T[p, :m[p]]
        for k in range(m[p]):
            (x0, y0), (x1, y1) = q[k], q[(k + 1) % m[p]]
            s = (v >= min(y0, y1) - 1e-9) & (v <= max(y0, y1) + 1e-9)
            x = np.full(201, x0) if abs(y1 - y0) < 1e-9 else x0 + (v - y0) / (y1 - y0) * (x1 - x0)
            lo[s] = np.minimum(lo[s], x[s]); hi[s] = np.maximum(hi[s], x[s])
            if abs(y1 - y0) < 1e-9: lo[s] = np.minimum(lo[s], min(x0, x1)); hi[s] = np.maximum(hi[s], max(x0, x1))
    return lo, hi


def rows(p, posture, L, W):
    """Rows of rigid outlines, each row as close together as the outlines allow. People face the same way or
    every other person is turned round. Rows run along the room or across it; the arrangement that holds most is kept."""
    a, b = footprint(p, posture); a = a + PAD; b = b + PAD
    T, m = template(posture); lo, hi = profile(T, m); best = []
    g = np.arange(0, b.max() + GRID, GRID)
    def reach(i, turned):
        s = g / b[i]; on = s <= 1
        l, h = (-hi[::-1], -lo[::-1]) if turned else (lo, hi)
        x = np.linspace(0, 1, 201)
        return np.where(on, np.interp(s, x, l) * a[i], 9.0), np.where(on, np.interp(s, x, h) * a[i], -9.0)
    lim = min(len(a), int(1.6 * L * W / np.mean(a * b)) + 40)
    for alternate in (False, True):
        cache = [reach(i, alternate and i % 2 == 1) for i in range(lim)]
        def strip(i, size):
            """One row: people side by side along a strip of the given length."""
            line = []; front = np.full(len(g), 0.0)
            while i < lim:
                l, h = cache[i]; ok = l < 8
                x = max(np.max((front - l)[ok]), 0)
                if x + np.max(h[ok]) > size: break
                line.append((i, x)); front = np.where(ok, np.maximum(front, x + h), front); i += 1
            return i, line, (max(b[q] for q, _ in line) if line else 0)
        for n1 in range(0, int(W / b.min()) + 1):
            i = 0; y = 0.0; got = []; ok = True
            for _ in range(n1):                                   # strips along the room, bodies across it
                j, line, deep = strip(i, L)
                if y + deep > W: ok = False; break
                got += [(q, x, y + b[q] / 2, math.pi * (alternate and q % 2)) for q, x in line]; i = j; y += deep
            if not ok: break
            z = 0.0; left = W - y                                 # the rest: strips across the room
            while left > a.min():
                j, line, deep = strip(i, left)
                if not line or z + deep > L: break
                # turned a quarter: along the strip is +y, head to foot is x
                got += [(q, z + b[q] / 2, W - x, -math.pi / 2 + math.pi * (alternate and q % 2)) for q, x in line]; i = j; z += deep
            if len(got) > len(best): best = got
    g_ = np.array(best)
    return g_[:, 1:4].copy(), g_[:, 0].astype(int)


def scatter(rng, a, b, posture, L, W):
    """Random places and directions, 5 to 10 percent more people than can fit."""
    T, m = template(posture); u = np.linspace(-.5, .5, 81); lo, hi = profile(T, m)
    share = np.mean(np.maximum(hi - lo, 0)); fill = {"stand": .95, "sit": .97, "lie_side": .90, "lie_back": .92}[posture]
    n = int(fill * L * W / (share * np.mean(a * b)))
    X = np.c_[rng.uniform(0, L, n), rng.uniform(0, W, n), rng.uniform(0, 2 * math.pi, n)]
    return settle(X, a[:n], b[:n], T, m, L, W, 1.0)


def arrange(rng, pool, posture, sex, how, L, W):
    """Pack slightly enlarged bodies, then take out anyone whose real outline still overlaps."""
    a, b = footprint(pool, posture); T, m = template(posture)
    if how == "rows": X, keep = rows(pool, posture, L, W)
    else: X, keep = scatter(rng, a + PAD, b + PAD, posture, L, W)
    worst = np.zeros(len(X))
    while relax(X.copy(), a[keep], b[keep], T, m, L, W, 1, 0.0, worst) > 1e-6:
        k = np.ones(len(X), bool); k[np.argmax(worst)] = False
        X, keep, worst = X[k], keep[k], np.zeros(len(X) - 1)
    return X, keep


def one(job):
    room, posture, how, run, body, scale, gap = job
    L, W, sex = ROOMS[room]
    rng = np.random.default_rng([SEED, list(ROOMS).index(room), POSTURES.index(posture),
                                 how == "rows", run, list(BODIES).index(body), int(scale * 100), int(gap * 100)])
    pool = people(rng, 6000, sex, body, scale)
    X, keep = arrange(rng, pool, posture, sex, how, L, W)
    return job, X, pool[keep]


def check(X, p, posture, L, W):
    """Independent test of a finished layout: largest overlap and largest crossing of a wall."""
    a, b = footprint(p, posture); w = np.zeros(len(X)); T, m = template(posture)
    return relax(X.copy(), a.copy(), b.copy(), T, m, L, W, 1, 0.0, w)


def main():
    jobs = [(r, p, h, k, "main", 1.0, 0.0) for r in ROOMS if "1987" not in r and not r.startswith("part") for p in POSTURES for h in ("rows", "free") for k in range(RUNS)]
    extra = max(10, RUNS // 5)
    for body, scale, gap in (("narrow", 1.0, 0.0), ("broad", 1.0, 0.0), ("main", 0.9, 0.0)):
        jobs += [(r, p, h, k, body, scale, gap) for r in ("larger_25.6", "women_2.0") for h in ("rows", "free")
                 for p in POSTURES for k in range(extra)]
    done = {}; worst = 0.0
    with Pool(os.cpu_count()) as pool:
        for job, X, p in pool.imap_unordered(one, jobs, chunksize=2):
            room, posture, how, run, body, scale, gap = job
            worst = max(worst, check(X, p, posture, *ROOMS[room][:2]))
            done[job] = (X, p)
    print("runs", len(jobs), "largest overlap in any finished layout (m):", round(worst, 6))
    variants = [("main", 1.0, RUNS), ("narrow", 1.0, extra), ("broad", 1.0, extra), ("main", 0.9, extra)]
    rec = []; layouts = {}
    for reading, (big, small) in READINGS.items():
        area = sum(ROOMS[r][0] * ROOMS[r][1] for r in (big, small))
        for body, scale, runs in variants:
            for posture in POSTURES:
                for how in ("rows", "free"):
                    if (big, posture, how, 0, body, scale, 0.0) not in done: continue
                    A = [len(done[(big, posture, how, k, body, scale, 0.0)][0]) for k in range(runs)]
                    B = [len(done[(small, posture, how, k, body, scale, 0.0)][0]) for k in range(runs)]
                    T = np.add(A, B); mid = int(np.argsort(T, kind="stable")[runs // 2])
                    base = dict(reading=reading, floor_m2=round(area, 1), bodies=body if scale == 1 else "smaller_10pc",
                                posture=posture, arrangement=how, runs=runs)
                    rec.append(dict(base, asked="as many as fit", placed_median=int(np.median(T)), placed_min=int(T.min()),
                                    placed_max=int(T.max()), larger_room_median=int(np.median(A)), womens_room_median=int(np.median(B))))
                    for n in ASKED:
                        P = np.minimum(T, n)
                        rec.append(dict(base, asked=n, placed_median=int(np.median(P)), placed_min=int(P.min()), placed_max=int(P.max()),
                                        larger_room_median="", womens_room_median=""))
                    if body == "main" and scale == 1: layouts[f"{reading}/{posture}/{how}"] = typical(done, big, small, posture, how, mid)
    with open("results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rec[0].keys()); w.writeheader(); w.writerows(rec)
    json.dump(dict(seed=SEED, runs=RUNS, largest_overlap_m=round(worst, 6), results=rec), open("results.json", "w"), indent=1)
    json.dump(dict(units="metres and degrees", seed=SEED,
                   fields=["room (0 larger, 1 women's)", "x", "y", "turn", "shoulder breadth", "chest depth", "height as placed", "stature",
                           "floor size across the body", "floor size front to back"],
                   note="x and y are the centre, from the room's lower left corner. Outlines are in simulation-site.json. "
                        "People are in one fixed random order, shared between the rooms, so the first n can be shown.",
                   layouts=layouts), open("layouts.json", "w"), separators=(",", ":"))


def typical(done, big, small, posture, how, mid):
    rng = np.random.default_rng([SEED, 7, mid]); rowsout = []
    for ri, room in enumerate((big, small)):
        X, p = done[(room, posture, how, mid, "main", 1.0, 0.0)]
        a, b = footprint(p, posture); sex = ROOMS[room][2]
        for i in range(len(X)):
            tall = {"stand": p[i, 0], "sit": p[i, 0] * SITTING[sex], "lie_side": p[i, 1], "lie_back": p[i, 2]}[posture]
            rowsout.append([ri] + [round(float(v), 3) for v in (X[i, 0], X[i, 1])] + [round(math.degrees(X[i, 2]) % 360, 1)] +
                           [round(float(v), 2) for v in (p[i, 1], p[i, 2], tall, p[i, 0])] + [round(float(v), 3) for v in (a[i], b[i])])
    rng.shuffle(rowsout)
    return dict(rooms=[ROOMS[big][:2], ROOMS[small][:2]], posture=posture, arrangement=how, placed=len(rowsout), people=rowsout)


if __name__ == "__main__":
    main()
