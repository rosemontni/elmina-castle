"""Land and water round the castle (owner: Claude). Metres in the frame of plan.py; sea level is SEA.
  shore, river, lagoon   E, map of 1799 (4.VEL 781) laid on the castle; likely error 17 to 60 m, least by the castle. Not a line of 1774
  hill and town ground   M, radar heights of 2000 on a 30 m grid (surface, so with buildings and trees), likely error 5 m
  ground at the walls    R, from views and sections, as in plan.py; beaches, rocks and water depth I
terrain.json holds the lines and heights with their sources.
"""
import json
import os

import numpy as np

SEA = -7.4                                                          # below the floor of the Great Court: R, likely error 1.5 m
_T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'terrain.json'), encoding='utf8'))
LINES = {l['id']: [tuple(p) for p in l['points']] for l in _T['lines']}
_H = _T['heights']
_Z = np.array(_H['rows'])
BARE = .85                                                          # share of the radar height that is ground and not roofs or trees: I


def _shores():
    """Two pieces of land, each as (points, number of points that lie on real water)."""
    sea, castle = LINES['shore_town_to_seaward_rocks'], LINES['river_castle_bank']
    south = LINES['mouth_south'][1:-1][::-1] + castle + LINES['lagoon_opposite_margin_partial'][::-1]
    here = sea + south
    hill = LINES['lagoon_west_margin_partial'][::-1] + LINES['river_hill_bank'][::-1] + LINES['mouth_north'] + LINES['opposite_bay_shore']
    return ((here, [(-3000, -520), (-3000, -4000), (34, -4000)]), (hill, [(-1500, 700), (-3000, 900), (-3000, -420)]))


def _rounded(p, times=3):
    """Corners of the traced lines cut off; the map gives no more than their general course."""
    for _ in range(times):
        p = [p[0]] + [(a[0] * s + b[0] * (1 - s), a[1] * s + b[1] * (1 - s)) for a, b in zip(p, p[1:]) for s in (.75, .25)] + [p[-1]]
    return p


_LAND = []
for _pts, _close in _shores():
    _pts = _rounded(_pts)
    _ring = np.array(_pts + _close, float)
    _LAND.append((_ring, np.roll(_ring, -1, 0), len(_pts) - 1, len(_ring)))


def inland(x, y):
    """Distance to the water's edge: positive on land, negative on water."""
    best = -1e9
    for a, b, wet, n in _LAND:
        cross = (a[:, 1] > y) != (b[:, 1] > y)
        inside = np.count_nonzero(cross & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / np.where(cross, b[:, 1] - a[:, 1], 1) + a[:, 0])) % 2
        p, q = a[:wet], b[:wet]
        d = q - p
        t = np.clip(((x - p[:, 0]) * d[:, 0] + (y - p[:, 1]) * d[:, 1]) / (d ** 2).sum(1), 0, 1)
        r = float(np.sqrt(((p + d * t[:, None] - (x, y)) ** 2).sum(1).min()))
        best = max(best, r if inside else -r)
    return best


def radar(x, y):
    """Height above the sea on the 30 m grid, between its points by a smooth surface."""
    h, w = _Z.shape
    u, v = min(max((x - _H['x0']) / _H['step'], 1), w - 2.001), min(max((y - _H['y0']) / _H['step'], 1), h - 2.001)
    i, j = int(u), int(v)
    k = lambda t: np.array([(1 - t) ** 3, 3 * t ** 3 - 6 * t * t + 4, -3 * t ** 3 + 3 * t * t + 3 * t + 1, t ** 3]) / 6
    return float(k(v - j) @ _Z[j - 1:j + 3, i - 1:i + 3] @ k(u - i))
