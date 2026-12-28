"""Second check for overlap, written apart from the packing program. It uses the shapely library and shares no code with
the packing except the body outlines. It reads the saved layouts and measures the area shared by every pair of neighbours
and any part of a body outside the walls.

Usage: python check_layouts.py        (needs numpy and shapely)      Writes: overlap-check.json
"""
import json
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from simulate import outline

SHAPE = {p: unary_union([Polygon(q) for q in outline(p)]) for p in ("stand", "sit", "lie_side", "lie_back")}

def body(p, x, y, turn, a, b):
    return affinity.translate(affinity.rotate(affinity.scale(SHAPE[p], a, b, origin=(0, 0)), turn, origin=(0, 0)), x, y)

def test(rooms, people):
    """people: room, posture, x, y, turn, a, b. Returns pairs, overlapping pairs, deepest overlap and wall crossing (mm)."""
    near = pairs = 0; deep = wall = 0.0; gap = []
    for r, (L, W) in enumerate(rooms):
        P = [body(*q[1:7]) for q in people if q[0] == r]
        if not P: continue
        for q in P:
            x0, y0, x1, y1 = q.bounds; wall = max(wall, -x0, -y0, x1 - L, y1 - W)
        tree = STRtree(P); least = np.full(len(P), 9.0)
        for i, q in enumerate(P):
            for j in tree.query(q.buffer(.3)):
                if j <= i: continue
                near += 1; d = q.distance(P[j]); least[i] = min(least[i], d); least[j] = min(least[j], d)
                if d == 0:
                    c = q.intersection(P[j]); s = 2 * c.area / c.length if c.length and c.area > 1e-12 else 0      # mean depth of the shared sliver
                    if s > 1e-6: pairs += 1; deep = max(deep, s)
        gap += list(least)
    return dict(people=len(people), neighbour_pairs=near, overlapping_pairs=pairs, deepest_overlap_mm=round(deep * 1000, 2),
                wall_crossing_mm=round(max(wall, 0) * 1000, 2), gap_to_nearest_cm_median=round(float(np.median(gap)) * 100, 1), gap_to_nearest_cm_min=round(float(np.min(gap)) * 100, 1))

def main():
    out = {}
    for k, d in json.load(open("layouts.json"))["layouts"].items():
        p = k.split("/")[1]; out["packed/" + k] = test(d["rooms"], [(q[0], p, q[1], q[2], q[3], q[8], q[9]) for q in d["people"]])
    for k, d in json.load(open("settled_layouts.json"))["layouts"].items(): out["settled/" + k] = test(d["rooms"], d["people"])
    json.dump(out, open("overlap-check.json", "w"), indent=1)
    for k, v in out.items(): print(k, v)

if __name__ == "__main__": main()
