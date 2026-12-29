"""Figures from the simulation's own output: figure-rooms-by-number.svg and figure-capacity.svg"""
import json, math
import shapes
from collections import Counter
F = 'font-family="Liberation Sans, Arial, sans-serif"'
INK, SOFT, WALL, SIT, STAND = "#1a1a1a", "#555", "#7a1f1f", "#c3b69b", "#4a4a48"
import os
res = json.load(open("results.json"))["results"] if os.path.exists("results.json") else []

def scene(o, d, x0s, y, k):
    """Draw the two rooms of one layout side by side."""
    for q in d["people"]:
        W = d["rooms"][q[0]][1]
        o.append(shapes.use(q[1], x0s[q[0]] + q[2] * k, y + (W - q[3]) * k, math.radians(q[4]), q[5], q[6], k))
    for x, (L, W) in zip(x0s, d["rooms"]):
        o.append(f'<rect x="{x-1.5:.1f}" y="{y-1.5:.1f}" width="{L*k+3:.1f}" height="{W*k+3:.1f}" fill="none" stroke="{WALL}" stroke-width="3"/>')

def words(c):
    names = (("lie", "lying"), ("sit", "sitting"), ("stand", "standing"))
    c = dict(lie=c["lie_side"] + c["lie_back"], sit=c["sit"], stand=c["stand"])
    q = [f"{c[a]} {b}" for a, b in names if c[a]]
    return "all " + q[0].split()[1] if len(q) == 1 else ", ".join(q)

def rooms(reading, numbers, name, stacked=False):
    L = json.load(open("settled_layouts.json"))["layouts"]; S = {(r["rooms"], r["people"]): r for r in json.load(open("settled.json"))["results"]}
    first = L[f"{reading}/{numbers[0]}"]["rooms"]; gap = 22; x0 = 14; o = []; (La, Wa), (Lb, Wb) = first
    k = 730 / La if stacked else 709 / (La + Lb); x1 = x0 if stacked else x0 + k * La + gap; y = 46 if stacked else 62
    if not stacked: o.append(f'<text x="{x0}" y="22" font-weight="bold">Larger room, {La} × {Wa} m</text><text x="{x1:.0f}" y="22" font-weight="bold">Women’s room, {Lb} × {Wb:.1f} m</text>')
    else: o.append(f'<text x="{x0}" y="18" font-weight="bold">Larger room, {La} × {Wa} m, with the women’s room, {Lb} × {Wb:.1f} m, below it</text>')
    for n in numbers:
        d = L.get(f"{reading}/{n}")
        area = La * Wa + Lb * Wb
        if d is None:
            o.append(f'<text x="{x0}" y="{y-2}">{n:,} people: {area/n:.2f} m² for each person. This is less floor than in any of the prisons we compared with, and it is not drawn.</text>'); y += 24; continue
        o.append(f'<text x="{x0}" y="{y-8}">{n:,} people, {area/n:.2f} m² each: {words(d["counts"])}</text>')
        if stacked:
            top = dict(d, people=[q for q in d["people"] if q[0] == 0], rooms=[d["rooms"][0]]); low = dict(d, people=[[0] + q[1:] for q in d["people"] if q[0] == 1], rooms=[d["rooms"][1]])
            scene(o, top, (x0,), y, k); scene(o, low, (x0,), y + Wa * k + 9, k); y += (Wa + Wb) * k + 9 + 32
        else: scene(o, d, (x0, x1), y, k); y += max(Wa, Wb) * k + 36
    y += 2; xx = x0
    for p, lab, a, b, w in (("lie_back", "Lying on the back", .236, .8, 130), ("lie_side", "Lying on the side", .17, 1.1, 130), ("sit", "Sitting, knees drawn up", .463, .537, 165), ("stand", "Standing", .463, .236, 80)):
        q = {"lie_back": (.463, 1.633, 12), "lie_side": (.236, 1.633, 12)}.get(p, (a, b, 26))
        o.append(shapes.use(p, xx + 9, y - 5, math.pi / 2 if p.startswith("lie") else 0, q[0], q[1], q[2]) + f'<text x="{xx+24}" y="{y}">{lab}</text>'); xx += w + 14
    o.append(f'<path d="M{xx+8} {y-8:.0f}v8m0-4h{5*k:.0f}m0-4v8" stroke="{INK}" fill="none"/><text x="{xx+14+5*k:.0f}" y="{y:.0f}">5 metres</text>')
    HH = int(y + 14)
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {HH}" {F} font-size="13" fill="{INK}"><title>Simulated floor plans of the two rooms with {", ".join(f"{n:,}" for n in numbers)} people</title><rect width="760" height="{HH}" fill="#fff"/>' + shapes.defs() + "\n".join(o) + "</svg>")

