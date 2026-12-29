"""The 338 people of the larger room in the castle film (owner: Claude). Forty different people made by figures.py stand in for them, each
at a place, in a posture and at a size the simulation gives in web/room.json (400 people held, middle room size). Everyone is invented.
Make them first:  blender -b --python-exit-code 1 -P elmina/figures.py -- renders/figures/room/mN.blend --member N      (N from 0 to 39)
Who sits where is chosen so that clothes and limbs do not run into each other. It is kept in renders/figures/room/placing.json."""
import json
import os
from math import cos, hypot, radians, sin

import bpy
import numpy as np
from mathutils import Matrix, Vector

from film_staff import K, Mover, bring, moves, points

HERE = os.path.dirname(os.path.abspath(__file__))
ROOM = os.path.join(HERE, '..', 'renders', 'figures', 'room')
X0, Y0, LONG, WIDE = 14.75, 22.7, 25.6, 4.7
KEEP = [(20.2 - .74, 20.2 + .74, 22.7 + .74), (32.6 - .74, 32.6 + .74, 22.7 + .74), (32.33, 33.17, 22.7 + 2.1)]      # gates and the way of the camera
CELL = .016
DYES = [(.42, .35, .25), (.13, .075, .042), (.30, .24, .16), (.035, .05, .10), (.36, .31, .23), (.22, .15, .08), (.16, .15, .13), (.40, .33, .22), (.085, .10, .125)]      # undyed cotton, browns, indigo, greys


def flat(m, x, y, turn, scale):
    """Points of a member at a place. turn in radians; scale along the shoulders, front to back, up."""
    c, s, p = cos(turn), sin(turn), m['solid'] * scale
    return np.column_stack((x + p[:, 0] * c - p[:, 1] * s, y + p[:, 0] * s + p[:, 1] * c, p[:, 2]))


def load():
    members = []
    for i in range(40):
        path = os.path.join(ROOM, 'm%d.blend' % i)
        if not os.path.exists(path):
            print('people: member', i, 'is missing', flush=True)
            continue
        e = bring(path)[0]
        posture = e['posture']
        parts = [o for o in e.children if o.type == 'MESH']
        dye = [c * (.8 + .45 * ((i * 7) % 11) / 11) for c in DYES[i % len(DYES)]]
        for o in parts:
            for n in o.data.materials[0].node_tree.nodes if 'Cloth' in o.name else ():
                if n.type == 'VALTORGB':
                    a, b = n.color_ramp.elements
                    a.color, b.color = (*(.55 * c for c in dye), 1), (*dye, 1)
        # knees, or the feet of someone lying, point to +y here as in the simulation; people on their side face -x
        turn = {'sit': Matrix.Rotation(radians(180), 4, 'Z'), 'lie_back': Matrix.Rotation(radians(180), 4, 'Z'),
                'lie': Matrix.Scale(-1, 4, (1, 0, 0)) @ Matrix.Rotation(radians(90), 4, 'Z')}[posture]
        t = np.array(turn.to_3x3())
        skin = next(o for o in parts if o.data.attributes.get('crown') and 'Hair' not in o.name)
        nodes = skin.data.materials[0].node_tree.nodes
        if any(n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('old_') for n in nodes):       # this skin picture is much redder than the others
            for n in nodes:
                if n.type == 'HUE_SAT':
                    n.inputs['Saturation'].default_value, n.inputs['Value'].default_value = .62, .58
        body = points(skin) @ t.T
        lo, hi = np.percentile(body, .3, 0), np.percentile(body, 99.7, 0)
        mid = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0])
        no = np.empty(len(skin.data.vertices) * 3, np.float32)
        skin.data.vertices.foreach_get('normal', no)
        no = no.reshape(-1, 3) @ t.T
        solid = np.concatenate([body, body - .02 * no, body - .04 * no] + [points(o) @ t.T for o in parts if 'Cloth' in o.name]) - mid
        cell = np.unique(np.round(solid / .013).astype(int), axis=0) * .013
        for o in parts:
            if 'Hair' in o.name and not o.data.attributes.get('turn'):
                o.data.attributes.new('turn', 'FLOAT', 'POINT').data.foreach_set('value', np.ones(len(o.data.vertices), np.float32))
        members.append(dict(i=i, e=e, posture=posture, parts=parts, local=Matrix.Translation(-Vector(mid)) @ turn, solid=cell, w=e['w'], d=e['d'], size=hi - lo))
        print('people: member', i, posture, 'body %.2f x %.2f' % tuple((hi - lo)[:2]), 'with cloth %.2f x %.2f' % tuple(np.ptp(solid, 0)[:2]), 'place %.2f x %.2f' % (e['w'], e['d']), flush=True)
    return members


