"""Figure 7 of the paper from threshold.json: figure-threshold.svg"""
import json
T = json.load(open("threshold.json"))["seats"]; g = {(x["length"], x["width"], x["sex"], x["gap_m"], x["bodies"]): x["median"] for x in T}
Ls = [25.6, 30.0, 34.0, 38.0, 42.0, 45.7]; WM = [4.4, 4.9]; WF = [2.0, 3.4]; B = ["adults", "small", "children", "broad"]
A, C, INK, SOFT = "#a8442f", "#1f78b0", "#1a1a1a", "#555"
full = lambda L, wm, wf, gap, b: g[L, wm, "M", gap, b] + g[11.1, wf, "F", gap, b]
share = lambda L, wm, wf, gap, b: min(g[L, wm, "M", gap, b] / .7, g[11.1, wf, "F", gap, b] / .3)
PW, PH, X0, Y0, STEP = 208, 300, 52, 74, 238
o = []
for i, (gap, name) in enumerate(((0.0, "Bodies touching"), (.02, "2 cm apart"), (.05, "5 cm apart"))):
    x0 = X0 + i * STEP; X = lambda L: x0 + (L - 25) / 21.2 * PW; Y = lambda n: Y0 + PH - n / 1600 * PH
    o.append(f'<text x="{x0}" y="{Y0-12}" font-weight="bold">{name}</text>')
    for n in range(0, 1601, 400):
        o.append(f'<path d="M{x0} {Y(n):.1f}h{PW}" stroke="#e4e1da"/>')
        if i == 0: o.append(f'<text x="{x0-7}" y="{Y(n)+4:.1f}" text-anchor="end" fill="{SOFT}">{n:,}</text>')
    for f, c in ((full, A), (share, C)):
        v = [[f(L, wm, wf, gap, b) for wm in WM for wf in WF for b in B] for L in Ls]
        up = [f"{X(L):.1f},{Y(max(q)):.1f}" for L, q in zip(Ls, v)]; dn = [f"{X(L):.1f},{Y(min(q)):.1f}" for L, q in zip(Ls, v)]
        o.append(f'<path d="M{" ".join(up + dn[::-1])}z" fill="{c}" fill-opacity=".2"/><polyline points="{" ".join(f"{X(L):.1f},{Y(f(L, 4.9, 2.0, gap, "adults")):.1f}" for L in Ls)}" fill="none" stroke="{c}" stroke-width="2"/>')
    o.append(f'<path d="M{x0} {Y(1000):.1f}h{PW}" stroke="{INK}" stroke-dasharray="5 4"/>')
    if i == 2: o.append(f'<text x="{x0+4}" y="{Y(1000)-6:.1f}">1,000 people</text>')
    for m in (25, 30, 35, 40, 45): o.append(f'<path d="M{X(m):.1f} {Y0+PH}v4" stroke="{SOFT}"/><text x="{X(m):.1f}" y="{Y0+PH+18}" text-anchor="middle" fill="{SOFT}">{m}</text>')
o.append(f'<text x="{X0+STEP+PW/2:.0f}" y="{Y0+PH+40}" text-anchor="middle">Length of the larger room, in metres</text>')
for x, c, t in ((X0, A, "Both rooms filled as the space allows"), (X0 + 330, C, "30 percent women and girls, all in the women’s room")):
    o.append(f'<rect x="{x}" y="12" width="24" height="14" fill="{c}" fill-opacity=".2"/><path d="M{x} 19h24" stroke="{c}" stroke-width="2"/><text x="{x+31}" y="24">{t}</text>')
H = Y0 + PH + 52
open("figure-threshold.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 750 {H}" font-family="Liberation Sans, Arial, sans-serif" font-size="13" fill="{INK}"><title>People who can all sit between each other’s legs, by length of the larger room, gap, body size and share of women</title><rect width="750" height="{H}" fill="#fff"/>' + "\n".join(o) + "</svg>")
mx = max(share(L, a, w, gp, b) for L in Ls for a in WM for w in WF for gp in (0, .02, .05) for b in B); print("most with 30 percent:", mx)
for gp in (0, .02, .05):
    for wf in WF:
        for b in B:
            v = [full(L, 4.9, wf, gp, b) for L in Ls]; c = next((Ls[k-1] + (1000 - v[k-1]) / (v[k] - v[k-1]) * (Ls[k] - Ls[k-1]) for k in range(1, 6) if v[k-1] < 1000 <= v[k]), "from the first" if v[0] >= 1000 else None); print(gp, wf, b, c if c is None or isinstance(c, str) else round(c, 1))
