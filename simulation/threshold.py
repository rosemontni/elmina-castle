"""Two further questions about 1,000 people in the rooms.

1. mixed: if some people lie on the side and the others sit between each other's legs, how many can lie while 1,000 have a place?
   One end of a room is given to people lying in rows, the rest to files. The two parts share no floor.
2. threshold: how many can sit between each other's legs when the length and width of the larger room, the gap, the bodies and the
   share of women in the women's room change together.

Bodies: "adults" as in the main runs; "small" 10 percent smaller; "broad" with the shoulders from Nigeria; "children" with the shares
of boys and girls on Dutch ships (8 of 69 in the larger room, 3 of 30 in the women's room) at 0.81 of adult size, which is the
greatest height at which the Act of 1788 counted a child (4 ft 4 in).

Usage: python threshold.py [runs]     Writes: threshold.json
"""
import json, math, os, sys
from multiprocessing import Pool
import numpy as np
from shapely.strtree import STRtree
import simulate as s, nested as n
from check_layouts import body

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
FEW = max(3, RUNS // 4)
LENGTHS = [25.6, 30.0, 34.0, 38.0, 42.0, 45.7]; WIDTHS = [4.4, 4.9]; GAPS = [0.0, 0.02, 0.05]; BODIES = ["adults", "small", "children", "broad"]
SHARE = {"M": 8 / 69, "F": 3 / 30}; CHILD = 1.32 / 1.633


def pool_(rng, sex, kind):
    p = s.people(rng, 3000, sex, body="broad" if kind == "broad" else "main", scale=.9 if kind == "small" else 1.0)
    if kind == "children": p[rng.random(len(p)) < SHARE[sex]] *= CHILD
    return p


def seats(job):
    L, W, sex, gap, kind, run = job
    rng = np.random.default_rng([s.SEED, 31, int(L * 10), int(W * 10), sex == "F", int(gap * 1000), BODIES.index(kind), run])
    best = n.fill(pool_(rng, sex, kind), L, W, gap, "under"); near, area, wall = n.least(best, L, W)
    return job, len(best), area, wall


def mixed(job):
    """For every size of the lying part: people lying, people in all."""
    room, gap, run = job; L, W, sex = s.ROOMS[room]; rng = np.random.default_rng([s.SEED, 32, len(room), int(gap * 1000), run])
    pool = pool_(rng, sex, "adults"); out = [(0, len(n.fill(pool, L, W, gap, "under")))]; bad = 0.0
    s.PAD = gap / .82 + .006
    for x in np.arange(.25, min(L, 16) + .01, .25):
        try: X, keep = s.arrange(rng, pool[:1200], "lie_side", sex, "rows", x, W)
        except IndexError: continue                                                  # nobody fits
        a, b = s.footprint(pool[keep], "lie_side"); P = [body("lie_side", *X[i, :2], math.degrees(X[i, 2]), a[i], b[i]) for i in range(len(X))]
        t = STRtree(P); bad = max([bad] + [P[i].intersection(P[j]).area for i in range(len(P)) for j in t.query(P[i]) if j > i] + [q.bounds[2] - x for q in P] + [q.bounds[3] - W for q in P])
        rest = np.delete(pool, keep, 0); left = L - x - gap
        out.append((len(X), len(X) + (len(n.fill(rest, left, W, gap, "under")) if left > .5 else 0)))
    return job, out, bad


if __name__ == "__main__":
    J1 = [(r, g, k) for r in ("larger_45.7", "women_2.0", "women_3.4") for g in GAPS[:2] for k in range(RUNS)]
    J2 = [(L, W, "M", g, b, k) for L in LENGTHS for W in WIDTHS for g in GAPS for b in BODIES for k in range(FEW)]
    J2 += [(11.1, W, "F", g, b, k) for W in (2.0, 3.4) for g in GAPS for b in BODIES for k in range(FEW)]
    with Pool(os.cpu_count()) as pool:
        A = {}; bad = 0.0
        for j, o, q in pool.imap_unordered(mixed, J1): A[j] = o; bad = max(bad, q)
        print("mixed done, worst overlap", bad, flush=True)
        B = {}; area = wall = 0.0
        for j, c, a, w in pool.imap_unordered(seats, J2, chunksize=2): B.setdefault(j[:-1], []).append(c); area = max(area, a); wall = max(wall, w)
    M = []
    for w in ("women_2.0", "women_3.4"):
        for g in GAPS[:2]:
            each = [max([a[0] + b[0] for a in A["larger_45.7", g, k] for b in A[w, g, k] if a[1] + b[1] >= 1000], default=None) for k in range(RUNS)]
            v = [e for e in each if e is not None]
            M.append(dict(women=w, gap_m=g, runs=RUNS, runs_that_hold_1000=len(v), lie_median=int(np.median(v)) if v else None, lie_min=min(v) if v else None, lie_max=max(v) if v else None))
    T = [dict(length=k[0], width=k[1], sex=k[2], gap_m=k[3], bodies=k[4], median=float(np.median(v)), min=min(v), max=max(v)) for k, v in B.items()]
    json.dump(dict(runs=RUNS, runs_threshold=FEW, check=dict(mixed_largest_overlap=bad, files_largest_shared_area=area, wall=wall), mixed=M, seats=T), open("threshold.json", "w"), indent=1)
    for m in M: print(m)
    print(area, wall)
