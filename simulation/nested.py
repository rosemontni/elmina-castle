"""How many people can all sit when each sits between the legs of the person behind.

People sit in files. Everyone in a file faces the same way, with the knees drawn up and apart and the legs on either side of the
person in front. The first person of a file has the back to the wall, the last has the legs in front.
Bodies are rigid outlines at two heights. Low: the hips and the legs. High: the shoulders. Nothing overlaps at the same height,
but the legs may pass under the shoulders of the person in front (variant "under"). In the variant "beside" the legs stay outside
the shoulders too, so nothing overlaps at all when seen from above.
The gap is kept between a back and the knees behind it, between the feet and the legs in front of them, and between files. At one point, where
the thighs pass the back in front, people are closer. The least distance is measured with shapely in every layout and saved.

The same program is run on a cell in Mukobeko prison, Zambia: 8 by 4 m, 140 to 150 people (Human Rights Watch, 2010).

Usage: python nested.py [runs]      Writes: nested.json, nested_layouts.json
"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
from shapely.geometry import Polygon, box
from shapely.affinity import affine_transform, translate
from shapely.ops import unary_union
from shapely.strtree import STRtree
import simulate as s

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
GAPS = [0.0, 0.01, 0.02, 0.05]       # m
LEG = 0.070                          # breadth of the lower leg, share of stature (calf girth / pi, ANSUR II men, rounded)
STEP = 0.005                         # m: grid for sliding one file against the next
TODAY = 1.70                         # m: stature of men in Accra, 2017, for the prison cell
TEST = {"mukobeko": (8.0, 4.0, "M")}


def shape(p, front, step, gap, variant):
    """Low and high outlines of one person, back at y = 0, facing +y. front: the person ahead, whose back is at y = step."""
    h, w, d, k = p; hip = s.HIP * w / 2; t = LEG * h; low = [box(-hip, 0, hip, d)]
    if front is None:                                                                 # last of the file: legs straight ahead
        low += [box(min(e * (hip - t), e * hip), d * .5, max(e * (hip - t), e * hip), k) for e in (-1, 1)]
    else:
        inner = max((s.HIP if variant == "under" else 1.0) * front[1] / 2 + gap, hip - t)
        low += [Polygon([(e * (hip - t), d * .5), (e * hip, d * .5), (e * hip, d), (e * (inner + t), step), (e * (inner + t), k), (e * inner, k), (e * inner, step), (e * (hip - t), d)]).buffer(0) for e in (-1, 1)]
    low = unary_union(low); assert low.geom_type == "Polygon", (p, front, step); high = Polygon(s.oval(0, d / 2, w / 2, d / 2, 2.6))
    if variant == "beside": low = high = unary_union([low, high])
    return low, high


def file_(pool, i, size, gap, variant):
    """People from pool[i] on in one file of the given length. Returns next index and [(index, y)]."""
    got = [(i, 0.0)]; y = 0.0
    if pool[i][3] > size: return i, []
    while i + 1 < len(pool):
        a, b = pool[i], pool[i + 1]
        z = y + max(a[2] + max(gap, .03), a[3] - b[2] + gap)                                     # clear of the back in front (at least 3 cm for the thighs), feet short of the next legs
        if z + b[3] > size: break
        i += 1; y = z; got.append((i, y))
    return i + 1, got


def edges(low, high, size):
    """Furthest left and right of a file in every slab of the grid, at both levels."""
    n = int(np.ceil(size / STEP)) + 1; L = np.full((2, n), 9.0); R = np.full((2, n), -9.0)
    for lev, geoms in enumerate((low, high)):
        for g in geoms:
            q = np.array(g.exterior.coords); P, Q = q[:-1], q[1:]; m = max(2, int(np.abs(Q - P).max() / (STEP / 4)) + 2); u = np.linspace(0, 1, m)[:, None, None]
            v = (P + (Q - P) * u).reshape(-1, 2); k = np.clip((v[:, 1] / STEP).astype(int), 0, n - 1)
            np.minimum.at(L[lev], k, v[:, 0]); np.maximum.at(R[lev], k, v[:, 0])
    return L, R


def spread(v, m, f):
    """Largest (or least) value within m grid steps, so that corners keep the gap too."""
    return f([np.roll(np.pad(v, ((0, 0), (m, m)), mode="edge"), k, 1)[:, m:-m] if m else v for k in range(-m, m + 1)], axis=0)


def pack(pool, L, W, gap, variant, i=0, most=999):
    """Files across a room of L by W, side by side along L, all facing +y. Returns people, next index and the used length after each file."""
    x = None; people = []; front = None; m = int(np.ceil(gap / STEP)) + 1; used = [(0, 0.0, i)]
    while len(used) <= most:
        j, line = file_(pool, i, W, gap, variant)
        if not line: break
        low, high = [], []
        for n, (q, y) in enumerate(line):
            nxt = line[n + 1] if n + 1 < len(line) else None
            a, b = shape(pool[q], pool[nxt[0]] if nxt else None, nxt[1] - y if nxt else 0, gap, variant)
            low.append(translate(a, 0, y)); high.append(translate(b, 0, y))
        l, r = edges(low, high, W); left = l.min()
        x = -left if front is None else max(-left, float(np.max(spread(front, m, np.max) + gap + 1e-4 - l)))
        if x + r.max() > L: break
        people += [(q, x, y, translate(a, x), translate(b, x)) for (q, y), a, b in zip(line, low, high)]
        now = np.where(r > -8, r + x, -9.0); front = now if front is None else np.maximum(front, now); i = j
        used.append((len(people), float(front.max()), i))
    return people, used


def turn(q, x0, W):
    """A person of a block packed as (W, rest) turned a quarter, to stand in the last part of the room."""
    f = lambda g: affine_transform(g, [0, 1, 1, 0, x0, 0])
    return (q[0], x0 + q[2], q[1], f(q[3]), f(q[4]), 1)


def fill(pool, L, W, gap, variant):
    """Files across the room, with the last part of the room given to files along it if that seats more. Also all files along it."""
    A, used = pack(pool, L, W, gap, variant); best = [q + (0,) for q in A]
    for n, x, i in used[-9:] + used[:1]:
        x0 = x + gap if n else 0.0
        if L - x0 < .5: continue
        B, _ = pack(pool, W, L - x0, gap, variant, i)
        if n + len(B) > len(best): best = [q + (0,) for q in A[:n]] + [turn(q, x0, W) for q in B]
    return best


def least(people, L, W):
    """Smallest distance between two people at the same height, largest shared area, and the largest crossing of a wall."""
    near = 9.0; area = 0.0; wall = 0.0
    for lev in (3, 4):
        P = [q[lev] for q in people]; tree = STRtree(P)
        for i, g in enumerate(P):
            x0, y0, x1, y1 = g.bounds; wall = max(wall, -x0, -y0, x1 - L, y1 - W)
            for j in tree.query(g.buffer(.12)):
                if j > i:
                    near = min(near, g.distance(P[j]))
                    area = max(area, g.intersection(P[j]).area)
    return near, area, wall


def one(job):
    room, gap, variant, run, body = job; L, W, sex = (TEST if room in TEST else s.ROOMS)[room]
    rng = np.random.default_rng([s.SEED, 21, len(room), int(gap * 1000), run, variant == "under"])
    pool = s.people(rng, 3000, sex, scale=(TODAY / s.STATURE["M"] if body == "today" else 1.0))
    best = fill(pool, L, W, gap, variant)
    return job, len(best), least(best, L, W), [[round(float(v), 3) for v in pool[q[0]]] + [round(q[1], 3), round(q[2], 3), q[5]] for q in best] if run == 0 else None


if __name__ == "__main__":
    jobs = [(r, g, v, k, "study") for r in s.ROOMS for g in GAPS for v in ("under", "beside") for k in range(RUNS)]
    jobs += [("mukobeko", g, v, k, b) for g in GAPS for v in ("under", "beside") for k in range(RUNS) for b in ("study", "today")]
    got = {}; ch = {g: [9.0, 0.0, 0.0] for g in GAPS}
    with Pool(os.cpu_count()) as pool:
        for job, n, (near, area, wall), _ in pool.imap_unordered(one, jobs):
            got[job] = n; c = ch[job[1]]; c[0] = min(c[0], near); c[1] = max(c[1], area); c[2] = max(c[2], wall)
    print("gap: least distance (m), largest shared area (m2), wall crossing (m)", ch); out = []
    def add(name, rooms, area, body="study"):
        for v in ("under", "beside"):
            for g in GAPS:
                each = [np.array([got[q, g, v, k, body] for k in range(RUNS)]) for q in rooms]; T = sum(each)
                out.append(dict(rooms=name, bodies=body, legs=v, gap_m=g, runs=RUNS, median=int(np.median(T)), min=int(T.min()), max=int(T.max()),
                                larger_room=int(np.median(each[0])), smallest_room=int(np.median(each[-1])), per_m2=round(float(np.median(T)) / area, 2)))
    for r, rooms in {**s.READINGS, **s.MODERN}.items(): add(r, rooms, sum(s.ROOMS[q][0] * s.ROOMS[q][1] for q in rooms))
    for b in ("study", "today"): add("mukobeko", ("mukobeko",), 32.0, b)
    json.dump(dict(check={str(g): dict(least_distance_m=round(c[0], 4), largest_shared_area_m2=round(c[1], 8), wall_crossing_m=round(c[2], 5)) for g, c in ch.items()}, results=out), open("nested.json", "w"), indent=1)
    for o in out: print(*o.values())
