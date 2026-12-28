"""Figures from the simulation's own output: figure-rooms-by-number.svg and figure-capacity.svg"""
import json, math
from collections import Counter
F = 'font-family="Liberation Sans, Arial, sans-serif"'
INK, SOFT, WALL, SIT, STAND = "#1a1a1a", "#555", "#7a1f1f", "#c3b69b", "#4a4a48"
import os
lay = json.load(open("mixed_layouts.json")) if os.path.exists("mixed_layouts.json") else {}
res = json.load(open("results.json"))["results"] if os.path.exists("results.json") else []

def rooms(reading, numbers, name):
    k = 24.0; gap = 22; x0 = 14; widest = lay[f"{reading}/{numbers[0]}"]["rooms"]
    WW = int(x0 * 2 + gap + k * (widest[0][0] + widest[1][0])) + 1
    y = 62; o = []
    o.append(f'<text x="{x0}" y="22" font-weight="bold">Larger room, {widest[0][0]} × {widest[0][1]} m</text>')
    x1 = x0 + k * widest[0][0] + gap
    o.append(f'<text x="{x1:.0f}" y="22" font-weight="bold">Women’s room, {widest[1][0]} × {widest[1][1]:.1f} m</text>')
    for n in numbers:
        d = lay[f"{reading}/{n}"]; H = max(r[1] for r in d["rooms"]) * k
        c = Counter(p[1] for p in d["people"])
        say = f'{c["sit"]} sitting, {c["stand"]} standing' if c["sit"] and c["stand"] else ("all sitting" if c["sit"] else "all standing")
        o.append(f'<text x="{x0}" y="{y-8}">{n:,} people: {say}</text>')
        for i, (L, W) in enumerate(d["rooms"]):
            xx = x0 if i == 0 else x1
            for r, post, px, py, t, a, b in d["people"]:
                if r != i: continue
                T = f'transform="translate({xx+px*k:.1f} {y+(W-py)*k:.1f}) rotate({-math.degrees(t)%360:.0f})"'
                if post == "stand": o.append(f'<ellipse {T} rx="{a*k/2:.1f}" ry="{b*k/2:.1f}" fill="{STAND}" stroke="#fff" stroke-width=".5"/>')
                else: o.append(f'<rect {T} x="{-a*k/2:.1f}" y="{-b*k/2:.1f}" width="{a*k:.1f}" height="{b*k:.1f}" rx="3" fill="{SIT}" stroke="#fff" stroke-width=".7"/>')
            o.append(f'<rect x="{xx-1.5}" y="{y-1.5}" width="{L*k+3:.1f}" height="{W*k+3:.1f}" fill="none" stroke="{WALL}" stroke-width="3"/>')
        y += H + 36
    y -= 8
    o.append(f'<rect x="{x0}" y="{y-10}" width="11" height="12" rx="3" fill="{SIT}"/><text x="{x0+17}" y="{y}">Sitting, knees drawn up</text>')
    o.append(f'<ellipse cx="{x0+190}" cy="{y-4}" rx="6" ry="3.2" fill="{STAND}"/><text x="{x0+202}" y="{y}">Standing</text>')
    X = x1; o.append(f'<path d="M{X:.0f} {y-8}v8m0-4h{5*k:.0f}m0-4v8" stroke="{INK}" fill="none"/><text x="{X+5*k+8:.0f}" y="{y}">5 metres</text>')
    HH = int(y + 14)
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WW} {HH}" {F} font-size="13" fill="{INK}"><title>Simulated floor plans of the two rooms with {", ".join(f"{n:,}" for n in numbers)} people</title><rect width="{WW}" height="{HH}" fill="#fff"/>' + "\n".join(o) + "</svg>")

def best(reading, posture):
    q = [r for r in res if r["reading"] == reading and r["posture"] == posture and r["bodies"] == "main" and r["asked"] == "as many as fit"]
    return max(q, key=lambda r: r["placed_median"])

def capacity(name):
    LAB = {"plan_1774": "Plan of 1774, 101 m²", "scan_width": "Scan width, 117 m²", "longer_room": "Larger room 25 m long, 145 m²", "largest": "Largest reading, 231 m²"}
    P = [("stand", "Standing"), ("sit", "Sitting"), ("lie_side", "Lying on the side"), ("lie_back", "Lying on the back")]
    top = 2600; x0 = 150; k = 540 / top; y = 40; o = []
    for v in (0, 500, 1000, 1500, 2000, 2500):
        o.append(f'<line x1="{x0+v*k:.1f}" x2="{x0+v*k:.1f}" y1="26" y2="452" stroke="{"#555" if v == 1000 else "#e4e1d9"}" {"stroke-dasharray=" + chr(34) + "4 3" + chr(34) if v == 1000 else ""}/><text x="{x0+v*k:.1f}" y="18" text-anchor="middle" fill="{SOFT}">{v:,}</text>')
    for r, lab in LAB.items():
        o.append(f'<rect x="10" y="{y-8}" width="330" height="18" fill="#fff"/><text x="12" y="{y+5}" font-weight="bold">{lab}</text>'); y += 14
        for p, pl in P:
            q = best(r, p); w = q["placed_median"] * k
            o.append(f'<text x="{x0-8}" y="{y+13}" text-anchor="end" fill="{SOFT}">{pl}</text><path d="M{x0} {y+2}h{w-3:.1f}q3 0 3 3v8q0 3 -3 3h-{w-3:.1f}z" fill="{WALL}"/>'
                     f'<rect x="{x0+w+3:.1f}" y="{y+1}" width="38" height="16" fill="#fff"/><text x="{x0+w+6:.1f}" y="{y+14}">{q["placed_median"]:,}</text>'); y += 20
        y += 14
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 460" {F} font-size="13" fill="{INK}"><title>Largest number of people placed without overlap, by posture and reading of the rooms</title><rect width="760" height="460" fill="#fff"/>' + "\n".join(o) + "</svg>")

