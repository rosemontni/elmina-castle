"""Saves the layouts behind the numbers in the abstract as plain outlines, for check_key_layouts.py. Of 20 runs, the one nearest the middle value is kept.
Writes: key-layouts.json"""
import json, math, os
from multiprocessing import Pool
import numpy as np
from shapely.affinity import translate
import simulate as s, nested as n, threshold as t
from check_layouts import body
KINDS = {"sit": 1, "lie_side": 2}
def ring(g): return [[round(x, 5), round(y, 5)] for x, y in g.exterior.coords[:-1]]
def rows_(room, posture, gap, run):
    L, W, sex = s.ROOMS[room]; s.PAD = gap / .82 + .006
    rng = np.random.default_rng([s.SEED, 14, list(s.ROOMS).index(room), ["sit", "lie_side", "lie_back"].index(posture), int(gap * 100), 100, run])
    pool = s.people(rng, 6000, sex); X, keep = s.arrange(rng, pool, posture, sex, "rows", L, W); a, b = s.footprint(pool[keep], posture)
    return [(posture, [ring(body(posture, *X[i, :2], math.degrees(X[i, 2]), a[i], b[i]))] * 2) for i in range(len(X))]
def files_(room, gap, run, LW=None, kind="adults"):
    L, W, sex = LW or s.ROOMS[room]
    if LW: rng = np.random.default_rng([s.SEED, 31, int(L * 10), int(W * 10), sex == "F", int(gap * 1000), t.BODIES.index(kind), run]); pool = t.pool_(rng, sex, kind)
    else: rng = np.random.default_rng([s.SEED, 21, len(room), int(gap * 1000), run, True]); pool = s.people(rng, 3000, sex)
    return [("file", [ring(q[3]), ring(q[4])]) for q in n.fill(pool, L, W, gap, "under")]
def mixed_(room, run, want):
    """The lying part of `want` metres at one end, files in the rest."""
    L, W, sex = s.ROOMS[room]; rng = np.random.default_rng([s.SEED, 32, len(room), 0, run]); pool = t.pool_(rng, sex, "adults"); s.PAD = .006; out = []; rest = pool
    if want:
        X, keep = s.arrange(rng, pool[:1200], "lie_side", sex, "rows", want, W); a, b = s.footprint(pool[keep], "lie_side"); rest = np.delete(pool, keep, 0)
        out = [("lie_side", [ring(body("lie_side", *X[i, :2], math.degrees(X[i, 2]), a[i], b[i]))] * 2) for i in range(len(X))]
    return out + [("file", [ring(translate(q[3], want)), ring(translate(q[4], want))]) for q in n.fill(rest, L - want, W, 0.0, "under")]
def case(c):
    name, gap, rooms, f, *a = c; best = []
    for run in range(20 if name[0] != "x" else 5): best.append([f(*x, run) if f is not files_ or len(x) < 4 else f(x[0], x[1], run, *x[2:]) for x in a])
    N = [sum(map(len, b)) for b in best]; k = int(np.argsort(N, kind="stable")[len(N) // 2])
    return name, dict(gap_m=gap, rooms=rooms, run=k, people=[(r, p, o) for r, q in enumerate(best[k]) for p, o in q])
if __name__ == "__main__":
    C = []; size = lambda r: [s.ROOMS[q][:2] for q in r]
    for r, rooms in list(s.READINGS.items())[:3]:
        for p in KINDS: C.append((f"{p}, 5 cm, {r}", .05, size(rooms), rows_, *[(q, p, .05) for q in rooms]))
        C.append((f"files, touching, {r}", 0.0, size(rooms), files_, *[(q, 0.0) for q in rooms]))
    C.append(("files, 2 cm, under_31_33", .02, size(s.READINGS["under_31_33"]), files_, ("larger_45.7", .02), ("women_2.0", .02)))
    C.append(("x files, touching, 25.6 x 4.9 m and 11.1 x 3.4 m, bodies 10 percent smaller", 0.0, [(25.6, 4.9), (11.1, 3.4)], files_, ("", 0.0, (25.6, 4.9, "M"), "small"), ("", 0.0, (11.1, 3.4, "F"), "small")))
    with Pool(os.cpu_count()) as p: D = dict(p.imap(case, C))
    T = json.load(open("threshold.json"))["mixed"]
    for m in T:
        if m["gap_m"]: continue
        v = m["lie_each_run"]; k = int(np.argsort(v, kind="stable")[len(v) // 2]); w = m["women"]; big = mixed_("larger_45.7", k, m["lying_part_larger_room_m"][k]); small = mixed_(w, k, m["lying_part_womens_room_m"][k])
        D[f"some lie, the others in files, touching, larger_45.7 and {w}"] = dict(gap_m=0.0, rooms=[s.ROOMS["larger_45.7"][:2], s.ROOMS[w][:2]], run=k, people=[(r, p, o) for r, q in enumerate((big, small)) for p, o in q])
    json.dump(dict(units="metres", fields=["room", "posture", "outline near the floor, outline at the shoulders (the same for everyone but people in files)"], layouts=D), open("key-layouts.json", "w"), separators=(",", ":"))
    for k, d in D.items(): print(k, len(d["people"]))
