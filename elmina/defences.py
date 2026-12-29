"""Wall tops and guns of 1774 (owner: Claude). For the furnished view only; build.py keeps the wall tops of today.
Places of the openings: openings-1774.json (Codex, read from the gun sheets VEL0779C to G).
  python elmina/defences.py        writes elmina/guns.json
"""
import json
import os
import sys
from math import hypot

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'lib')]
from plan import BASTION, BATTERY, REAR, SEA_WALL, SHED, WEST, WEST_PATH, YARD_WALL

ring = SHED if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(SHED, SHED[1:] + SHED[:1])) > 0 else SHED[::-1]
SOUTH_TOP = [(46.8, -31.6), (70.6, -32.4), (71.0, -15.4)]
SPLIT = -14.8                                                       # seaward end of the Church Battery, where the parapet had no cuts
# name of the wall top of today, path with the inside on the left, floor, height, thickness, sill, length and gap of today's blocks (0: no gaps where none is recorded)
WALLS = [('Sea battlement', [(48.6, -8.4)] + SEA_WALL, BASTION, 1.6, 1.0, .55, 2.0, 1.1),
         ('Battery battlement', YARD_WALL[:5], BATTERY, 1.4, 1.0, .55, 2.0, 1.1),
         ('West battlement', WEST_PATH + [(-17.0, -9.9)], WEST, 1.0, .9, .35, 3.0, 1.0),
         ('Rear battlement', [(50.2, 31.8), (SPLIT, 31.8)], REAR, 1.4, .9, .55, 2.0, 1.1),
         ('Rear battlement', [(SPLIT, 31.8), (-26.6, 31.8)], REAR, .68, .9, .68, 0, 0),
         ('South battlement', SOUTH_TOP, .2, 1.2, .9, .55, 2.0, 1.1),
         ('Yard range parapet', ring + ring[:1], 2.0, .85, .4, .3, 0, 0),
         ('Return', [(59.0, 21.8), (64.0, 21.8)], BASTION, 1.2, .6, .5, 0, 0)]
# key: metal, weight of the ball; the place comes from the list of openings
PIECES = {'Ca': 'M12', 'Cb': 'M12', 'Cn': 'I8', 'E2': 'M18', 'E3': 'M18', 'E4': 'M24', 'E5': 'M24', 'E6': 'M18', 'E7': 'M8', 'E10': 'M12', 'E11': 'M18', 'E12': 'M18',
          'G4': 'M12', 'G5': 'M8', 'G6': 'M2', 'G7': 'M2', 'G18': 'I3', 'G19': 'I3', 'G20': 'I4', 'G21': 'I3', 'G22': 'I4', 'G23': 'I3', 'G24': 'I3', 'G25': 'M12', 'G26': 'I3',
          'D4': 'M12', 'D5': 'M12', 'D7': 'M18', 'D9': 'M12', 'D10': 'M12', 'D11': 'M6', 'D24': 'M6', 'D25': 'M12', 'D26': 'I6', 'D27': 'I6', 'D28': 'I6', 'D29': 'I6', 'F17': 'I12', 'F19': 'M18', 'F20': 'M18'}
PIECES.update({'C' + k: 'I6' for k in 'm o p q r s t u v w x y z aa bb'.split()})
PIECES.update({'C' + k: 'I2' for k in 'd e f g h i k l'.split()})
PIECES.update({'G%d' % k: 'I2' for k in (2, 3, 8, 9, 10, 11, 12, 13, 15, 16, 17)})
OWN = {'Cm': (-72.25, 23.4), 'G2': (60.9, 21.8), 'G3': (62.0, 21.8)}   # their short return walls are gone


def spots():
    d = json.load(open(os.path.join(HERE, 'openings-1774.json'), encoding='utf8'))
    out = {h['key']: (tuple(h['axis_projection']), tuple(h['xy']), h['width_m']) for s in d['segments'] for h in s['historical']}
    out.update({o['key']: (OWN[o['key']], tuple(o['xy']), o['width_m']) for o in d['orphan'] if o['key'] in OWN})
    return out


