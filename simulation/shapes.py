"""Draws the four outlines that are packed, for an average man and woman: figure-postures.svg"""
import json, math, numpy as np
import simulate as s
F = 'font-family="Liberation Sans, Arial, sans-serif"'
BODY = {"stand": "#4a4a48", "sit": "#b3a383", "lie_side": "#6d7f86", "lie_back": "#9fb0b3"}
HEADC = {"stand": "#8b8b87", "sit": "#8a7a5c", "lie_side": "#48565c", "lie_back": "#718184"}

A, D, K, H = .463, .236, .537, 1.633      # average man: shoulder breadth, chest depth, buttock to knee, height (m)
SIZE = {"stand": (A, D), "sit": (A, K), "lie_side": (D, H), "lie_back": (A, H)}

def figure(posture):
    """A plain body drawn inside the packed outline: (body, head) as closed polygons in shares of the floor size."""
    from shapely.geometry import Polygon, LineString, Point
    from shapely.ops import unary_union
    from shapely.affinity import scale
    a, b = SIZE[posture]
    def limb(pts, r0, r1=None):
        """A limb of round section that narrows from r0 to r1."""
        r1 = r0 if r1 is None else r1; q = []; n = 14; L = LineString(pts)
        for t in range(n + 1): q.append(L.interpolate(t / n, normalized=True).buffer(r0 + (r1 - r0) * t / n))
        return unary_union([unary_union([q[t], q[t + 1]]).convex_hull for t in range(n)])
    def egg(x, y, rx, ry): return scale(Point(x, y).buffer(1, 32), rx, ry)
    two = lambda f: unary_union([f(1), f(-1)])
    if posture == "stand":
        body = unary_union([egg(0, 0, .165, .108), two(lambda e: limb([(e*.10, -.02), (e*.172, 0)], .085, .056)), two(lambda e: limb([(e*.18, 0), (e*.175, .045)], .045, .036))])
        head = egg(0, .012, .076, .094)
    elif posture == "sit":
        y = -.15
        body = unary_union([egg(0, y, .165, .108), two(lambda e: limb([(e*.10, y), (e*.172, y)], .085, .056)),
                            two(lambda e: limb([(e*.085, y), (e*.095, .195)], .078, .062)), two(lambda e: limb([(e*.18, y), (e*.15, .10)], .044, .03))])
        head = egg(0, y + .012, .076, .094)
    elif posture == "lie_back":
        body = unary_union([limb([(0, .65), (0, .55)], .05), Polygon([(-.06, .60), (.06, .60), (.17, .555), (.16, .40), (.135, .20), (.16, .02), (.15, -.06), (-.15, -.06), (-.16, .02), (-.135, .20), (-.16, .40), (-.17, .555)]).buffer(.012),
                            two(lambda e: limb([(e*.175, .515), (e*.196, .24)], .047, .036)), two(lambda e: limb([(e*.196, .24), (e*.187, .03)], .036, .026)), two(lambda e: limb([(e*.187, .03), (e*.18, -.02)], .028, .02)),
                            two(lambda e: limb([(e*.092, .0), (e*.088, -.36)], .083, .056)), two(lambda e: limb([(e*.088, -.36), (e*.072, -.72)], .058, .036)), two(lambda e: limb([(e*.072, -.74), (e*.082, -.785)], .034, .028))])
        head = egg(0, .712, .074, .102)
    else:
        body = unary_union([limb([(-.012, .65), (-.012, .55)], .05), limb([(-.005, .50), (0, .30)], .105, .09), limb([(0, .30), (-.02, .04)], .09, .098),
                            limb([(-.02, .02), (.01, -.36)], .092, .058), limb([(.01, -.36), (-.022, -.72)], .058, .034),
                            limb([(-.022, -.765), (.085, -.785)], .032, .018)])
        head = unary_union([egg(0, .712, .088, .102), limb([(.07, .705), (.094, .695)], .014, .006)])
    pack = unary_union([Polygon(q) for q in s.outline(posture)])
    pack = scale(pack, a, b, origin=(0, 0)).buffer(-.001)
    out = []
    for g in (body.buffer(.012).buffer(-.012), head):
        g = g.intersection(pack)
        if g.geom_type != "Polygon": g = max(g.geoms, key=lambda q: q.area)
        q = np.array(g.simplify(.0012).exterior.coords)[:-1]
        out.append(q / [a, b])
    return out