def outlines(name):
    k = 14.7; x = 20; y = 42; o = []
    R = [(45.7, 4.9, "#f1efe9", "#8a8574", 1), (25.6, 4.7, "#e3d5cb", "#7a1f1f", 1), (19.2, 4.6, "#cfb0a8", "#7a1f1f", 0)]
    o.append(f'<text x="{x}" y="28" font-weight="bold">Larger room (beneath numbers 31 and 33)</text>')
    for L, W, f, st, dash in R:
        o.append(f'<rect x="{x}" y="{y}" width="{L*k:.1f}" height="{W*k:.1f}" fill="{f}" stroke="{st}" stroke-width="1.5" {"stroke-dasharray=" + chr(34) + "6 4" + chr(34) if dash else ""}/>')
    for cx, a, b in ((9.6, "Beneath 31, 88 m²", "19.2 × 4.6 m"), (22.45, "To stair 32", "25.6 × 4.7 m"), (35.6, "Beneath 31 and 33, 224 m²", "45.7 × 4.9 m")):
        o.append(f'<text x="{x+cx*k:.0f}" y="{y+31}" text-anchor="middle">{a}</text><text x="{x+cx*k:.0f}" y="{y+49}" text-anchor="middle">{b}</text>')
    o.append(f'<text x="{x}" y="152" font-weight="bold">Women’s room (number 53)</text>')
    o.append(f'<rect x="{x}" y="164" width="{11.1*k:.1f}" height="{3.4*k:.1f}" fill="#f1efe9" stroke="#8a8574" stroke-width="1.5" stroke-dasharray="6 4"/><rect x="{x}" y="164" width="{11.1*k:.1f}" height="{2*k:.1f}" fill="#cfb0a8" stroke="#7a1f1f" stroke-width="1.5"/>')
    o.append('<text x="196" y="183">Plan of 1774: 11.1 × 2.0 m, 22 m²</text><text x="196" y="207">Laser scan: 11.1 × 3.4 m, 38 m²</text>')
    o.append(f'<text x="{x}" y="252" font-weight="bold">Sizes measured on the floor plan of 1987</text>')
    for cx, L, W, t in ((0, 28.5, 4.5, "28.5 × 4.5 m, 128 m²"), (31, 8.1, 3.0, "8.1 × 3.0 m, 24 m²")):
        o.append(f'<rect x="{x+cx*k:.1f}" y="264" width="{L*k:.1f}" height="{W*k:.1f}" fill="#e4e8e9" stroke="#6b808a" stroke-width="1.5"/><text x="{x+(cx+L/2)*k:.0f}" y="{264+(W*k/2+5 if L > 20 else W*k+18):.0f}" text-anchor="middle">{t}</text>')
    o.append(f'<path d="M{x} 352v8m0-4h{10*k:.0f}m0-4v8" stroke="{INK}" fill="none"/><text x="{x+10*k+8:.0f}" y="360">10 metres</text>')
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 712 374" {F} font-size="13" fill="{INK}"><title>Outlines of the two places of confinement, drawn to one scale</title><rect width="712" height="374" fill="#fff"/>' + "\n".join(o) + "</svg>")

def best(reading, posture):
    q = [r for r in res if r["reading"] == reading and r["posture"] == posture and r["bodies"] == "main" and r["asked"] == "as many as fit"]
    return max(q, key=lambda r: r["placed_median"])

def capacity(name):
    """How many people can all sit, or all lie down, at the same time, with a 5 cm gap. Colours as in the floor plans."""
    LAB = {"under_31": "Smallest room size, 111 m²", "to_stair_32": "Middle room size, 143 m²", "under_31_33": "Largest room size, 246 m²", "under_31_33_scan": "Largest, with the scanned width of the women’s room, 262 m²", "plan_1987": "Sizes measured on the floor plan of 1987, 153 m²"}
    P = [("nested", "Sit between legs", "#7d6c49"), ("sit", "Sit, 5 cm apart", "#b3a27f"), ("lie_side", "Lie on the side", "#6b808a"), ("lie_back", "Lie flat", "#9fb0b3")]
    h = {(q["rooms"], q["posture"]): q["median"] for q in json.load(open("holding.json"))["results"] if q["gap_m"] == .05 and q["body_scale"] == 1}
    h.update({(q["rooms"], "nested"): q["median"] for q in json.load(open("nested.json"))["results"] if q["gap_m"] == 0 and q["legs"] == "under"})
    x0 = 150; k = 540 / 1290; y = 50; o = []
    for v in (0, 200, 400, 600, 800, 1000, 1200):
        line = f'stroke="#555" stroke-dasharray="4 3"' if v in (400, 1000) else 'stroke="#e4e1d9"'
        o.append(f'<line x1="{x0+v*k:.1f}" x2="{x0+v*k:.1f}" y1="26" y2="592" {line}/><text x="{x0+v*k:.1f}" y="19" text-anchor="middle" fill="{SOFT}">{v:,}</text>')
    for r, lab in LAB.items():
        o.append(f'<rect x="10" y="{y-9}" width="{12+7*len(lab)}" height="18" fill="#fff"/><text x="12" y="{y+5}" font-weight="bold">{lab}</text>'); y += 14
        for p, pl, c in P:
            v = h[r, p]; w = v * k
            o.append(f'<text x="{x0-8}" y="{y+13}" text-anchor="end" fill="{SOFT}">{pl}</text><path d="M{x0} {y+2}h{w-3:.1f}q3 0 3 3v8q0 3 -3 3h-{w-3:.1f}z" fill="{c}"/>'
                     f'<rect x="{x0+w+3:.1f}" y="{y+1}" width="{38 if v > 999 else 30}" height="16" fill="#fff"/><text x="{x0+w+6:.1f}" y="{y+14}">{v:,}</text>'); y += 20
        y += 14
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 600" {F} font-size="13" fill="{INK}"><title>How many people can all sit, or all lie down, at the same time, by room size</title><rect width="760" height="600" fill="#fff"/>' + "\n".join(o) + "</svg>")

