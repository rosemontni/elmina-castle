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
HOLD = {(q["rooms"], q["posture"]): q["median"] for q in json.load(open("holding.json"))["results"] if q["gap_m"] == .05 and q["body_scale"] == 1}
POST = {"stand": "stand", "sit": "sit", "lie_side": "lie", "lie_back": "lie_back"}
for r, key in NAME.items():
    practical[key] = {POST[p]: HOLD[r, p] for p in ("sit", "lie_side", "lie_back")}
    practical[key].update(stand=None, any=HOLD[r, "sit"])
    spread[key] = {k.split("/")[1]: dict(counts={POST[p]: c for p, c in v["counts"].items()}, gap_m=v["gap_m"],
        people={n: [[q[2], q[3], round((q[4] + (180 if q[1].startswith("lie") else 0)) % 360, 1), q[5], q[6], q[7], POST[q[1]]] for q in v["people"] if q[0] == i]
                for i, n in enumerate(("men", "women"))}) for k, v in SL.items() if k.startswith(r + "/")}
PS = ("The largest number of people who can all sit (any, sit), or all lie on the side (lie) or flat (lie_back), at the same time, with at least 5 cm "
      "between them. The 5 cm is our assumption; by_gap gives 2 and 10 cm, and bodies 10 percent smaller. stand is empty, because people held for days or weeks need to sit and to sleep.")
CELLS = [dict(place="Rwanda, dormitory buildings", year=1995, m2_each=[0.17, 0.17], confinement="not stated; may have had bunks", url="https://www.hrw.org/report/1995/04/01/crisis-continues"),
         dict(place="Rwanda, open courtyards", year=1995, m2_each=[0.25, 0.25], confinement="not stated", url="https://www.hrw.org/report/1995/04/01/crisis-continues"),
         dict(place="Mukobeko prison, Zambia", year=2010, m2_each=[0.21, 0.23], confinement="4 p.m. to 6 a.m.", url="https://www.hrw.org/report/2010/04/27/unjust-and-unhealthy/hiv-tb-and-abuse-zambian-prisons"),
         dict(place="Haiti, three places of detention", year=2021, m2_each=[0.23, 0.31], confinement="more than 23 hours a day; bunks and hammocks in some cells", url="https://binuh.unmissions.org/sites/default/files/2021.06.26_rapport_detention_final.pdf"),
         dict(place="Maula prison, Malawi", year=2015, m2_each=[0.29, 0.29], confinement="fifteen hours a day", url="https://www.msf.org/malawi-detained-having-dream")]
NOTE = ("Metres and degrees. Room sizes: small = beneath 31 only (a lower limit); middle = beneath 31 and on to stair 32; large = beneath 31 and 33; "
    "large_scan = the same, with the women's room at its scanned width. Postures: stand, sit, lie (on the side), lie_back (flat on the back). "
    "practical = the number of people who can all sit, or all lie down, at the same time (see practical_source). Above it, people can sit or lie only in turns. "
    "scene_limit = the most people to draw: 0.17 m2 each, the least floor in the prisons compared (prison_cells). "
    "capacity = the tightest packing, with bodies touching. It is for checking the program only. "
    "spread = people spread over the floor, by room size and number of people (spread_numbers), up to scene_limit. A person is "
    "[x, y, turn, size across the body, size front to back on the floor, height as placed, posture]. x, y is the centre from the room's lower left "
    "corner; turn is counterclockwise. Keep the three decimals. outlines = the drawn body and head as closed polygons in shares of the person's own "
    "floor size: u from -0.5 (left) to 0.5 (right), v from -0.5 (back, or head end when lying) to 0.5 (front, or feet); at turn 0, u points to +x "
    "and v to +y. packed_outlines = the simple shapes the program placed; the drawn body stays inside them, and no two of them overlap.")
json.dump(dict(note=NOTE, seed=s.SEED, rooms=rooms, outlines=outlines, packed_outlines=packed, practical=practical, scene_limit={NAME[r]: v for r, v in S["scene_limit"].items()}, by_gap=[dict(q, rooms=NAME[q["rooms"]], posture=POST[q["posture"]]) for q in json.load(open("holding.json"))["results"] if q["rooms"] in NAME],
               nested=json.load(open("nested.json"))["results"], plan_1987=[q for q in json.load(open("holding.json"))["results"] if q["rooms"] not in NAME],
               practical_source=PS, prison_cells=CELLS,
               capacity=caps, spread_numbers={k: sorted(int(n) for n in v) for k, v in spread.items()}, spread=spread, people_at_a_number=S["results"],
               brookes=json.load(open("brookes.json"))), open("simulation-site.json", "w"), separators=(",", ":"), ensure_ascii=False)