def shape(posture, x, y, turn, a, b, k, stroke=.5):
    """One person as svg; x, y in pixels, turn in radians counterclockwise."""
    body, head = SH[posture]; c, n = math.cos(turn), math.sin(turn); o = ""
    for q, col in ((body, BODY[posture]), (head, HEADC[posture])):
        u, v = q[:, 0] * a * k, q[:, 1] * b * k
        o += f'<path d="M' + "L".join(f"{x+i*c-j*n:.1f} {y-(i*n+j*c):.1f}" for i, j in zip(u, v)) + f'Z" fill="{col}"/>'
    return o

SH = {p: figure(p) for p in s.POSTURES}

def defs():
    """The four bodies as svg symbols of unit size, to be placed with translate, rotate and scale."""
    o = "<defs>"
    for p, (body, head) in SH.items():
        o += f'<g id="{p}">' + "".join('<path d="M' + "L".join(f"{u:.3f} {-v:.3f}" for u, v in q[::2 if len(q) > 60 else 1]) + f'Z" fill="{c}"/>' for q, c in ((body, BODY[p]), (head, HEADC[p]))) + "</g>"
    return o + "</defs>"

def use(posture, x, y, turn, a, b, k):
    return f'<use href="#{posture}" transform="translate({x:.1f} {y:.1f}) rotate({-math.degrees(turn) % 360:.0f}) scale({a*k:.2f} {b*k:.2f})"/>'

def packed(posture, x, y, a, b, k):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    q = np.array(unary_union([Polygon(q) for q in s.outline(posture)]).exterior.coords)[:-1]
    return '<path d="M' + "L".join(f"{x+i*a*k:.1f} {y-j*b*k:.1f}" for i, j in q) + 'Z" fill="#f1efe9" stroke="#9a9488" stroke-width=".8"/>'

def postures(name):
    k = 120; o = []; x = 30
    NAMES = {"stand": "Standing", "sit": "Sitting, knees drawn up", "lie_side": "Lying on the side", "lie_back": "Lying flat on the back"}
    M = {}
    for sex in "MF":
        h = s.STATURE[sex]; r = (s.SHOULDER_ACCRA[sex] + s.SHOULDER_NIGERIA[sex]) / 2; M[sex] = np.array([[h, h * r, h * r * s.DEPTH, h * s.KNEE[sex]]])
    X = {"stand": 95, "sit": 265, "lie_side": 435, "lie_back": 600}
    for p in s.POSTURES:
        a, b = (float(q[0]) for q in s.footprint(M["M"], p))
        o.append(packed(p, X[p], 130, a, b, k) + shape(p, X[p], 130, 0, a, b, k) +
                 f'<text x="{X[p]}" y="252" text-anchor="middle">{NAMES[p]}</text><text x="{X[p]}" y="270" text-anchor="middle" fill="#555">{a*100:.0f} × {b*100:.0f} cm</text>')
    # three people of mean size in a file, each between the legs of the person behind
    from nested import shape as low_high
    m = [M["M"][0][[0, 1, 2, 3]]] * 3; step = max(m[0][2] + .03, m[0][3] - m[0][2]) + .02; X0, Y0 = 775, 190
    for i in range(3):
        low, high = low_high(m[i], m[i + 1] if i < 2 else None, step, .02, "under")
        for g, c, op in ((low, "#e3dccb", 1), (high, "#b3a383", .9)):
            o.append('<path d="M' + "L".join(f"{X0+u*k:.1f} {Y0-(v+i*step)*k:.1f}" for u, v in list(g.exterior.coords)[:-1]) + f'Z" fill="{c}" fill-opacity="{op}" stroke="#8a7a5c" stroke-width=".8"/>')
    for i, q in enumerate(("Three people sitting", "between each other’s legs", f"one person every {step*100:.0f} cm")):
        o.append(f'<text x="{X0}" y="{234+18*i}" text-anchor="middle"{" fill=" + chr(34) + "#555" + chr(34) if i == 2 else ""}>{q}</text>')
    o.append(f'<path d="M20 292v8m0-4h{k}m0-4v8" stroke="#1a1a1a" fill="none"/><text x="{28+k}" y="300">1 metre</text>')
    open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 870 312" {F} font-size="13" fill="#1a1a1a"><title>Outlines of an average man from above, in the four postures</title><rect width="870" height="312" fill="#fff"/>' + "\n".join(o) + "</svg>")

if __name__ == "__main__": postures("figure-postures.svg")
