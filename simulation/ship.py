"""The lower deck of the slave ship Brookes beside the two rooms at Elmina, at one scale: figure-ship-and-rooms.svg, ship.json

Room sizes of the ship and the space for each person: Abstract of the evidence for the abolition of the slave-trade (1791), chapter 3.
Numbers of people: the printed plan shows 292 on the lower deck and 130 on the shelves (Library of Congress, LCCN 98504459). The order
of the rooms and the way people lie follow the print. The rooms are drawn as rectangles, and the gun room has two rows (three on the print). The drawn number is what fits when each person has exactly the space allowed.
"""
import json, math
import shapes
from figures import F, INK, SOFT, WALL
ft = .3048
SPACE = {"man": (16 / 12 * ft, 6 * ft), "woman": (16 / 12 * ft, 70 / 12 * ft), "boy": (14 / 12 * ft, 5 * ft)}
BODY = {"man": (.463, 1.633), "woman": (.425, 1.539), "boy": (.463 / 1.633 * 52 / 12 * ft, 52 / 12 * ft)}
ROOMS = [("Men", 46, 25 + 4 / 12, "man", 6), ("Boys", 13.75, 25, "boy", 6), ("Women", 28.5, 23.5, "woman", 6), ("Gun room", 10.5, 12, "woman", 0)]
PRINT = dict(deck=292, shelves=130)
k = 23.4; X = 22


