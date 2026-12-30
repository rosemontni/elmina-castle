"""Upper limits from floor area. They hold for every arrangement, also for ones the search did not find.

Outlines at the same height never overlap. So the sum of their areas is at most the floor area, and
people <= floor / mean area of one person. For people between each other's legs the low outline counts: hips (HIP*w by d) and
two leg strips of breadth t = LEG*h from the front of the hips to the knees (k - d). Its area does not depend on the neighbours.
The sum holds for a group of people drawn at random, all of whom have to be placed. Writes: bounds.json"""
import json, numpy as np
import simulate as s, nested as n
from check_layouts import SHAPE
rng = np.random.default_rng([s.SEED, 41]); N = 200000; A = {}
for sex in "MF":
    p = s.people(rng, N, sex); h, w, d, k = p.T
    A[sex, "files"] = s.HIP * w * d + 2 * n.LEG * h * (k - d)
    for q in ("sit", "lie_side", "lie_back", "stand"):
        a, b = s.footprint(p, q); A[sex, q] = SHAPE[q].area * a * b
    # the formula against the real outline
    for i in range(200):
        low, _ = n.shape(p[i], p[i + 1], max(d[i] + .03, k[i] - d[i + 1]), 0, "under"); assert abs(low.area - A[sex, "files"][i]) < 1e-9, (low.area, A[sex, "files"][i])
out = {"mean_area_m2": {f"{a}/{b}": round(float(v.mean()), 4) for (a, b), v in A.items()}, "sd_area_m2": {f"{a}/{b}": round(float(v.std()), 4) for (a, b), v in A.items()}, "limit": {}}
for r, (big, small) in {**s.READINGS, "plan_1987": s.MODERN["plan_1987"], "small_25.6x4.9_scan": (None, "women_3.4")}.items():
    Fm = 25.6 * 4.9 if big is None else s.ROOMS[big][0] * s.ROOMS[big][1]; Ff = s.ROOMS[small][0] * s.ROOMS[small][1]
    out["limit"][r] = {q: [int(Fm / A["M", q].mean()), int(Ff / A["F", q].mean()), int(Fm / A["M", q].mean()) + int(Ff / A["F", q].mean())] for q in ("files", "sit", "lie_side", "lie_back", "stand")}
json.dump(out, open("bounds.json", "w"), indent=1); print(json.dumps(out, indent=1))