def place(rows, members, rounds=7):
    """Choose a person, and at most a few centimetres of shift, for every place, so that nobody runs into anybody."""
    nx, ny, nz = int((LONG + .6) / CELL), int((WIDE + .6) / CELL), 75
    grid = np.zeros((nx, ny, nz), np.uint8)

    def cells(p):
        q = np.floor((p + (.3, .3, .02)) / CELL).astype(int)
        ok = (q >= 0).all(1) & (q < (nx, ny, nz)).all(1)
        return np.unique(q[ok] @ (ny * nz, nz, 1)), p
    keep = [(a - X0, b - X0, d - Y0) for a, b, d in KEEP]
    out = lambda p: ((p[:, 0] < 0) | (p[:, 0] > LONG) | (p[:, 1] < 0) | (p[:, 1] > WIDE)).sum() + sum(((p[:, 0] > a) & (p[:, 0] < b) & (p[:, 1] < d)).sum() for a, b, d in keep)
    view, rng, now = grid.reshape(-1), np.random.default_rng(1774), [None] * len(rows)

    def near(k, i):                                                   # the same person must not be seen twice at a glance
        return sum(max(0, 1 - hypot(rows[k][0] - r[0], rows[k][1] - r[1]) / 3.5) for j, r in enumerate(rows) if j != k and now[j] and now[j]['i'] == i)
    for turn in range(rounds):
        order, total = rng.permutation(len(rows)), 0
        for k in order:
            x, y, deg, w, d, h, pose = rows[k]
            if now[k]:
                view[now[k]['cells']] -= 1
            best = None
            fit = sorted((m for m in members if m['posture'] == pose), key=lambda m: abs(np.log(w / m['w'])) + abs(np.log(d / m['d'])) + .10 * near(k, m['i']))[:9]
            tries = [(m, 0, 0, 0, 0) for m in fit]
            for step in range(2):
                for m, dx, dy, dt, back in tries:
                    s = np.array([max(.92, min(1.06, w / m['size'][0])) if pose != 'lie' else 1, max(.94, min(1.05, d / m['size'][1])), 1])
                    s[2] = (s[0] + s[1]) / 2
                    c, p = cells(flat(m, x + dx, y + dy, radians(deg + dt + back), s))
                    hit = int((view[c] > 0).sum()) + 3 * int(out(p))
                    cost = hit + 260 * near(k, m['i']) + 500 * (abs(np.log(w / m['w'])) + .5 * abs(np.log(d / m['d']))) + 900 * hypot(dx, dy) + 1.5 * abs(dt)
                    if best is None or cost < best['cost']:
                        best = dict(cost=cost, hit=hit, i=m['i'], x=x + dx, y=y + dy, deg=deg + dt + back, s=s.tolist(), cells=c, shift=hypot(dx, dy), m=m)
                if best['hit'] < 25:
                    break
                far = (-.03, 0, .03) if turn < 2 else (-.06, -.03, 0, .03, .06)
                some = [best['m']] if turn < 2 else [best['m']] + [m for m in fit if m is not best['m']][:2]      # later rounds look further for the few that are left
                tries = [(m, a, b, t, back) for m in some for a in far for b in far for t in (-9, 0, 9) for back in ((0, 180) if pose != 'sit' else (0,))]
            now[k] = best
            view[best['cells']] += 1
            total += best['hit']
        print('people: round', turn, 'cells in each other', total, 'worst', max(n['hit'] for n in now if n), flush=True)
    return [dict(i=n['i'], x=round(n['x'], 4), y=round(n['y'], 4), deg=round(n['deg'], 2), s=[round(v, 4) for v in n['s']], hit=n['hit']) for n in now]


def add_people(again=False):
    rows = json.load(open(os.path.join(HERE, '..', 'web', 'room.json')))['people']['400']
    members, file = load(), os.path.join(ROOM, 'placing.json')
    if again or not os.path.exists(file):
        json.dump(place(rows, members), open(file, 'w', newline='\n'))
    spots, byi, layer = json.load(open(file)), {m['i']: m for m in members}, bpy.data.collections.new('People held')
    bpy.context.scene.collection.children.link(layer)
    for p in spots:
        m = byi[p['i']]
        at = Matrix.Translation(Vector((X0 + p['x'], Y0 + p['y'], .02)) * K) @ Matrix.Rotation(radians(p['deg']), 4, 'Z') @ Matrix.Diagonal((*(K * v for v in p['s']), 1)) @ m['local']
        for o in m['parts']:
            q = bpy.data.objects.new('Held', o.data)
            q.matrix_world = at
            layer.objects.link(q)
    movers = []
    for m in members:
        movers.append(Mover(m['e'], 13 + m['i'] % 5, m['i'] * 2.4, 1 if m['posture'] == 'sit' else 0))
        for o in m['parts']:
            for c in list(o.users_collection):
                c.objects.unlink(o)
    print('people:', len(spots), 'placed,', len({p['i'] for p in spots}), 'different', flush=True)
    return movers


def breathe(movers, t):
    for m in movers:
        m.pose(t)