def across(L, W, who):
    """People side by side along L, lying across W, feet to the nearer side of the ship and heads to the middle, as on the print. Returns x, y, turn in metres."""
    w, h = SPACE[who]; n = int(L / w + 1e-9); r = int(W / h + 1e-9); top = r // 2; out = []
    for i in range(n):
        x = (i + .5) * L / n
        for q in range(top): out.append((x, W - (q + .5) * h, math.pi))
        for q in range(r - r // 2): out.append((x, (q + .5) * h, 0))
    return out


def elmina(L, W, who):
    """Rows across the room, then rows along it in the strip that is left."""
    w, h = SPACE[who]; r = int(W / h); n = int(L / w); left = W - r * h; out = [((i + .5) * L / n, (q + .5) * h, 0 if q else math.pi) for i in range(n) for q in range(r)]
    m = int(L / h)
    return out + [((i + .5) * L / m, r * h + (j + .5) * w, math.pi / 2) for j in range(int(left / w)) for i in range(m)]


def draw(o, people, who, x0, y0, W):
    a, b = BODY[who]; a = min(a, SPACE[who][0] * .94)                               # drawn no wider than the space allowed
    for x, y, t in people: o.append(shapes.use("lie_back", x0 + x * k, y0 + (W - y) * k, t, a, b, k))


def main():
    o = []; y = 20; H = 25 + 4 / 12; mid = H * ft * k / 2; n = dict(deck=0, shelves=0); per = {}
    text = lambda x, y, t, extra="": o.append(f'<text x="{x:.0f}" y="{y:.0f}" {extra}>{t}</text>')
    for part, title in (("deck", "The Brookes, lower deck: 292 people on the printed plan"), ("shelves", "The Brookes, shelves above the lower deck: 130 people on the printed plan")):
        text(X, y, title, 'font-weight="bold"'); y0 = y + 28; x = X
        for name, L, W, who, shelf in ROOMS:
            top = y0 + mid - W * ft * k / 2; l, w = L * ft, W * ft
            text(x + l * k / 2, y0 - 7, name, f'text-anchor="middle" fill="{SOFT}"')
            if part == "deck":
                q = across(l, w, who); draw(o, q, who, x, top, w); o.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{l*k:.1f}" height="{w*k:.1f}" fill="none" stroke="{WALL}" stroke-width="2"/>')
            else:
                q = []; o.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{l*k:.1f}" height="{w*k:.1f}" fill="none" stroke="#b9b3a6" stroke-width="1"/>')
                for side in (0, 1):
                    if not shelf: break
                    s = shelf * ft; sy = top + side * (w - s) * k; p = [(a, s / 2, math.pi * (1 - side)) for a, _, _ in across(l, SPACE[who][1] + .001, who)]
                    draw(o, p, who, x, sy, s); q += p; o.append(f'<rect x="{x:.1f}" y="{sy:.1f}" width="{l*k:.1f}" height="{s*k:.1f}" fill="none" stroke="{WALL}" stroke-width="2"/>')
            n[part] += len(q); per[name + ", " + part] = len(q); x += (L + 1.25 / 3) * ft * k
        y = y0 + 2 * mid + 34
    area = sum(L * W for _, L, W, _, _ in ROOMS) * ft * ft; both = sum(PRINT.values())
    text(X, y - 12, f"Together: {both} people, {area:.0f} m² of deck, {area/both:.2f} m² of deck for each person"); y += 22
    d = json.load(open("settled_layouts.json"))["layouts"]["to_stair_32/400"]; R = d["rooms"]; A = sum(l * w for l, w in R); c = d["counts"]
    fit = [elmina(*R[0], "man"), elmina(*R[1], "woman")]; m = len(fit[0]) + len(fit[1])
    for kind, title, line in (("400", "Elmina, the two rooms at the middle size: 400 people", f"400 people, {A:.0f} m² of floor, {A/400:.2f} m² for each person. {c['sit']} sit and {c['lie_side']+c['lie_back']} lie"),
                              ("ship", "Elmina, the same two rooms with the space for each person allowed on the ship", f"{m} people, {A:.0f} m² of floor, {A/m:.2f} m² for each person. All lie")):
        text(X, y, title, 'font-weight="bold"'); y0 = y + 12
        for i, (L, W) in enumerate(R):
            if kind == "400":
                for q in d["people"]:
                    if q[0] == i: o.append(shapes.use(q[1], X + q[2] * k, y0 + (W - q[3]) * k, math.radians(q[4]), q[5], q[6], k))
            else: draw(o, fit[i], ("man", "woman")[i], X, y0, W)
            o.append(f'<rect x="{X-1:.1f}" y="{y0-1:.1f}" width="{L*k+2:.1f}" height="{W*k+2:.1f}" fill="none" stroke="{WALL}" stroke-width="2"/>')
            text(X + L * k + 9, y0 + W * k / 2 + 5, ("Larger room", "Women’s room")[i], f'fill="{SOFT}"'); y0 += W * k + 12
        text(X, y0 + 8, line); y = y0 + 46
    o.append(f'<path d="M{X} {y-22:.0f}v8m0-4h{5*k:.0f}m0-4v8" stroke="{INK}" fill="none"/>'); text(X + 5 * k + 8, y - 14, "5 metres, the same scale for the ship and the castle")
    Hh = int(y)
    open("figure-ship-and-rooms.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {Hh}" {F} font-size="13" fill="{INK}"><title>The lower deck of the slave ship Brookes and the two rooms at Elmina, from above, at one scale</title><rect width="760" height="{Hh}" fill="#fff"/>' + shapes.defs() + "\n".join(o) + "</svg>")
    big = elmina(45.7, 4.9, "man"); w2 = elmina(11.1, 2.0, "woman"); B = 45.7 * 4.9 + 22.2; s = 19.2 * 4.6 + 22.2; sm = elmina(19.2, 4.6, "man")
    out = dict(source="https://en.wikisource.org/wiki/Abstract_of_the_evidence_for_the_abolition_of_the_slave-trade_(1791)/Chapter_3", printed=PRINT, drawn=n, drawn_by_room=per, deck_m2=round(area, 1), deck_m2_each=round(area / both, 3),
               shelves_m2=round(sum(2 * sh * L for _, L, _, _, sh in ROOMS) * ft * ft, 1), at_ship_space=dict(smallest=len(sm) + len(w2), middle=m, largest=len(big) + len(w2)),
               at_ship_crowding=dict(smallest=round(s / (area / both)), middle=round(A / (area / both)), largest=round(B / (area / both))))
    json.dump(out, open("ship.json", "w"), indent=1); print(out)


if __name__ == "__main__": main()