def place(p):
    """Nearest wall: number, segment, distance along it, offset, segment length, direction."""
    best = None
    for w, (_, path, *_r) in enumerate(WALLS):
        for s, (a, b) in enumerate(zip(path, path[1:])):
            L = hypot(b[0] - a[0], b[1] - a[1])
            d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            u = max(0, min(L, (p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]))
            off = hypot(a[0] + d[0] * u - p[0], a[1] + d[1] * u - p[1])
            if best is None or off < best[3]:
                best = (w, s, u, off, L, d)
    return best


def guns():
    out, at = [], spots()
    for k, piece in sorted(PIECES.items()):
        p, was, width = at[k]
        w, s, u, off, L, d = place(p)
        assert off < .25, (k, off)
        name, path, z, h, t, sill, *_ = WALLS[w]
        ball = int(piece[1:])
        out.append({'no': k[0] + ' ' + k[1:], 'metal': piece[0], 'shot': ball, 'x': round(path[s][0] + d[0] * u, 3), 'y': round(path[s][1] + d[1] * u, 3), 'z': z, 'sill': sill, 'thick': t,
                    'out': [round(d[1], 3), round(-d[0], 3)], 'moved': round(hypot(p[0] - was[0], p[1] - was[1]), 1), 'wall': w, 'seg': s, 'u': round(u, 3), 'gap': (.58 if ball <= 4 else .85) if w == 0 or w == 7 else 1.05})
    return out


def tops(build=True):
    """Wall tops of 1774 in place of those of today."""
    import bpy
    from mathutils import Vector
    from forms import K, Parts, cap, join, tag
    old = [o for o in bpy.data.objects if o.name.split('.')[0] in {w[0] for w in WALLS}]
    all_guns, made = guns(), []
    for w, (name, path, z, h, t, sill, block, gap) in enumerate(WALLS):
        parts = []
        for s, (a, b) in enumerate(zip(path, path[1:])):
            a, b = Vector(a), Vector(b)
            L, d = (b - a).length, (b - a).normalized()
            nrm = Vector((-d.y, d.x))
            cuts = [(g['u'] - g['gap'] / 2, g['u'] + g['gap'] / 2) for g in all_guns if (g['wall'], g['seg']) == (w, s)]
            if block and (not cuts or name == 'South battlement'):  # nothing recorded here: as today
                q = min(block, L * .4)
                k = max(1, round((L - q) / (q + gap)))
                step = (L - q) / k
                cuts += [(i * step + q, (i + 1) * step) for i in range(k) if all(abs(i * step + q + gap / 2 - (c + e) / 2) > 2.0 for c, e in cuts)]
            h1 = h - .012 * (s % 2)                                 # neighbours overlap at the corners: not at one height
            top, x = [(0, z + h1)], 0
            if sill < h:
                for c, e in sorted(cuts):
                    c, e = max(c, x + .12), min(e, L - .3)
                    top += [(c, z + h1), (c, z + sill), (e, z + sill), (e, z + h1)]
                    x = e
            top.append((L, z + h1))
            m = Parts()
            m.solid([[(0, z), (L, z)] + top[::-1]], lambda u, v, i, a=a, d=d, nrm=nrm: (*((a + d * u + nrm * t * i) * K), v * K), 'WALL')
            parts.append(m.finish('Top 1774', 0))
        made.append(tag(cap(join(parts, 'Top 1774 ' + name), z + sill - .05), 'then'))
    return old, made


if __name__ == '__main__':
    g = guns()
    with open(os.path.join(HERE, 'guns.json'), 'w', encoding='utf8', newline='\n') as f:
        f.write('[\n' + ',\n'.join(json.dumps(q) for q in g) + '\n]\n')
    print(len(g), 'guns; furthest from the recorded place:', max((q['moved'], q['no']) for q in g))
