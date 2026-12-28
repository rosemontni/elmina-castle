"""How many people fit in the rooms of confinement at Elmina Castle: a packing simulation.

Usage:  python simulate.py [runs]        (needs numpy and numba)
Writes: results.csv, results.json, layouts.json

Bodies are drawn as seen from above: an ellipse when standing, a rectangle when
sitting with the knees drawn up, lying on the back, or lying on the side.
"rows" places people in ordered rows, all facing one way.
"free" starts from random places and directions and lets bodies push apart.
In both, a person who cannot be placed without overlap is taken out.
"""
import csv, json, sys, math, os
from multiprocessing import Pool
import numpy as np
from numba import njit

SEED = 1482
RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 30
TOL = 0.01            # m: overlap of up to 1 cm counts as touching
ASKED = [300, 400, 500, 1000]

ROOMS = {             # length, width in metres; who was held there
    "larger_18.4": (18.4, 4.3, "M"), "larger_25": (25.0, 4.3, "M"), "larger_45": (45.0, 4.3, "M"),
    "women_2.0": (11.1, 2.0, "F"), "women_3.4": (11.1, 3.4, "F")}
READINGS = {          # reading: larger room, women's room
    "plan_1774": ("larger_18.4", "women_2.0"), "scan_width": ("larger_18.4", "women_3.4"),
    "longer_room": ("larger_25", "women_3.4"), "largest": ("larger_45", "women_3.4")}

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
    """Floor rectangle (a across the body, b front to back) for each person."""
    h, w, d, k = p.T
    return {"stand": (w, d), "sit": (w, k), "lie_back": (w, h), "lie_side": (d, h)}[posture]


@njit(cache=True)
def corners(x, y, t, a, b, ell, out):
    c, s = math.cos(t), math.sin(t)
    m = 12 if ell else 4
    for i in range(m):
        if ell:
            # polygon with the same area as the ellipse
            q = 2 * math.pi * (i + .5) / 12; f = 1.0233
            u, v = a / 2 * f * math.cos(q), b / 2 * f * math.sin(q)
        else:
            u = a / 2 if i in (0, 3) else -a / 2
            v = b / 2 if i < 2 else -b / 2
        out[i, 0] = x + u * c - v * s; out[i, 1] = y + u * s + v * c
    return m


@njit(cache=True)
def overlap(P, Q, m, n):
    """Least push that separates two convex shapes: depth and direction from P to Q."""
    best = 1e9; bx = by = 0.0
    for k in range(m + n):
        if k < m: e0, e1 = P[k], P[(k + 1) % m]
        else: e0, e1 = Q[k - m], Q[(k - m + 1) % n]
        ax, ay = e1[1] - e0[1], e0[0] - e1[0]
        L = math.hypot(ax, ay); ax /= L; ay /= L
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
def relax(X, a, b, L, W, ell, steps, turn, worst):
    """Push overlapping bodies apart, off each other and off the walls."""
    n = len(X); C = np.zeros((n, 12, 2)); m = 12 if ell else 4
    R = np.sqrt(a * a + b * b) / 2
    if ell: R = np.maximum(a, b) / 2 * 1.03
    F = np.zeros((n, 3)); top = 0.0
    order = np.argsort(X[:, 0]); rmax = R.max()
    for it in range(steps):
        F[:] = 0; worst[:] = 0
        for i in range(n): corners(X[i, 0], X[i, 1], X[i, 2], a[i], b[i], ell, C[i])
        # insertion sort keeps the people ordered along the room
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
                dy = X[j, 1] - X[i, 1]; r = R[i] + R[j]
                if dx * dx + dy * dy >= r * r: continue
                d, ux, uy = overlap(C[i], C[j], m, m)
                if d <= 0: continue
                worst[i] = max(worst[i], d); worst[j] = max(worst[j], d)
                F[i, 0] -= .5 * d * ux; F[i, 1] -= .5 * d * uy
                F[j, 0] += .5 * d * ux; F[j, 1] += .5 * d * uy
                # contact point: mean of the deepest corners of each body
                if turn > 0:
                    for q, sgn, o in ((i, 1.0, j), (j, -1.0, i)):
                        bv = -1e9; cx = cy = 0.0
                        for k in range(m):
                            v = sgn * (C[q, k, 0] * ux + C[q, k, 1] * uy)
                            if v > bv: bv = v; cx = C[q, k, 0]; cy = C[q, k, 1]
                        rx, ry = cx - X[q, 0], cy - X[q, 1]
                        F[q, 2] += turn * (-sgn) * .5 * d * (rx * uy - ry * ux) / (R[q] ** 2)
        for i in range(n):
            lo0 = hi0 = lo1 = hi1 = 0.0
            for k in range(m):
                lo0 = max(lo0, -C[i, k, 0]); hi0 = max(hi0, C[i, k, 0] - L)
                lo1 = max(lo1, -C[i, k, 1]); hi1 = max(hi1, C[i, k, 1] - W)
            F[i, 0] += lo0 - hi0; F[i, 1] += lo1 - hi1
            worst[i] = max(worst[i], lo0, hi0, lo1, hi1)
            X[i, 0] += F[i, 0]; X[i, 1] += F[i, 1]; X[i, 2] += F[i, 2]
        top = worst.max()
        if top < 0.9 * TOL: break
    return top


