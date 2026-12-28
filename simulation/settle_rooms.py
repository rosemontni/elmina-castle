"""People as they would settle in a crowded cell, at a given number: spread over the floor, sitting, lying or standing.

Usage:  python settle_rooms.py [runs]
Writes: settled.json (summary) and settled_layouts.json (300, 400, 500 and 1,000 people, up to the practical limit)

Rules, stated as assumptions in the paper:
 1. Everyone keeps at least CLEAR metres from the next person.
 2. As many people as possible lie down, half on the side and half on the back, while everyone else has room to sit.
 3. If not everyone can sit, as many as possible sit and the others stand.
 4. People near a wall sit or stand with their backs to it. The others face random directions.
 5. Everyone then moves away from the others until the gaps cannot grow any more.
"""
import json, math, os, sys
from multiprocessing import Pool
import numpy as np
from numba import njit
import simulate as s
from simulate import overlap

CLEAR = 0.05          # m between bodies: our assumption
WALL = 0.012          # m: twice the least distance to a wall
MOST = 1 / 0.23       # people per m2: the most crowded cells measured, Les Cayes, Haiti, 2021 (BINUH report, p. 9)
RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
SHIFT = np.array([.5, .5, 0])
KINDS = s.POSTURES    # stand, sit, lie_side, lie_back
TT = np.zeros((4, 4, 12, 2)); MM = np.zeros((4, 4), np.int64)
for _i, _p in enumerate(KINDS):
    _T, _m = s.template(_p); TT[_i, :len(_m)] = _T; MM[_i, :len(_m)] = _m


@njit(cache=True)
def place_mixed(X, a, b, kind, TT, MM, C, K, r):
    """Corners C, part centres K and part radii r of every body."""
    for i in range(len(X)):
        T = TT[kind[i]]; m = MM[kind[i]]
        c, s = math.cos(X[i, 2]), math.sin(X[i, 2])
        for p in range(len(m)):
            if m[p] == 0: continue
            kx = ky = 0.0
            for k in range(m[p]):
                u, v = T[p, k, 0] * a[i], T[p, k, 1] * b[i]
                x = X[i, 0] + u * c - v * s; y = X[i, 1] + u * s + v * c
                C[i, p, k, 0] = x; C[i, p, k, 1] = y; kx += x; ky += y
            kx /= m[p]; ky /= m[p]; q = 0.0
            for k in range(m[p]): q = max(q, (C[i, p, k, 0] - kx) ** 2 + (C[i, p, k, 1] - ky) ** 2)
            K[i, p, 0] = kx; K[i, p, 1] = ky; r[i, p] = math.sqrt(q)


@njit(cache=True)
def relax_mixed(X, a, b, kind, TT, MM, L, W, steps, turn, worst, tol):
    """Push overlapping bodies apart, off each other and off the walls. Bodies are rigid."""
    n = len(X); np_ = MM.shape[1]; C = np.zeros((n, np_, 12, 2)); K = np.zeros((n, np_, 2)); r = np.zeros((n, np_))
    R = np.zeros(n)
    for i in range(n):
        T = TT[kind[i]]
        for p in range(np_):
            for k in range(MM[kind[i], p]): R[i] = max(R[i], math.hypot(T[p, k, 0] * a[i], T[p, k, 1] * b[i]))
    F = np.zeros((n, 3)); top = 0.0
    order = np.argsort(X[:, 0]); rmax = R.max()
    for it in range(steps):
        F[:] = 0; worst[:] = 0
        place_mixed(X, a, b, kind, TT, MM, C, K, r)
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
                mi = MM[kind[i]]; mj = MM[kind[j]]
                for p in range(np_):
                    if mi[p] == 0: continue
                    for q in range(np_):
                        if mj[q] == 0: continue
                        gx = K[j, q, 0] - K[i, p, 0]; gy = K[j, q, 1] - K[i, p, 1]; g = r[i, p] + r[j, q]
                        if gx * gx + gy * gy >= g * g: continue
                        e, ex, ey = overlap(C[i, p], C[j, q], mi[p], mj[q])
                        if e > d: d = e; ux = ex; uy = ey; pi = p; pj = q
                if d <= 0: continue
                worst[i] = max(worst[i], d); worst[j] = max(worst[j], d)
                F[i, 0] -= .5 * d * ux; F[i, 1] -= .5 * d * uy
                F[j, 0] += .5 * d * ux; F[j, 1] += .5 * d * uy
                if turn > 0:
                    for q, sgn, p in ((i, 1.0, pi), (j, -1.0, pj)):
                        bv = -1e9; cx = cy = 0.0
                        for k in range(MM[kind[q], p]):
                            v = sgn * (C[q, p, k, 0] * ux + C[q, p, k, 1] * uy)
                            if v > bv: bv = v; cx = C[q, p, k, 0]; cy = C[q, p, k, 1]
                        rx, ry = cx - X[q, 0], cy - X[q, 1]
                        F[q, 2] += turn * (-sgn) * .5 * d * (rx * uy - ry * ux) / (R[q] ** 2)
        for i in range(n):
            lo0 = hi0 = lo1 = hi1 = 0.0
            for p in range(np_):
                for k in range(MM[kind[i], p]):
                    lo0 = max(lo0, -C[i, p, k, 0]); hi0 = max(hi0, C[i, p, k, 0] - L)
                    lo1 = max(lo1, -C[i, p, k, 1]); hi1 = max(hi1, C[i, p, k, 1] - W)
            F[i, 0] += lo0 - hi0; F[i, 1] += lo1 - hi1
            worst[i] = max(worst[i], lo0, hi0, lo1, hi1)
            X[i, 0] += F[i, 0]; X[i, 1] += F[i, 1]; X[i, 2] += F[i, 2]
        top = worst.max()
        if top < 0.9 * tol: break
    return top