def brookes(name):
    """Space per person drawn to one scale. Every shape is 1 ft 4 in (0.41 m) wide, the width the ship's plan allows, except the boy's."""
    ft = .3048; W = 16 / 12 * ft; k = 118.0
    BOY = (52 / 12 * ft * .463 / 1.633, 52 / 12 * ft)       # 4 ft 4 in tall, the greatest height of a child under the Act of 1788; the man's proportions
    out = dict(source="Description of the slave ship Brookes, transcript of the print, https://en.wikisource.org/wiki/Abstract_of_the_evidence_for_the_abolition_of_the_slave-trade_(1791)/Chapter_3", brookes=[], elmina=[])
    o = []; base = 262; x = 20
    o.append(f'<text x="{x}" y="22" font-weight="bold">Plan of the slave ship Brookes: space allowed to lie down</text>')
    for lab, L, w, body in (("Man", 6 * ft, W, (.463, 1.633)), ("Woman", 70 / 12 * ft, W, (.425, 1.539)), ("Boy", 5 * ft, 14 / 12 * ft, BOY)):
        o.append(f'<rect x="{x}" y="{base-L*k:.1f}" width="{w*k:.1f}" height="{L*k:.1f}" fill="#efe7e3" stroke="{WALL}" stroke-width="1.5"/>' + (shapes.use("lie_back", x + w * k / 2, base - L * k / 2, 0, *body, k) if body else "") + f'<rect x="{x}" y="{base-L*k:.1f}" width="{w*k:.1f}" height="{L*k:.1f}" fill="none" stroke="{WALL}" stroke-width="1.5"/>' +
                 f'<text x="{x+w*k/2:.0f}" y="{base+18}" text-anchor="middle">{lab}</text><text x="{x+w*k/2:.0f}" y="{base+35}" text-anchor="middle" fill="{SOFT}">{L*w:.2f} m²</text>')
        out["brookes"].append(dict(person=lab, length_m=round(L, 3), width_m=round(w, 3), area_m2=round(L * w, 3))); x += 84
    y = 338
    o.append(f'<text x="20" y="{y-12}" font-weight="bold">Elmina: floor for each person, drawn at the same width as a man’s space on the ship</text>')
    x = 20
    for lab, A in (("Middle room size, 143 m²", 25.6 * 4.7 + 11.1 * 2.0), ("Largest room size, 246 m²", 45.7 * 4.9 + 11.1 * 2.0)):
        o.append(f'<text x="{x}" y="{y+8}">{lab}</text>'); bb = y + 46 + 6 * ft * k
        for n in (300, 400, 500, 1000):
            a = A / n; L = a / W
            o.append(f'<rect x="{x}" y="{bb-6*ft*k:.1f}" width="{W*k:.1f}" height="{6*ft*k:.1f}" fill="none" stroke="#9a9488" stroke-dasharray="3 3"/>'
                     f'<rect x="{x}" y="{bb-L*k:.1f}" width="{W*k:.1f}" height="{L*k:.1f}" fill="{WALL}"/>'
                     f'<text x="{x+W*k/2:.0f}" y="{bb+18:.0f}" text-anchor="middle">{n:,}</text><text x="{x+W*k/2:.0f}" y="{bb+35:.0f}" text-anchor="middle" fill="{SOFT}">{a:.2f} m²</text>')
            out["elmina"].append(dict(reading=lab, people=n, area_m2=round(a, 3), length_at_that_width_m=round(L, 3))); x += 84
        x += 26
    o.append(f'<text x="20" y="{bb+60:.0f}" fill="{SOFT}">Dashed outline: a man’s space on the ship. Numbers below the bars are people held in the two rooms.</text>')
    o.append(f'<path d="M560 {base-8}v8m0-4h{k:.0f}m0-4v8" stroke="{INK}" fill="none"/><text x="{560+k+8:.0f}" y="{base}">1 metre</text>')
    H = int(bb + 74)
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 {H}" {F} font-size="13" fill="{INK}"><title>Space per person on the plan of the Brookes and in the rooms at Elmina, to one scale</title><rect width="740" height="{H}" fill="#fff"/>' + shapes.defs() + "\n".join(o) + "</svg>")
    json.dump(out, open("brookes.json", "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    outlines("figure-3-rooms.svg")
    brookes("figure-brookes.svg")
    rooms("to_stair_32", [300, 400, 500, 1000], "figure-rooms-by-number.svg")
    rooms("under_31_33", [300, 400, 500, 1000], "figure-largest-room.svg", stacked=True)
    capacity("figure-capacity.svg")
    shapes.postures("figure-postures.svg")
