"""Compare the packing with the best answer on a grid, in small rooms with people of one size.

Every person has the mean size of the men and may stand on a grid of places, turned by quarter turns. The largest number that fits is
found with an integer program (HiGHS): no sample point of the floor may be used by two people. Because only sample points are
tested, thin overlaps are allowed, so the program's bound is at or above the best answer on that grid.
Usage: python benchmark.py [seconds]    Writes: benchmark-new.json (benchmark.json holds the saved results in the paper)
"""
import json, sys, os
from multiprocessing import Pool
import numpy as np, shapely
from shapely.affinity import rotate, translate
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix
import simulate as s, nested as n
from check_layouts import SHAPE
from shapely import affinity

LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 600
STEP = .05; PT = .025
MEAN = np.array([[1.633, 1.633 * .5 * (s.SHOULDER_ACCRA["M"] + s.SHOULDER_NIGERIA["M"]), 0, 1.633 * s.KNEE["M"]]]); MEAN[0, 2] = MEAN[0, 1] * s.DEPTH
CASES = [("sit", 1.5, 1.0), ("sit", 1.5, 1.5), ("sit", 2.0, 1.5), ("lie_side", 2.0, 1.0), ("files", 1.5, 1.0), ("files", 2.0, 1.0)]


def ours(kind, L, W):
    pool = np.repeat(MEAN, 200, 0)
    if kind == "files": return len(n.fill(pool, L, W, 0.0, "under"))
    c = []
    for how in ("rows", "free"):
        for k in range(1 if how == "rows" else 10):
            try: X, _ = s.arrange(np.random.default_rng([s.SEED, 41, k]), pool, kind, "M", how, L, W); c.append(len(X))
            except (ValueError, IndexError): pass                                        # the free start found no place for anyone
    return max(c)


def shapes(kind):
    """Outlines of one person at one or two heights."""
    p = MEAN[0]
    if kind != "files":
        a, b = s.footprint(MEAN, kind); return [[affinity.scale(SHAPE[kind], a[0], b[0], origin=(0, 0))]]
    step = max(p[2] + .03, p[3] - p[2]); return [list(n.shape(p, p, step, 0.0, "under")), list(n.shape(p, None, 0, 0.0, "under"))]


def best(job):
    kind, L, W = job; px, py = np.meshgrid(np.arange(PT / 2, L, PT), np.arange(PT / 2, W, PT)); px = px.ravel(); py = py.ravel(); N = len(px)
    r, c = [], []; v = 0; G = []
    for S in shapes(kind):
        for t in (0, 90, 180, 270):
            R = [rotate(g, t, origin=(0, 0)) for g in S]; x0 = min(g.bounds[0] for g in R); y0 = min(g.bounds[1] for g in R); x1 = max(g.bounds[2] for g in R); y1 = max(g.bounds[3] for g in R)
            for x in np.arange(-x0, L - x1 + 1e-9, STEP):
                for y in np.arange(-y0, W - y1 + 1e-9, STEP):
                    for lev, g in enumerate(R):
                        k = np.flatnonzero(shapely.contains_xy(translate(g, x, y), px, py)); r += list(k + lev * N); c += [v] * len(k)
                    G.append([translate(g, x, y) for g in R]); v += 1
    A = csr_matrix((np.ones(len(r)), (r, c)), shape=(2 * N, v))
    q = milp(-np.ones(v), integrality=np.ones(v), bounds=Bounds(0, 1), constraints=LinearConstraint(A, -np.inf, 1), options=dict(time_limit=LIMIT))
    on = [] if q.x is None else [G[i] for i in np.flatnonzero(q.x > .5)]
    worst = max([0.0] + [a.intersection(b).area for i in range(len(on)) for j in range(i) for a, b in zip(on[i], on[j])])
    return dict(posture=kind, room=[L, W], ours=ours(kind, L, W), grid_found=None if q.x is None else int(round(-q.fun)), grid_bound=None if q.mip_dual_bound is None else int(np.floor(-q.mip_dual_bound + 1e-6)), places=v, grid_largest_overlap_cm2=round(worst * 1e4, 1))


if __name__ == "__main__":
    jobs = CASES                                   # for the two larger rooms in the paper: STEP = .1 and CASES = [("files", 3.0, 2.0), ("files", 4.0, 1.8)], PT = .03 for the second
    out = []
    with Pool(4) as pool:
        for o in pool.imap_unordered(best, jobs): out.append(o); print(o, flush=True); json.dump(dict(grid_m=STEP, sample_points_m=PT, seconds=LIMIT, results=out), open("benchmark-new.json", "w"), indent=1)