def bodies(p, kind):
    a = np.zeros(len(p)); b = np.zeros(len(p))
    for i, q in enumerate(KINDS):
        k = kind == i
        if k.any(): a[k], b[k] = s.footprint(p[k], q)
    return a, b


def start(rng, n, L, W):
    """Places spread over the floor on a jittered grid; people near a wall turn their backs to it."""
    nx = max(1, int(round(math.sqrt(n * L / W)))); ny = int(math.ceil(n / nx))
    g = np.array([[(i + .5) * L / nx, (j + .5) * W / ny] for i in range(nx) for j in range(ny)])
    g = g[rng.permutation(len(g))[:n]] + rng.normal(0, .08, (n, 2))
    t = rng.uniform(0, 2 * math.pi, n)
    d = np.c_[g[:, 1], W - g[:, 1], g[:, 0], L - g[:, 0]]; w = d.argmin(1); near = d.min(1) < .5
    face = np.array([0, math.pi, -math.pi / 2, math.pi / 2])[w] + rng.normal(0, .15, n)
    return np.c_[g, np.where(near, face, t)]


def kinds(rng, n, mix):
    """mix > 0: that share lies down and the rest sit. mix < 0: that share stands and the rest sit."""
    k = np.ones(n, np.int64); m = int(round(abs(mix) * n)); who = rng.permutation(n)[:m]
    k[who] = np.where(np.arange(m) % 2 == 0, 2, 3) if mix > 0 else 0
    return k


def fits(X, p, kind, gap, L, W, steps):
    a, b = bodies(p, kind); X = X.copy(); w = np.zeros(len(X))
    top = relax_mixed(X, a + gap, b + gap, kind, TT, MM, L + gap - WALL, W + gap - WALL, steps, 1.0, w, .004)
    return top < .004, X


def settle_room(rng, room, n):
    """Best mix for n people in one room, then the widest even gaps. None if they do not fit with CLEAR between them."""
    L, W, sex = s.ROOMS[room]; p = s.people(rng, n, sex); X0 = start(rng, n, L, W)
    def trial(mix, gap, X=None, steps=1500):
        kind = kinds(np.random.default_rng(n), n, mix)
        Y = X0 + SHIFT * (gap - WALL) if X is None else X
        return (*fits(Y, p, kind, gap, L, W, steps), kind)
    lo, hi = -1.0, 1.0; got = None
    ok, X, kind = trial(1.0, CLEAR + .004)
    if ok: got = (X, kind, 1.0)
    else:
        for _ in range(6):
            mid = (lo + hi) / 2 if got or _ else 0.0
            ok, X, kind = trial(mid, CLEAR + .004)
            if ok: lo = mid; got = (X, kind, mid)
            else: hi = mid
        if got is None:
            ok, X, kind = trial(-1.0, CLEAR + .004)
            if not ok: return None
            got = (X, kind, -1.0)
    X, kind, mix = got; gap = CLEAR + .004; step = .04
    while step > .008:
        ok, Y = fits(X + SHIFT * step, p, kind, gap + step, L, W, 1200)
        if ok: X = Y; gap += step
        else: step /= 2
    X = X - SHIFT * (gap - WALL); a, b = bodies(p, kind); w = np.zeros(n)
    # last check at real size, with a small margin, so that nobody overlaps a wall or a neighbour
    relax_mixed(X, a + .01, b + .01, kind, TT, MM, L, W, 400, 0.0, w, .003)
    return X, p, kind, gap - .004


