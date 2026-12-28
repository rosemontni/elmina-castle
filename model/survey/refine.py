"""Split the offsets from residual.py into small camera corrections and part shifts (owner: Claude).
  blender -b --factory-startup -P model/survey/refine.py -- residual.json [--write]
A robust joint fit: every part may move a little in 3D, every camera may turn and move a little.
--write stores the corrected cameras in cameras.json."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from layout import ATTACHED, group
HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:]
rows = [r for r in json.load(open(args[0])) if r[3] is not None]
CAM = json.load(open(os.path.join(HERE, 'cameras.json')))
views = sorted({r[0] for r in rows})
key = group
# the patch belongs to the smallest named part under it; joinery follows its wall in the build
parts = sorted({key(n) for r in rows for n in r[6]})
cnt = {p: sum(p in map(key, r[6]) for r in rows) for p in parts}
own = [min(map(key, r[6]), key=lambda n: cnt[n]) for r in rows]
use = sorted(set(own))
V, P = {v: i for i, v in enumerate(views)}, {p: i for i, p in enumerate(use)}
nv, npn = len(views) * 6, len(use) * 3
A, b, sig = [], [], []
for r, o in zip(rows, own):
    c = CAM[r[0]]
    R, C = np.array(c['R']), np.array(c['C'])
    X = R @ (np.array(r[7]) - C)
    f = c['f']
    Jp = np.array([[f / X[2], 0, -f * X[0] / X[2] ** 2], [0, f / X[2], -f * X[1] / X[2] ** 2]])
    J = np.zeros((2, nv + npn))
    i = V[r[0]] * 6
    # camera turn w (camera frame): X' = X + w x X ; camera move t: X' = X - R t
    J[:, i:i + 3] = Jp @ -np.array([[0, -X[2], X[1]], [X[2], 0, -X[0]], [-X[1], X[0], 0]])
    J[:, i + 3:i + 6] = -Jp @ R
    k = nv + P[o] * 3
    J[:, k:k + 3] = Jp @ R
    d = np.array(r[3:5])
    for n in ([r[9]] if r[9] else [[1, 0], [0, 1]]):
        A.append(np.array(n) @ J)
        b.append(np.array(n) @ d)
A, b = np.array(A), np.array(b)
prior = np.concatenate([np.tile([1 / .004] * 3 + [1 / .04] * 3, len(views)), np.concatenate([np.full(3, 1e4 if p == 'body' else 1 / .05) for p in use])]) * 3
w = np.ones(len(b))
for _ in range(25):
    M = A * w[:, None]
    x = np.linalg.solve(M.T @ A + np.diag(prior), M.T @ b)
    e = b - A @ x
    w = 1 / (1 + (e / 2.5) ** 2) ** 1.5
print(f'offset px: median {np.median(abs(b)):.2f} -> {np.median(abs(e)):.2f}, p90 {np.percentile(abs(b), 90):.1f} -> {np.percentile(abs(e), 90):.1f}')
for v in views:
    print(v, 'turn mrad', np.round(x[V[v] * 6:V[v] * 6 + 3] * 1000, 1), 'move', np.round(x[V[v] * 6 + 3:V[v] * 6 + 6], 3))
for p in sorted(use, key=lambda p: -np.linalg.norm(x[nv + P[p] * 3:nv + P[p] * 3 + 3])):
    q = x[nv + P[p] * 3:nv + P[p] * 3 + 3]
    m = np.array([o == p for r, o in zip(rows, own) for _ in ([0] if r[9] else [0, 1])])
    vs = sorted({r[0] for r, o in zip(rows, own) if o == p})
    if True:
        print(f'{p:26s} shift {np.round(q, 3)}  n={m.sum():3d} left {np.median(abs(e[m])):.1f}px  views {" ".join(vs)}')
if '--write' in args:
    for v in views:
        c = CAM[v]
        a = x[V[v] * 6:V[v] * 6 + 3]
        th = np.linalg.norm(a) + 1e-12
        K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]) / th
        c['R'] = ((np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K) @ np.array(c['R'])).tolist()
        c['C'] = (np.array(c['C']) + x[V[v] * 6 + 3:V[v] * 6 + 6]).tolist()
    json.dump(CAM, open(os.path.join(HERE, 'cameras.json'), 'w'), indent=1)
    f = os.path.join(HERE, 'shifts.json')
    S = json.load(open(f)) if os.path.exists(f) else {}
    for p in use:
        q = x[nv + P[p] * 3:nv + P[p] * 3 + 3]
        if p != 'body' and p not in ATTACHED and len({r[0] for r, o in zip(rows, own) if o == p}) >= 2 and own.count(p) >= 15:  # one photo alone cannot fix a depth
            S[p] = np.round(np.array(S.get(p, [0, 0, 0])) + q, 4).tolist()
    json.dump(S, open(f, 'w'), indent=1)
    print('cameras.json and shifts.json updated')