def brookes(name):
    """Space per person drawn to one scale. Every shape is 1 ft 4 in (0.41 m) wide, the width the ship's plan allows, except the boy's."""
    ft = .3048; W = 16 / 12 * ft; k = 118.0
    out = dict(source="Stowage of the British slave ship Brookes, transcript, National Archives (USA)", brookes=[], elmina=[])
    o = []; base = 262; x = 20
    def person(cx, foot, length, col):
        # plain lying figure, head at the top
        u = (length * k - 12) / 178
        t = foot - 6 - 178 * u
        return (f'<g transform="translate({cx:.1f} {t:.1f}) scale({u:.3f})" fill="{col}"><circle cx="0" cy="11" r="10"/><rect x="-18" y="25" width="36" height="66" rx="11"/>'
                f'<rect x="-14" y="82" width="12.5" height="94" rx="6"/><rect x="2" y="82" width="12.5" height="94" rx="6"/></g>')
    o.append(f'<text x="{x}" y="22" font-weight="bold">Plan of the slave ship Brookes: space allowed to lie down</text>')
    for lab, L, w in (("Man", 6 * ft, W), ("Woman", 70 / 12 * ft, W), ("Boy", 5 * ft, 14 / 12 * ft)):
        o.append(f'<rect x="{x}" y="{base-L*k:.1f}" width="{w*k:.1f}" height="{L*k:.1f}" fill="#efe7e3" stroke="{WALL}" stroke-width="1.5"/>' + person(x + w * k / 2, base, L, "#a98f88") +
                 f'<text x="{x+w*k/2:.0f}" y="{base+18}" text-anchor="middle">{lab}</text><text x="{x+w*k/2:.0f}" y="{base+35}" text-anchor="middle" fill="{SOFT}">{L*w:.2f} m²</text>')
        out["brookes"].append(dict(person=lab, length_m=round(L, 3), width_m=round(w, 3), area_m2=round(L * w, 3))); x += 84
    y = 338
    o.append(f'<text x="20" y="{y-12}" font-weight="bold">Elmina: floor for each person, drawn at the same width as a man’s space on the ship</text>')
    x = 20
    for lab, A in (("Plan of 1774, 101 m²", 18.4 * 4.3 + 11.1 * 2.0), ("Largest reading, 231 m²", 45 * 4.3 + 11.1 * 3.4)):
        o.append(f'<text x="{x}" y="{y+8}">{lab}</text>'); bb = y + 24 + 6 * ft * k
        for n in (300, 400, 500, 1000):
            a = A / n; L = a / W
            o.append(f'<rect x="{x}" y="{bb-6*ft*k:.1f}" width="{W*k:.1f}" height="{6*ft*k:.1f}" fill="none" stroke="#9a9488" stroke-dasharray="3 3"/>'
                     f'<rect x="{x}" y="{bb-L*k:.1f}" width="{W*k:.1f}" height="{L*k:.1f}" fill="{WALL}"/>'
                     f'<text x="{x+W*k/2:.0f}" y="{bb+18:.0f}" text-anchor="middle">{n:,}</text><text x="{x+W*k/2:.0f}" y="{bb+35:.0f}" text-anchor="middle" fill="{SOFT}">{a:.2f} m²</text>')
            out["elmina"].append(dict(reading=lab, people=n, area_m2=round(a, 3), length_at_that_width_m=round(L, 3))); x += 84
        x += 26
    o.append(f'<text x="20" y="{bb+60:.0f}" fill="{SOFT}">Dashed outline: a man’s space on the ship. Numbers below the shapes are people held in the two rooms.</text>')
    o.append(f'<path d="M560 {base-8}v8m0-4h{k:.0f}m0-4v8" stroke="{INK}" fill="none"/><text x="{560+k+8:.0f}" y="{base}">1 metre</text>')
    H = int(bb + 74)
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 {H}" {F} font-size="13" fill="{INK}"><title>Space per person on the plan of the Brookes and in the rooms at Elmina, to one scale</title><rect width="740" height="{H}" fill="#fff"/>' + "\n".join(o) + "</svg>")
    json.dump(out, open("brookes.json", "w"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    brookes("figure-brookes.svg")
    rooms("plan_1774", [300, 400, 500, 1000], "figure-rooms-by-number.svg")
    capacity("figure-capacity.svg")