def one(job):
    reading, n, run = job; rooms = s.READINGS[reading]
    rng = np.random.default_rng([s.SEED, 11, list(s.READINGS).index(reading), n, run])
    ar = [s.ROOMS[r][0] * s.ROOMS[r][1] for r in rooms]; first = int(round(n * ar[0] / sum(ar))); out = []; gaps = []; c = [0] * 4
    for i, (room, m) in enumerate(zip(rooms, (first, n - first))):
        q = settle_room(rng, room, m)
        if q is None: return job, None
        X, p, kind, gap = q; gaps.append((gap, m)); a, b = bodies(p, kind)
        w = np.zeros(m); L, W = s.ROOMS[room][:2]
        left = relax_mixed(X.copy(), a, b, kind, TT, MM, L, W, 1, 0.0, w, 0.0); assert left < 1e-6, (job, room, left)
        for k in range(m):
            c[kind[k]] += 1
            tall = (p[k, 0], p[k, 0] * s.SITTING[s.ROOMS[room][2]], p[k, 1], p[k, 2])[kind[k]]
            out.append([i, KINDS[kind[k]], round(X[k, 0], 3), round(X[k, 1], 3), round(math.degrees(X[k, 2]) % 360, 1), round(a[k], 3), round(b[k], 3), round(tall, 2)])
    return job, dict(counts=dict(zip(KINDS, c)), gap=round(sum(g * m for g, m in gaps) / n, 3), people=out)


def clear_count(job):
    """How many people fit in one posture when everyone keeps CLEAR metres from the next person."""
    room, posture, run = job; L, W, sex = s.ROOMS[room]; s.PAD = CLEAR + .004; best = 0
    for how in ("rows", "free"):
        rng = np.random.default_rng([s.SEED, 12, list(s.ROOMS).index(room), KINDS.index(posture), run])
        best = max(best, len(s.arrange(rng, s.people(rng, 6000, sex), posture, sex, how, L, W)[0]))
    return job, best


if __name__ == "__main__":
    area = {r: sum(s.ROOMS[q][0] * s.ROOMS[q][1] for q in v) for r, v in s.READINGS.items()}
    limit = {r: int(MOST * a) for r, a in area.items()}
    want = [(r, n) for r in s.READINGS for n in s.ASKED if n <= limit[r]]
    jobs = [(r, n, k) for r, n in want for k in range(RUNS if n in s.ASKED else 1)]
    jobs.sort(key=lambda j: -j[1]); got = {}
    with Pool(os.cpu_count()) as pool:
        for job, q in pool.imap_unordered(one, jobs): got[job] = q; print(job, q and (q["counts"], q["gap"]), flush=True)
    cj = [(q, p, k) for q in s.ROOMS for p in KINDS[1:] for k in range(RUNS)]
    with Pool(os.cpu_count()) as pool: cc = dict(pool.imap_unordered(clear_count, cj))
    practical = {}
    for r, rooms in s.READINGS.items():
        practical[r] = dict(any=limit[r], stand=limit[r])
        for p in KINDS[1:]: practical[r][p] = min(limit[r], int(np.median([sum(cc[q, p, k] for q in rooms) for k in range(RUNS)])))
    print(practical, flush=True)
    res = []; lay = {}
    for r, n in want:
        Q = [q for q in (got[r, n, k] for k in range(RUNS if n in s.ASKED else 1)) if q]
        row = dict(rooms=r, floor_m2=round(area[r], 1), people=n, m2_each=round(area[r] / n, 3), practical_limit=limit[r], runs=len(Q), fits_with_clearance=bool(Q))
        if Q:
            Q.sort(key=lambda q: q["counts"]["sit"]); mid = Q[len(Q) // 2]
            for p in KINDS: v = [q["counts"][p] for q in Q]; row[p] = int(np.median(v)); row[p + "_range"] = [min(v), max(v)]
            row["gap_m"] = round(float(np.median([q["gap"] for q in Q])), 3)
            lay[f"{r}/{n}"] = dict(rooms=[s.ROOMS[q][:2] for q in s.READINGS[r]], counts=mid["counts"], gap_m=mid["gap"], people=mid["people"])
        res.append(row)
    json.dump(dict(clearance_m=CLEAR, practical_m2_each=0.23, practical_limit=limit, practical_by_posture=practical, results=res), open("settled.json", "w"), indent=1)
    json.dump(dict(fields=["room (0 larger, 1 women's)", "posture", "x", "y", "turn in degrees", "across", "front to back", "height as placed"], layouts=lay), open("settled_layouts.json", "w"), separators=(",", ":"))
