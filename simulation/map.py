"""Simple map for section 3.1: the castle, some other posts and the trading routes. Coastline: Natural Earth (public domain), from the npm package world-atlas.
Usage: python map.py world-atlas-folder out.svg"""
import json, sys
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
A, OUT = sys.argv[1:3]
def land(res):
    d = json.load(open(f"{A}/land-{res}.json")); (sx, sy), (tx, ty) = d["transform"]["scale"], d["transform"]["translate"]; arcs = []
    for a in d["arcs"]:
        x = y = 0; p = []
        for dx, dy in a: x += dx; y += dy; p.append((x * sx + tx, y * sy + ty))
        arcs.append(p)
    def ring(r):
        q = []
        for i in r: s = arcs[i] if i >= 0 else arcs[~i][::-1]; q += s if not q else s[1:]
        return q
    ps = []
    for g in d["objects"]["land"]["geometries"]:
        for poly in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
            r = ring(poly[0])
            if len(r) > 3 and (max(c[0] for c in r) - min(c[0] for c in r) < 300 or max(c[1] for c in r) > 50): ps.append(Polygon(r, [ring(h) for h in poly[1:] if len(ring(h)) > 3]).buffer(0))
    return ps
INK, SOFT, RED, LAND, SEA = "#222", "#5a5648", "#7a1f1f", "#e9e4d8", "#f7f9fa"
o = []; W = 780
def text(x, y, s, a="start", c=INK, e=""): o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" fill="{c}" {e}>{s}</text>')
def panel(polys, w, s, n, e, k, x0, y0, tol, minarea):
    P = lambda lon, lat: (x0 + (lon - w) * k, y0 + (n - lat) * k); b = box(w, s, e, n)
    o.append(f'<rect x="{x0}" y="{y0}" width="{(e-w)*k:.1f}" height="{(n-s)*k:.1f}" fill="{SEA}" stroke="#a39d8e"/>')
    g = unary_union([p.intersection(b) for p in polys if p.intersects(b)]).simplify(tol)
    for q in getattr(g, "geoms", [g]):
        if q.geom_type != "Polygon" or q.area < minarea: continue
        o.append('<path d="' + "".join("M" + "L".join("%.1f %.1f" % P(*c) for c in r.coords) + "Z" for r in [q.exterior, *q.interiors]) + f'" fill="{LAND}" stroke="#b9b1a0" stroke-width=".8" fill-rule="evenodd"/>')
    return P
def dot(p, r=3.4, f=INK): o.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{f}" stroke="#fff" stroke-width="1"/>')
def curve(p, c1, c2, q, col, dash="", m="r"): o.append(f'<path d="M{p[0]:.1f} {p[1]:.1f}C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {q[0]:.1f} {q[1]:.1f}" fill="none" stroke="{col}" stroke-width="2" {dash} marker-end="url(#{m})"/>')
# Atlantic
P = panel(land("110m"), -80, -16, 54, 20, 7.8, 0, 26, .5, 3)
el, nl, su, cu, br, wh, st = P(-1.35, 5.0), P(3.6, 51.6), P(-55.2, 6.2), P(-69, 12.4), P(-38, -13), P(2.1, 6.2), P(6.6, .3)
text(0, 16, "The trading routes, drawn in simplified form", e='font-weight="bold"')
D = 'stroke-dasharray="7 4"'
curve(P(1.5, 51), P(-20, 44), P(-42, 10), P(-2.6, 4.0), SOFT, D, "s")
curve(P(-2.2, 2.9), P(-14, -3), P(-38, 2), P(-53.6, 6.9), RED); curve(P(-2.6, 3.4), P(-18, 1), P(-45, 13), P(-67, 12.9), RED)
curve(P(-3, 2), P(-12, -8), P(-22, -14), P(-36.4, -13.2), RED)
for p, c in ((el, RED), (nl, INK), (su, INK), (cu, INK), (br, INK)): dot(p, 5 if p is el else 3.4, c)
text(nl[0] + 8, nl[1] + 13, "Dutch ports"); text(el[0] + 4, el[1] - 11, "Elmina", c=RED, e='font-weight="bold"')
text(su[0] - 6, su[1] + 17, "Suriname", "middle"); text(cu[0], cu[1] - 9, "Curaçao", "middle"); text(br[0] - 9, br[1] - 2, "Brazil", "end")
text(*P(8, 20), "AFRICA", "middle", SOFT); text(*P(-58, -4), "SOUTH AMERICA", "middle", SOFT); text(*P(-32, 32), "Atlantic Ocean", "middle", "#6b7f8a", 'font-style="italic"')
x, y = P(-79, -5.6)
for i, (c, d, m, s) in enumerate(((SOFT, D, "s", "Goods from Dutch ports"), (RED, "", "r", "Captives taken from Elmina"))):
    o.append(f'<path d="M{x:.0f} {y+44+i*19:.0f}h30" stroke="{c}" stroke-width="2" {d} marker-end="url(#{m})"/>'); text(x + 42, y + 48 + i * 19, s)
