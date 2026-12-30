"""Checks key-layouts.json. Uses only shapely and the saved outlines, and no code of the simulation.
For each layout: number of people by posture, any part outside the walls, overlap at the same height, the least distance. Writes: key-layouts-check.json"""
import json
from collections import Counter
from shapely.geometry import Polygon
from shapely.strtree import STRtree
out = {}
for name, d in json.load(open("key-layouts.json"))["layouts"].items():
    wall = area = deep = 0.0; near = 9.0; pairs = 0
    for r, (L, W) in enumerate(d["rooms"]):
        for level in (0, 1):
            P = [Polygon(o[level]) for q, _, o in d["people"] if q == r]; assert all(p.is_valid for p in P); tree = STRtree(P)
            for i, p in enumerate(P):
                x0, y0, x1, y1 = p.bounds; wall = max(wall, -x0, -y0, x1 - L, y1 - W)
                for j in tree.query(p.buffer(.15)):
                    if j <= i: continue
                    near = min(near, p.distance(P[j])); c = p.intersection(P[j])
                    if c.area > 1e-9: pairs += 1; area = max(area, c.area); deep = max(deep, 2 * c.area / c.length)
    out[name] = dict(people=len(d["people"]), by_posture=dict(Counter(q[1] for q in d["people"])), outside_walls_mm=round(wall * 1000, 2), overlapping_pairs=pairs, deepest_overlap_mm=round(deep * 1000, 3), least_distance_mm=round(near * 1000, 1))
    print(name, out[name])
json.dump(out, open("key-layouts-check.json", "w"), indent=1)
