"""Writes simulation-site.json for the website, from layouts.json, results.json, mixed.json and brookes.json."""
import json, simulate as s
lay = json.load(open("layouts.json")); res = json.load(open("results.json")); rooms = {}; people = {}; caps = {}
NAME = {"plan_1774": "small", "scan_width": "scan", "longer_room": "longer", "largest": "large"}
def best(r, p):
    q = [x for x in res["results"] if x["reading"] == r and x["posture"] == p and x["bodies"] == "main" and x["asked"] == "as many as fit"]
    return max(q, key=lambda x: x["placed_median"])
for r, key in NAME.items():
    big, small = s.READINGS[r]; rooms[key] = {"men": s.ROOMS[big][:2], "women": s.ROOMS[small][:2]}; people[key] = {}; caps[key] = {}
    for p, out in (("stand", "stand"), ("sit", "sit"), ("lie_side", "lie"), ("lie_back", "lie_back")):
        b = best(r, p); L = lay["layouts"][f"{r}/{p}/{b['arrangement']}"]["people"]
        caps[key][out] = dict(median=b["placed_median"], min=b["placed_min"], max=b["placed_max"], runs=b["runs"], arrangement=b["arrangement"])
        people[key][out] = {n: [[q[1], q[2], q[3], q[8], q[9], q[6]] for q in L if q[0] == i] for i, n in enumerate(("men", "women"))}
json.dump(dict(note="Metres and degrees. A person is [x, y, turn, size across the body, size front to back on the floor, height as placed]. "
    "x, y is the centre from the room's lower left corner; turn is counterclockwise. Standing people are ellipses, the others rectangles. "
    "lie is on the side, lie_back is on the back. The order is random and fixed, so the first n can be shown. "
    "A number above the capacity of a posture cannot be shown in that posture. small = plan of 1774; scan = women's room at the scanned width; "
    "longer = larger room 25 m long; large = largest reading.", seed=s.SEED, rooms=rooms, capacity=caps, sitting_while_the_rest_stand=json.load(open("mixed.json")),
    brookes=json.load(open("brookes.json")), people=people), open("simulation-site.json", "w"), separators=(",", ":"), ensure_ascii=False)