# Coast
y1 = 26 + 70 * 7.8 + 46; k = 780 / 6.6
Q = panel(land("10m"), -3.6, 4.35, 6.85, 3.0, k, 0, y1, .012, .02)
text(0, y1 - 10, "The Gold Coast and the Slave Coast", e='font-weight="bold"')
posts = [("Axim", -2.24, 4.87, 0, -12, "middle"), ("Butri", -1.93, 4.82, 0, 19, "middle"), ("Shama", -1.63, 5.02, -4, -12, "middle"), ("Kormantin", -1.09, 5.19, 2, 20, "start"), ("Apam", -.73, 5.28, 0, -12, "middle"), ("Accra", -.2, 5.53, 0, -12, "middle"), ("Ouidah", 2.09, 6.32, 0, -12, "middle")]
hub = Q(-1.35, 4.99)
def coast(a, b, c): curve(a, c, c, b, SOFT, 'stroke-dasharray="2 4"', "s")
coast(Q(-2.15, 4.75), Q(-1.47, 4.92), Q(-1.8, 4.5)); coast(Q(-.3, 5.4), Q(-1.22, 4.97), Q(-.7, 4.85))
curve(Q(-1.25, 4.9), Q(-.6, 4.4), Q(1.2, 5.0), Q(1.98, 6.18), RED)
for n, lo, la, dx, dy, a in posts: p = Q(lo, la); dot(p); text(p[0] + dx, p[1] + dy, n, a)
p = Q(-1.35, 5.08); dot(p, 6, RED); o.append(f'<path d="M{p[0]:.1f} {p[1]-8:.1f}v-42" stroke="{RED}"/>'); text(p[0] + 6, p[1] - 55, "Elmina", "end", RED, 'font-weight="bold"')
p = Q(-1.24, 5.11); o.append(f'<rect x="{p[0]-1:.1f}" y="{p[1]-4:.1f}" width="7" height="7" fill="#fff" stroke="{INK}" stroke-width="1.5"/>'); o.append(f'<path d="M{p[0]+3:.1f} {p[1]-6:.1f}v-78" stroke="{SOFT}"/>'); text(p[0] - 2, p[1] - 88, "Cape Coast Castle (British)")
text(*Q(-2.2, 6.3), "GOLD COAST", "middle", SOFT); text(*Q(1.5, 6.62), "SLAVE COAST", "middle", SOFT); text(*Q(1.2, 4.75), "Gulf of Guinea", "middle", "#6b7f8a", 'font-style="italic"')
x, y = Q(-3.5, 4.35); o.append(f'<path d="M{Q(1.4,4.4)[0]:.0f} {y-16:.0f}v8m0-4h{k*100/110.8:.1f}m0-4v8" stroke="{INK}" fill="none"/>'); text(Q(1.4,4.4)[0] + k * .9 + 9, y - 8, "100 km")
yb = y1 + 2.5 * k + 24
o.append(f'<path d="M4 {yb-4:.0f}h30" stroke="{SOFT}" stroke-width="2" stroke-dasharray="2 4" marker-end="url(#s)"/>'); text(44, yb, "Captives brought to Elmina from other posts")
o.append(f'<path d="M440 {yb-4:.0f}h30" stroke="{RED}" stroke-width="2" marker-end="url(#r)"/>'); text(480, yb, "Ships sailing on to complete their load")
H = int(yb + 12)
mk = lambda i, c: f'<marker id="{i}" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L8 4L0 8Z" fill="{c}"/></marker>'
open(OUT, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, Liberation Sans, sans-serif" font-size="16"><defs>{mk("r",RED)}{mk("s",SOFT)}</defs><rect width="{W}" height="{H}" fill="#fff"/>' + "\n".join(o) + "</svg>")
