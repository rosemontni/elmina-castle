"""People of the town and the shore in the 1770s: fishers, carriers and traders, standing or walking (owner: Claude).
  blender -b --python-exit-code 1 -P elmina/townsfolk.py -- OUT.blend NUMBER
Bodies, skin and cloth come from figures.py. Dress after Bosman, 1705, letter IX: men wear a cloth from the navel halfway down the legs, fishers a short
cloth and a cap; women a cloth round waist and legs with a red band, and a thin cloth over the upper body. Colours, faces and loads are imagined.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figures as F
from figures import P, Pose, cloth, drape, floor, freeze, grouped, lowest, person, rigid, shell, worn, wrap

WHITE, CREAM, BLUE, DEEP, BROWN, RUST, STRAW = (.50, .47, .40), (.42, .36, .26), (.075, .115, .185), (.030, .045, .085), (.135, .085, .050), (.26, .095, .050), (.33, .25, .13)
RED = (.30, .030, .022)
PLAIN, PLAIN2 = (.40, .35, .26), (.33, .275, .19)                  # undyed
# kind, body height, what is worn and carried, how the person stands
FOLK = [
    dict(seed=401, sex='m', height=1.70, walk=.20, cloth=DEEP, low=.315, cap=True, load='paddle', body=dict(age=.52, muscle=.62, tone=.80)),
    dict(seed=402, sex='m', height=1.64, walk=0, cloth=CREAM, low=.33, load=None, look=.5, body=dict(age=.66, muscle=.52, tone=.72)),
    dict(seed=403, sex='m', height=1.68, walk=.22, cloth=BROWN, low=.29, load='bundle', body=dict(age=.45, muscle=.60, tone=.90)),
    dict(seed=404, sex='m', height=1.72, walk=-.19, cloth=BLUE, low=.27, load='cask', body=dict(age=.55, muscle=.60, tone=.68)),
    dict(seed=405, sex='f', height=1.57, walk=.15, cloth=DEEP, low=.12, load='basket', body=dict(age=.50, tone=.78)),
    dict(seed=406, sex='f', height=1.60, walk=0, cloth=RUST, low=.10, load=None, look=-.45, body=dict(age=.62, weight=.44, tone=.70)),
    dict(seed=407, sex='f', height=1.54, walk=-.14, cloth=BLUE, low=.13, load='bowl', body=dict(age=.42, tone=.86)),
    dict(seed=408, sex='m', height=1.71, walk=0, cloth=WHITE, low=.20, cap=True, load='staff', look=-.35, body=dict(age=.78, weight=.44, tone=.66)),
    # captives at work in the service yard, in plain cloth: 8 to 13
    dict(seed=411, sex='f', height=1.58, work='grind', cloth=PLAIN, low=.10, body=dict(age=.48, tone=.80)),
    dict(seed=412, sex='f', height=1.62, work='grind', cloth=PLAIN2, low=.10, look=.25, body=dict(age=.60, tone=.72)),
    dict(seed=413, sex='f', height=1.56, work='stir', cloth=PLAIN, low=.10, body=dict(age=.55, tone=.86)),
    dict(seed=414, sex='m', height=1.69, walk=.20, cloth=PLAIN2, low=.28, load='bundle', body=dict(age=.48, muscle=.56, tone=.84)),
    dict(seed=415, sex='m', height=1.73, work='sweep', cloth=PLAIN, low=.27, look=-.1, body=dict(age=.58, muscle=.55, tone=.74)),
    dict(seed=416, sex='m', height=1.66, walk=-.18, cloth=PLAIN, low=.28, load='cask', body=dict(age=.44, muscle=.55, tone=.92)),
]


def lathe(rows, n=28):
    v = [(r * math.cos(a), r * math.sin(a), z) for z, r in rows for a in np.linspace(0, math.tau, n, endpoint=False)]
    return v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]


def loads(who, kind, at):
    """Things carried on the head; `at` is the crown."""
    straw, wood = worn('Basket', (.16, .10, .045), (.38, .27, .13), .9, 60, bump=1), worn('Load wood', (.09, .05, .025), (.22, .14, .08), .7, 14)
    ring = [(.0, .055), (.0, .085), (.02, .10), (.04, .085), (.04, .055)]
    out = []

    def put(name, rows, mat, up):
        v, f = lathe(rows)
        out.append(rigid(who, name, [(x + at.x, y + at.y, z + at.z + up) for x, y, z in v], f, mat, 'Head'))
    put('Ring of cloth', ring, cloth('Head ring', CREAM, .0016), -.018)
    if kind == 'basket':
        put('Basket', [(.02, .001), (.02, .15), (.06, .20), (.12, .235), (.19, .25), (.20, .262), (.19, .24), (.12, .222), (.10, .001)], straw, .0)
        rng = np.random.default_rng(3)
        for k in range(26):                                           # yams, imagined
            a, r = rng.uniform(0, 6.28), .19 * rng.uniform(0, 1) ** .5
            s = rng.uniform(.035, .055)
            v, f = lathe([(-s, .001), (-s * .7, s * .75), (0, s), (s * .7, s * .75), (s, .001)], 10)
            v = [(y * 1.0 + r * math.cos(a) + at.x, z * 1.7 + r * math.sin(a) * .8 + at.y, x + at.z + .17 + .05 * (1 - r / .2)) for x, y, z in v]
            out.append(rigid(who, 'Yam', v, f, worn('Yam', (.10, .055, .03), (.21, .13, .075), .9, 40), 'Head'))
    elif kind == 'bowl':
        put('Calabash', [(.02, .001), (.025, .10), (.06, .165), (.12, .195), (.16, .19), (.16, .18), (.12, .184), (.06, .15), (.04, .001)], worn('Calabash', (.19, .10, .035), (.40, .25, .10), .5, 16), .0)
    elif kind == 'cask':                                              # lies across, a small barrel of about 20 pounds
        rows = [(-.19, .001), (-.19, .098), (-.20, .105), (-.12, .122), (0, .130), (.12, .122), (.20, .105), (.19, .098), (.19, .001)]
        for name, q, m in (('Cask', rows, wood), ('Hoops', [(-.17, .113), (-.17, .118), (-.13, .125), (-.13, .118)], worn('Hoop', (.10, .06, .03), (.17, .11, .06), .8)), ('Hoops', [(.13, .118), (.13, .125), (.17, .118), (.17, .113)], worn('Hoop', (.10, .06, .03), (.17, .11, .06), .8))):
            v, f = lathe(q)
            out.append(rigid(who, name, [(z + at.x, x + at.y, y + at.z + .15) for x, y, z in v], f, m, 'Head'))
    elif kind == 'bundle':                                            # firewood
        rng = np.random.default_rng(8)
        for k in range(23):
            a, r = 2.4 * k, .021 * math.sqrt(k) * 1.15
            x, z, L, q = r * math.cos(a) * 1.25, r * math.sin(a), rng.uniform(.38, .5), rng.uniform(.013, .021)
            v, f = lathe([(-L, .001), (-L, q), (L, q * .8), (L, .001)], 7)
            bend = rng.uniform(-.03, .03)
            out.append(rigid(who, 'Stick', [(u + x + at.x + bend * (w / L) ** 2, w + at.y, h + z + at.z + .125) for u, h, w in v], f, worn('Stick', (.055, .035, .022), (.17, .115, .07), .95, 26, bump=1), 'Head'))
        for y in (-.2, .2):
            v, f = lathe([(-.012, .125), (0, .136), (.012, .125)], 20)
            out.append(rigid(who, 'Rope', [(u * 1.12 + at.x, w + y + at.y, h + at.z + .125) for u, h, w in v], f, cloth('Rope', STRAW, .002), 'Head'))
    return out


def cap(who):
    """Close cap of skin."""
    b, k = who['body'], who['k']
    g = b.vertex_groups['scalp'].index
    top = np.array([v.co for v in b.data.vertices[:13380] if any(x.group == g and x.weight > .5 for x in v.groups)]) * k
    lo, hi = top.min(0), top.max(0)
    c, rx, ry, z0 = (lo + hi) / 2, (hi[0] - lo[0]) / 2 + .012, (hi[1] - lo[1]) / 2 + .012, hi[2] - .085
    v, f = lathe([(.106, .001), (.103, .35), (.090, .66), (.062, .90), (.03, 1.0), (0, 1.02), (-.008, 1.05), (.012, 1.07), (.022, 1.04)], 40)
    return rigid(who, 'Cap', [(c[0] + x * rx, c[1] + y * ry, z0 + z) for x, y, z in v], f, worn('Cap skin', (.10, .055, .028), (.24, .15, .085), .9, 50, bump=.8), 'Head')


STICK = {'stir': ((-.05, -.30, 1.12), (.03, -.62, .34)), 'sweep': ((-.10, -.24, 1.18), (.12, -.80, .02))}


def solid(name, v, f, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], f)
    me.materials.append(mat)
    me.shade_smooth()
    o = bpy.data.objects.new('Folk ' + name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def tool(work, s):
    """Grinding stone with a rubbing stone, a stirring stick over a pot, or a broom. All imagined."""
    wood = worn('Stick wood', (.10, .06, .03), (.24, .155, .085), .7, 12)
    if work == 'grind':
        rock = worn('Stone grey', (.10, .095, .085), (.22, .205, .18), .9, 14, bump=.7)
        rows = []
        for y, z in ((-.36, .195), (-.46, .18), (-.58, .16), (-.72, .14), (-.86, .13)):
            for x, h in ((-.17, -.02), (-.15, .03), (-.10, .012), (0, .0), (.10, .012), (.15, .03), (.17, -.02), (.13, None), (-.13, None)):
                rows.append((x, y, 0 if h is None else z + h))
        n = 9
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [tuple(range(n))[::-1], tuple(36 + i for i in range(n))]
        a = solid('stone', rows, f, rock)
        v, f = lathe([(-.12, .001), (-.115, .022), (-.05, .032), (.05, .032), (.115, .022), (.12, .001)], 14)
        b = solid('rubber', [(z, -.585 * s + y, .205 + x) for x, y, z in v], f, rock)
        v, f = lathe([(.0, .001), (.002, .09), (.05, .15), (.085, .165), (.085, .155), (.05, .135), (.045, .001)], 24)
        c = solid('bowl', [(x, y - 1.03, z) for x, y, z in v], f, worn('Calabash', (.17, .09, .035), (.34, .20, .085), .6, 9))
        v, f = lathe([(.05, .001), (.052, .130), (.066, .10), (.082, .045), (.085, .001)], 24)
        d = solid('grain', [(x, y - 1.03, z) for x, y, z in v], f, worn('Millet', (.26, .19, .08), (.50, .40, .20), .95, 160, bump=.6))
        return [a, b, c, d]
    a, b = (Vector(q) * s for q in STICK[work])
    d = (b - a).normalized()
    u = d.cross(Vector((1, 0, 0))).normalized()
    w = d.cross(u)
    ring = lambda c, r, n=10: [c + u * r * math.cos(t) + w * r * math.sin(t) for t in np.linspace(0, math.tau, n, endpoint=False)]
    skin = lambda rows, n=10: ([p for r in rows for p in r], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple((len(rows) - 1) * n + i for i in range(n))])
    out = [solid('stick', *skin([ring(a - d * .06, .014), ring(b, .014)]), wood)]
    if work == 'sweep':
        out.append(solid('broom', *skin([ring(b - d * .42, .018), ring(b - d * .36, .030), ring(b - d * .15, .055), ring(b, .085)]), worn('Rope straw', (.20, .14, .06), (.40, .30, .15), .95, 40)))
    return out


def made(seed, sex, height, walk=0, cloth_=None, low=.3, load=None, look=0, cap_=False, body={}, work=None):
    sc = bpy.context.scene
    who = person(seed, sex, height, eyes_shut=.15, **{**dict(weight=.34, muscle=.5), **body})
    s, k, H = height / 1.65, who['k'], height
    plain = seed > 410
    onhead = load in ('basket', 'bowl', 'cask', 'bundle')
    wide = {'basket': .235, 'bowl': .18, 'cask': .135, 'bundle': .145}.get(load, 0)

    def pose(down):
        p = Pose(who)
        p.root = Vector((0, 0, -.018 * s - .035 * abs(walk) / .2 * s - down[0])) / k
        bow = .30 if work else 0
        p.aim('Hips', (0, .02 - bow * .3, 1))
        p.aim('Spine', (0, .02 - bow * .7, 1))
        p.aim('Spine1', (0, .10 - bow, 1))
        p.aim('Spine2', (0, (-.22 if not onhead else -.14) - bow, 1))
        p.aim('Neck', (0, (-.34 if not onhead else -.20) - bow, 1), look * .5)
        p.aim('Head', (0, (-.10 if not onhead else .0) - bow * 1.4, 1), look)
        if work == 'grind':                                         # kneeling, sitting on the heels, both hands on the rubbing stone
            hip = p.bones['Hips'].head_local
            p.root = Vector((0, .10 * s / k, .30 * s / k - down[0] / k - hip.z))
            for bone, d in (('Hips', (0, -.35, 1)), ('Spine', (0, -.72, 1)), ('Spine1', (0, -1.0, 1)), ('Spine2', (0, -1.2, 1)), ('Neck', (0, -1.2, 1))):
                p.aim(bone, d)
            p.aim('Head', (look * .2, -.95, 1), look)
            for side, x, d in (('Left', 1, down[1]), ('Right', -1, down[2])):
                p.limb(side + 'UpLeg', side + 'Leg', (x * .09 * s, .20 * s, .075 * s - d), (x * .5, -3, .2))
                p.aim(side + 'Foot', (x * .05, .55, -1))
                p.aim(side + 'ToeBase', (0, -.9, -.25))
            for side, x in (('Left', 1), ('Right', -1)):
                p.limb(side + 'Arm', side + 'ForeArm', (x * .080 * s, -.50 * s, .275 * s), (x * .9 * s, .1 * s, .55 * s))
                p.hand(side, (-x * .10, -1, -.42), (-x * .1, -.3, -1), 34)
            return p
        for side, x, step, d in (('Left', 1, walk, down[1]), ('Right', -1, -walk, down[2])):
            back = step < 0
            p.limb(side + 'UpLeg', side + 'Leg', (x * (.085 if walk else .10) * s, -step * s + (0 if walk else x * .03), (.085 + (.075 if back else 0)) * s - d), (x * .2, -3, .6))
            p.aim(side + 'Foot', (x * .16, -1, -.36 - (.75 if back else 0)))
            p.aim(side + 'ToeBase', (x * .16, -1, -.03 - (.12 if back else 0)))
            if work:                                                 # both hands on one stick, the right one higher
                a, b = STICK[work]
                t = Vector(a).lerp(Vector(b), .10 if x < 0 else .38) * s
                p.limb(side + 'Arm', side + 'ForeArm', t, (x * 1.0 * s, .3 * s, .7 * s))
                p.hand(side, (-x * .8, -.6, -.15), (0, -.1, -1), 66)
                continue
            up = onhead and (x == (1 if walk >= 0 else -1) or load in ('bundle', 'cask'))
            if up:                                                    # steadies the load
                p.limb(side + 'Arm', side + 'ForeArm', (x * (wide + .015), -.02, H + (.075 if load in ('cask', 'bundle') else .10)), (x * 1.6 * s, -.35, 1.45 * s))
                p.hand(side, (-x * .12, .0, 1), (-x, 0, -.1), 14)
            elif load in ('paddle', 'staff') and x < 0:
                p.limb(side + 'Arm', side + 'ForeArm', (-.27 * s, -.20 * s, 1.02 * s), (-.9 * s, .9 * s, .8 * s))
                p.hand(side, (.10, -1, .05), (1, 0, 0), 62)
            else:
                swing = -step * .55
                p.limb(side + 'Arm', side + 'ForeArm', (x * .325 * s, (-.05 - swing) * s, .83 * s), (x * .6 * s, 1.2 * s, 1.0 * s))
                p.hand(side, (0, -.12 - swing * .6, -1), (-x, .15, 0), 22)
        return p

    down = [0, 0, 0]
    for _ in range(3):
        pose(down).key(40)
        sc.frame_set(40)
        for i, side in enumerate(('Left', 'Right')):
            down[i + 1] += lowest(who, *((side + 'Leg', side + 'Foot', side + 'Toe') if work == 'grind' else (side + 'Foot', side + 'Toe')))
        if work == 'grind':
            down[0] += max(down[1:]) * .3
    sc.frame_set(1)
    Pose(who).key(1)
    sc.frame_set(1)
    g = []
    if sex == 'm':
        g.append(wrap(who, .600, low, cloth('Cloth %d' % seed, cloth_), full=1.35, hem=.20, pad=.010))
    else:
        g.append(wrap(who, .600, low, cloth('Cloth %d' % seed, cloth_), full=1.30, hem=.18, pad=.024))
        g.append(wrap(who, .790, .560, cloth('Upper cloth %d' % seed, PLAIN if plain else WHITE, .0011), full=1.10, hem=.0, pad=.008))
        if not plain:
            g.append(shell(who, lambda c, a: .580 * H < c[2] < .622 * H and a < .3, .032, cloth('Red band', RED, .0014), 6, name='Band'))
    drape_first = 2 if sex == 'f' else 1
    b = who['body']
    group = b.vertex_groups['scalp'].index
    top = max((v.co * k for v in b.data.vertices[:13380] if any(x.group == group and x.weight > .5 for x in v.groups)), key=lambda c: c.z)
    if onhead:
        g += loads(who, load, Vector((0, top.y + .01, top.z)))
    if cap_:
        g.append(cap(who))
    drape(who, g[:drape_first], 110 if work == 'grind' else 80, 1.2)
    out = freeze(who, g, 'Folk')
    if work:
        out += tool(work, s)
    if load in ('paddle', 'staff'):
        wood = worn('Paddle wood', (.10, .06, .03), (.24, .155, .085), .65, 12)
        v, f = lathe([(0, .001), (0, .016), (1.30, .014), (1.55, .013), (1.55, .001)], 12) if load == 'staff' else lathe([(0, .001), (0, .017), (1.05, .015), (1.05, .001)], 12)
        if load == 'paddle':                                          # blade shaped like a spade
            n = len(v)
            blade = [(z, w) for z, w in ((1.0, .016), (1.08, .06), (1.16, .085), (1.36, .088), (1.46, .06), (1.52, .008))]
            v += [(e * w, t, z) for z, w in blade for e, t in ((-1, -.004), (1, -.004), (1, .004), (-1, .004))]
            f += [(n + j * 4 + i, n + j * 4 + (i + 1) % 4, n + j * 4 + 4 + (i + 1) % 4, n + j * 4 + 4 + i) for j in range(5) for i in range(4)]
        me = bpy.data.meshes.new('Paddle')
        me.from_pydata([((x - .262 * s), y - .275 * s, z + .01) for x, y, z in v], [], f)
        me.materials.append(wood)
        me.shade_smooth()
        o = bpy.data.objects.new('Folk ' + load, me)
        sc.collection.objects.link(o)
        out.append(o)
    return out


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    base = floor()
    q = dict(FOLK[int(args[1])])
    q['cloth_'], q['cap_'] = q.pop('cloth'), q.pop('cap', False)
    e = grouped(made(**q), 'Folk %s' % args[1])
    bpy.data.objects.remove(base)
    for i in bpy.data.images:
        i.filepath = bpy.path.abspath(i.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]), relative_remap=False)