def settle(X, a, b, L, W, ell, turn, first=1500, each=150):
    """Relax, then take out the most overlapped people until nobody overlaps."""
    keep = np.arange(len(X)); worst = np.zeros(len(X))
    steps = first
    while True:
        top = relax(X, a, b, L, W, ell, steps, turn, worst)
        if top < TOL: return X, keep
        out = max(1, int(round(.004 * len(X))))
        k = np.sort(np.argsort(-worst)[out:])
        X, a, b, keep, worst = X[k].copy(), a[k], b[k], keep[k], worst[k].copy()
        steps = each


def rows(rng, p, posture, L, W):
    """Ordered rows of rectangles: n1 rows across the room, n2 rows along it; the best split is kept."""
    a, b = footprint(p, posture); best = None
    for n1 in range(0, int(W / b.min()) + 1):
        i = 0; y = 0.0; got = []
        def row(i, y, across):
            x = 0.0; deep = 0.0; line = []
            while i < len(a):
                u, v = (a[i], b[i]) if across else (b[i], a[i])
                if x + u > L: break
                line.append((i, x + u / 2, y, v, 0.0 if across else math.pi / 2)); x += u; deep = max(deep, v); i += 1
            return i, deep, line
        ok = True
        for _ in range(n1):
            j, deep, line = row(i, y, True)
            if y + deep > W: ok = False; break
            got += [(q, x, y0 + v / 2, t) for q, x, y0, v, t in line]; i = j; y += deep
        while ok:
            j, deep, line = row(i, y, False)
            if not line or y + deep > W: break
            got += [(q, x, y0 + v / 2, t) for q, x, y0, v, t in line]; i = j; y += deep
        if best is None or len(got) > len(best): best = got
    g = np.array(best)
    return g[:, 1:4], g[:, 0].astype(int)


