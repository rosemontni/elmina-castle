"""For a given number of people: how many can sit at once while the rest stand?

Usage:  python mixed.py [runs]     (after simulate.py; uses results.json)
Writes: mixed.json, mixed_layouts.json
Each room is divided along its length: people sit in one part and stand in the other. The sitting part starts long
and is shortened by 25 cm at a time until everyone else has room to stand.
"""
import json, sys, os, math
from multiprocessing import Pool
import numpy as np
import simulate as s

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
R = json.load(open("results.json"))["results"]
CAP = {}
for r in R:
    if r["bodies"] == "main" and r["asked"] == "as many as fit":
        for k, room in zip(("larger_room_median", "womens_room_median"), s.READINGS[r["reading"]]):
            CAP[room, r["posture"], r["arrangement"]] = r[k]


def pack(rng, room, L, posture, how):
    W, sex = s.ROOMS[room][1:]
    if L < .7: return np.zeros((0, 3)), np.zeros((0, 4))
    p = s.people(rng, 3500, sex); a, b = s.footprint(p, posture)
    if how == "rows": X, keep = s.rows(rng, p, posture, L, W)
    else:
        el = posture == "stand"
        n = int((.93 if el else .90) * L * W / ((math.pi / 4 if el else 1) * np.mean(a * b)))
        X = np.c_[rng.uniform(0, L, n), rng.uniform(0, W, n), rng.uniform(0, 2 * math.pi, n)]
        X, keep = s.settle(X, a[:n], b[:n], L, W, el, 1.0)
    return X, p[keep]


def room_mix(rng, room, n):
    L = s.ROOMS[room][0]
    how = max(("rows", "free"), key=lambda h: CAP[room, "sit", h])
    sit, st = CAP[room, "sit", how] / L, CAP[room, "stand", "free"] / L
    x = min(L, (L * st - n) / (st - sit) + .5)
    while True:
        x = x if x >= .7 else 0.0          # too short for anyone to sit
        A, pa = pack(rng, room, x, "sit", how)
        if len(A) >= n: k = rng.permutation(len(A))[:n]; return A[k], pa[k], np.zeros((0, 3)), np.zeros((0, 4)), True
        B, pb = pack(rng, room, L - x, "stand", "free")
        if len(A) + len(B) >= n or x == 0:
            k = rng.permutation(len(B))[:n - len(A)]; B = B[k].copy(); pb = pb[k]; B[:, 0] += x
            return A, pa, B, pb, len(A) + len(B) >= n
        x -= .25


def one(job):
    reading, n, run = job; rooms = s.READINGS[reading]
    rng = np.random.default_rng([s.SEED, 5, list(s.READINGS).index(reading), n, run])
    c = [CAP[r, "stand" if n > 900 else "sit", "free"] for r in rooms]
    first = round(n * c[0] / sum(c)); out = []; sits = 0; ok = True; placed = 0
    for i, (room, m) in enumerate(zip(rooms, (first, n - first))):
        A, pa, B, pb, good = room_mix(rng, room, m); ok &= good; sits += len(A); placed += len(A) + len(B)
        for X, p, post in ((A, pa, "sit"), (B, pb, "stand")):
            a, b = s.footprint(p, post)
            out += [[i, post] + [round(float(v), 3) for v in (*X[k], a[k], b[k])] for k in range(len(X))]
    return job, sits, placed, out


if __name__ == "__main__":
    jobs = [(r, n, k) for r in s.READINGS for n in s.ASKED for k in range(RUNS)]
    got = {}
    with Pool(os.cpu_count()) as pool:
        for job, sits, placed, out in pool.imap_unordered(one, jobs): got[job] = (sits, placed, out)
    res = []; lay = {}
    for r in s.READINGS:
        for n in s.ASKED:
            S = [got[r, n, k][0] for k in range(RUNS)]; P = [got[r, n, k][1] for k in range(RUNS)]
            res.append(dict(reading=r, people=n, runs=RUNS, sitting_median=int(np.median(S)), sitting_min=min(S), sitting_max=max(S), placed_min=min(P), placed_median=int(np.median(P))))
            k = int(np.argsort(S, kind="stable")[RUNS // 2])
            lay[f"{r}/{n}"] = dict(rooms=[s.ROOMS[q][:2] for q in s.READINGS[r]], sitting=S[k], fields=["room", "posture", "x", "y", "turn (radians)", "across", "front to back"], people=got[r, n, k][2])
    json.dump(res, open("mixed.json", "w"), indent=1); json.dump(lay, open("mixed_layouts.json", "w"), separators=(",", ":"))
    for q in res: print(q)
