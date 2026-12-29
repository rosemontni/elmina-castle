"""How many people can all sit, or all lie down, at the same time, for several gaps between one person and the next.

People are in rows. The gap is the smallest real distance between any two bodies: it is measured with shapely (check_layouts.py)
in every layout, and the largest shortfall is written to the result file.

Usage: python holding.py [runs]       Writes: holding.json
"""
import json, math, os, sys
from multiprocessing import Pool
import numpy as np
from shapely.strtree import STRtree
import simulate as s
from check_layouts import body

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
GAPS = [0.02, 0.05, 0.10]            # m
KINDS = ["sit", "lie_side", "lie_back"]
SCALES = [1.0, 0.9]                  # bodies as in the main runs, and 10 percent smaller


def count(job):
    room, posture, gap, scale, run = job; L, W, sex = s.ROOMS[room]
    s.PAD = gap / .82 + .006         # the outline is widened in proportion, so slanted sides gain less than the full amount
    rng = np.random.default_rng([s.SEED, 14, list(s.ROOMS).index(room), KINDS.index(posture), int(gap * 100), int(scale * 100), run])
    pool = s.people(rng, 6000, sex, scale=scale); X, keep = s.arrange(rng, pool, posture, sex, "rows", L, W); a, b = s.footprint(pool[keep], posture)
    P = [body(posture, *X[i, :2], math.degrees(X[i, 2]), a[i], b[i]) for i in range(len(X))]; tree = STRtree(P)
    near = min(P[i].distance(P[j]) for i in range(len(P)) for j in tree.query(P[i].buffer(.2)) if j != i)
    return job, len(X), near


if __name__ == "__main__":
    jobs = [(q, p, g, c, k) for q in s.ROOMS for p in KINDS for g in GAPS for c in SCALES for k in range(RUNS)]; got = {}; short = 0.0; least = {}
    with Pool(os.cpu_count()) as pool:
        for j, n, near in pool.imap_unordered(count, jobs, chunksize=4):
            got[j] = n; short = max(short, j[2] - near); least[j[2]] = min(least.get(j[2], 9), near)
    print("smallest real gap for each stated gap (m):", least)
    out = []
    for r, rooms in {**s.READINGS, **s.MODERN}.items():
        for p in KINDS:
            for c in SCALES:
                for g in GAPS:
                    T = sum(np.array([got[q, p, g, c, k] for k in range(RUNS)]) for q in rooms)
                    out.append(dict(rooms=r, posture=p, gap_m=g, body_scale=c, runs=RUNS, median=int(np.median(T)), min=int(T.min()), max=int(T.max()), larger_room=int(np.median([got[rooms[0], p, g, c, k] for k in range(RUNS)]))))
    json.dump(dict(smallest_real_gap_m={str(k): round(float(v), 4) for k, v in least.items()}, results=out), open("holding.json", "w"), indent=1)
    for o in out: print(o)