def one(job):
    room, posture, how, run, body, scale, gap = job
    L, W, sex = ROOMS[room]
    rng = np.random.default_rng([SEED, list(ROOMS).index(room), POSTURES.index(posture),
                                 how == "rows", run, list(BODIES).index(body), int(scale * 100), int(gap * 100)])
    area = math.pi / 4 if posture == "stand" else 1.0
    pool = people(rng, 6000, sex, body, scale)
    a, b = footprint(pool, posture)
    if how == "rows" and posture != "stand":
        q = pool.copy()
        X, keep = rows(rng, q, posture, L, W)
    else:
        fill = {"stand": .93, "sit": .90, "lie_side": .85, "lie_back": .85}[posture]
        n = int(fill * L * W / (area * np.mean((a + gap) * (b + gap))))
        a, b = a[:n] + gap, b[:n] + gap
        if how == "rows":
            # staggered rows, everyone facing the same way
            m = max(1, int(round(W / (b.mean() * .866)))); per = int(math.ceil(n / m))
            X = np.array([[((c + .5 * (r % 2) + .25) % per) * L / per, (r + .5) * W / m, 0.0]
                          for r in range(m) for c in range(per)])[:n]
            X[:, 2] = rng.normal(0, .03, n); turn = 0.0
        else:
            X = np.c_[rng.uniform(0, L, n), rng.uniform(0, W, n), rng.uniform(0, 2 * math.pi, n)]; turn = 1.0
        X, keep = settle(X, a, b, L, W, posture == "stand", turn)
    return job, X, pool[keep]


def check(X, p, posture, L, W):
    """Independent test of a finished layout: largest overlap and largest crossing of a wall."""
    a, b = footprint(p, posture); w = np.zeros(len(X))
    return relax(X.copy(), a.copy(), b.copy(), L, W, posture == "stand", 1, 0.0, w)


def main():
    jobs = [(r, p, h, k, "main", 1.0, 0.0) for r in ROOMS for p in POSTURES for h in ("rows", "free") for k in range(RUNS)]
    extra = max(10, RUNS // 5)
    for body, scale, gap in (("narrow", 1.0, 0.0), ("broad", 1.0, 0.0), ("main", 0.9, 0.0)):
        jobs += [(r, p, h, k, body, scale, gap) for r in ("larger_18.4", "women_2.0", "women_3.4") for h in ("rows", "free")
                 for p in POSTURES for k in range(extra)]
    done = {}; worst = 0.0
    with Pool(os.cpu_count()) as pool:
        for job, X, p in pool.imap_unordered(one, jobs, chunksize=2):
            room, posture, how, run, body, scale, gap = job
            worst = max(worst, check(X, p, posture, *ROOMS[room][:2]))
            done[job] = (X, p)
    print("runs", len(jobs), "largest overlap in any finished layout (m):", round(worst, 4))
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
    json.dump(dict(seed=SEED, runs=RUNS, largest_overlap_m=round(worst, 4), results=rec), open("results.json", "w"), indent=1)
    json.dump(dict(units="metres and degrees", seed=SEED,
                   fields=["room (0 larger, 1 women's)", "x", "y", "turn", "shoulder breadth", "chest depth", "height as placed", "stature",
                           "floor size across the body", "floor size front to back"],
                   note="x and y are the centre, from the room's lower left corner. Shape: ellipse for stand, rectangle for the rest. "
                        "People are in one fixed random order, shared between the rooms, so the first n can be shown.",
                   layouts=layouts), open("layouts.json", "w"), separators=(",", ":"))


def typical(done, big, small, posture, how, mid):
    rng = np.random.default_rng([SEED, 7, mid]); rowsout = []
    for ri, room in enumerate((big, small)):
        X, p = done[(room, posture, how, mid, "main", 1.0, 0.0)]
        a, b = footprint(p, posture); sex = ROOMS[room][2]
        for i in range(len(X)):
            tall = {"stand": p[i, 0], "sit": p[i, 0] * SITTING[sex], "lie_side": p[i, 1], "lie_back": p[i, 2]}[posture]
            rowsout.append([ri] + [round(float(v), 2) for v in (X[i, 0], X[i, 1])] + [round(math.degrees(X[i, 2]) % 360)] +
                           [round(float(v), 2) for v in (p[i, 1], p[i, 2], tall, p[i, 0], a[i], b[i])])
    rng.shuffle(rowsout)
    return dict(rooms=[ROOMS[big][:2], ROOMS[small][:2]], posture=posture, arrangement=how, placed=len(rowsout), people=rowsout)


if __name__ == "__main__":
    main()
