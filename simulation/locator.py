"""Ground plan of the castle with the two places of confinement, from coordinates in metres measured on the plan of 1774 (elmina/plan.py).
Puts it above the outlines in figure-3-rooms.svg. Usage: python locator.py old.svg new.svg"""
import re, sys
S = .0995; t = lambda u, v: ((v - 320) * S, (u - 325) * S)
ROOMS = [(283,318,357,427),(283,318,433,648),(283,318,666,768),(283,318,791,840),(281,333,852,902),(338,363,852,902),(368,410,852,902),(414,533,852,902),(541,592,852,902),
 (554,605,216,266),(556,595,730,771),(557,594,778,824),(283,322,78,312),(321,443,78,132),(451,523,90,237),(451,521,246,266),(331,416,274,312),(421,437,274,312),(442,521,274,312)]
k = 8.6; X0 = 27; top = 30; Y = lambda y: top + (28.6 - y) * k; X = lambda x: 30 + (x + X0) * k
o = []; INK, SOFT, RED = "#222", "#5a5648", "#7a1f1f"
def rect(x0, x1, y0, y1, fill="none", st="#a39d8e", w=1, extra=""): o.append(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*k:.1f}" height="{(y1-y0)*k:.1f}" fill="{fill}" stroke="{st}" stroke-width="{w}" {extra}/>')
def text(x, y, s, a="middle", c=SOFT, e=""): o.append(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{a}" fill="{c}" {e}>{s}</text>')
for q in ROOMS:
    (x0, y0), (x1, y1) = t(q[0], q[2]), t(q[1], q[3]); rect(x0, x1, y0, y1, "#f6f4ee")
rect(32.7, 52.3, 6.2, 13.7, "#f6f4ee")                                                  # building in the court
end = 40.2; y0 = 22.7
rect(end - 45.7, end - 25.6, y0, y0 + 4.9, "#f1efe9", RED, 1.3, 'stroke-dasharray="4 3"'); rect(end - 25.6, end - 19.2, y0, y0 + 4.7, "#e3d5cb", RED, 1.3); rect(end - 19.2, end, y0, y0 + 4.6, "#cfb0a8", RED, 1.6)
(wx0, wy0), (wx1, wy1) = t(331, 246), t(443, 266); rect(wx0, wx1, wy0, wy1, "#cfb0a8", RED, 1.6)
for x, f in ((32.6, 28.0), (32.6, 37.2), (20.2, 15.0)): rect(min(x, f), max(x, f), 20.7, 22.2, "#ddd8cb", "#8a8574")   # court stairs
text(X(32.6), Y(20.7) + 15, "stair 30"); text(X(17.6), Y(20.7) + 15, "stair 32")
text(X(end - 9.6), Y(25), "beneath 31", c=INK, e='dominant-baseline="middle"'); text(X(end - 35), Y(25), "beneath 33", c=INK, e='dominant-baseline="middle"')
text(X(end - 22.8), Y(28.6) - 8, "Larger room (31 and 33)", c=RED, e='font-weight="bold"'); text(X(23), Y(14.5), "Great Court"); text(X(42.5), Y(9.6), "building in the court")
text(X(2.2), Y(9.6), "Women’s room (53)", "start", RED, 'font-weight="bold"'); o.append(f'<path d="M{X(1.6):.1f} {Y(9.6)-4:.1f}L{X((wx0+wx1)/2):.1f} {Y(8.6):.1f}" stroke="{RED}" fill="none"/>')
text(X(-14.5), Y(5.5), "small", c=SOFT); text(X(-14.5), Y(5.5) + 15, "inner court"); text(X(7), Y(-4.3) + 18, "entrance"); text(X(58.5), Y(-4.3) + 18, "sea side", "end")
o.append(f'<path d="M{X(-24)} {Y(-4.3)+14:.0f}v8m0-4h{10*k}m0-4v8" stroke="{INK}" fill="none"/>'); text(X(-14) + 8, Y(-4.3) + 23, "10 metres", "start", INK)
H = int(Y(-4.3) + 44)
s = open(sys.argv[1]).read(); vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', s); w, h = map(int, vb.groups()); W = 780
body = s[s.index(">") + 1:s.rindex("</svg>")]; head = s[:s.index(">") + 1].replace(vb.group(0), f'viewBox="0 0 {W} {H+h}"'); head = re.sub(r' (width|height)="\d+"', '', head)
open(sys.argv[2], "w").write(head + f'<rect width="{W}" height="{H+h}" fill="#fff"/>' + "\n".join(o) + f'<g transform="translate(20 {H})">' + body + "</g></svg>")
