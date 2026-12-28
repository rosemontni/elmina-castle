"""Writes simulation-site.json for the website, from results.json, settled.json, settled_layouts.json and brookes.json."""
import json, simulate as s, shapes, numpy as np
res = json.load(open("results.json")); rooms = {}; caps = {}
NAME = {"under_31": "small", "to_stair_32": "middle", "under_31_33": "large", "under_31_33_scan": "large_scan"}
def best(r, p):
    q = [x for x in res["results"] if x["reading"] == r and x["posture"] == p and x["bodies"] == "main" and x["asked"] == "as many as fit"]
    return max(q, key=lambda x: x["placed_median"])
for r, key in NAME.items():
    big, small = s.READINGS[r]; rooms[key] = {"men": s.ROOMS[big][:2], "women": s.ROOMS[small][:2]}; caps[key] = {}
    for p, out in (("stand", "stand"), ("sit", "sit"), ("lie_side", "lie"), ("lie_back", "lie_back")):
        b = best(r, p)
        caps[key][out] = dict(median=b["placed_median"], min=b["placed_min"], max=b["placed_max"], runs=b["runs"], arrangement=b["arrangement"])
def share(q, flip): return [[round(float(-u if flip else u), 4), round(float(-v if flip else v), 4)] for u, v in q]
outlines = {}; packed = {}
for p, out in (("stand", "stand"), ("sit", "sit"), ("lie_side", "lie"), ("lie_back", "lie_back")):
    fl = p.startswith("lie"); body, head = shapes.SH[p]
    outlines[out] = {"body": share(body, fl), "head": share(head, fl)}; packed[out] = [share(q, fl) for q in s.outline(p)]
S = json.load(open("settled.json")); SL = json.load(open("settled_layouts.json"))["layouts"]; spread = {}; practical = {}
POST = {"stand": "stand", "sit": "sit", "lie_side": "lie", "lie_back": "lie_back"}
for r, key in NAME.items():
    practical[key] = {POST.get(k, k): v for k, v in S["practical_by_posture"][r].items()}
    spread[key] = {k.split("/")[1]: dict(counts={POST[p]: c for p, c in v["counts"].items()}, gap_m=v["gap_m"],
        people={n: [[q[2], q[3], round((q[4] + (180 if q[1].startswith("lie") else 0)) % 360, 1), q[5], q[6], q[7], POST[q[1]]] for q in v["people"] if q[0] == i]
                for i, n in enumerate(("men", "women"))}) for k, v in SL.items() if k.startswith(r + "/")}
PS = ("any = floor / 0.23 m2, the least floor for each person in the most crowded cells measured in Haiti in 2021 (BINUH report, p. 9). "
      "sit, lie and lie_back = the number that fits with a gap of about 5 cm between people, never more than any. stand = any.")
NOTE = ("Metres and degrees. Room sizes: small = beneath 31 only (a lower limit); middle = beneath 31 and on to stair 32; large = beneath 31 and 33; "
    "large_scan = the same, with the women's room at its scanned width. Postures: stand, sit, lie (on the side), lie_back (flat on the back). "
    "practical = the practical limit, in people, by room size and posture; 'any' is the limit for a mixed room. "
    "capacity = the tightest packing, with bodies touching. It is a number to state. Do not draw it as a scene. "
    "spread = people spread over the floor, by room size and number of people (spread_numbers), up to the practical limit. A person is "
    "[x, y, turn, size across the body, size front to back on the floor, height as placed, posture]. x, y is the centre from the room's lower left "
    "corner; turn is counterclockwise. Keep the three decimals. outlines = the drawn body and head as closed polygons in shares of the person's own "
    "floor size: u from -0.5 (left) to 0.5 (right), v from -0.5 (back, or head end when lying) to 0.5 (front, or feet); at turn 0, u points to +x "
    "and v to +y. packed_outlines = the simple shapes the program placed; the drawn body stays inside them, and no two of them overlap.")
json.dump(dict(note=NOTE, seed=s.SEED, rooms=rooms, outlines=outlines, packed_outlines=packed, practical=practical, practical_m2_each=0.23,
               practical_source=PS, practical_url="https://binuh.unmissions.org/sites/default/files/2021.06.26_rapport_detention_final.pdf",
               capacity=caps, spread_numbers={k: sorted(int(n) for n in v) for k, v in spread.items()}, spread=spread, people_at_a_number=S["results"],
               brookes=json.load(open("brookes.json"))), open("simulation-site.json", "w"), separators=(",", ":"), ensure_ascii=False)
