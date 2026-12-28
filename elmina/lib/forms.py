"""Building forms for model B (owner: Claude). Input in metres, output in model units of 7 m."""
from math import atan2, cos, pi, sin
from random import Random

import bmesh
import bpy
from mathutils import Matrix, Vector

import components as c
from components import Parts
from materials import mat

K = 1 / 7


def tag(o, level):
    """Collection the part belongs to: ground, floors, walls, walk, roofs."""
    o['level'] = level
    return o


def solid(name, poly, z0, z1, color='WALL', top=None, holes=()):
    """Closed prism; with `top` a loft to a second ring of equal length."""
    m = Parts()
    m.solid([poly, *holes], lambda x, y, i: (x * K, y * K, (z0, z1)[i] * K), color)
    o = m.finish(name, 0)
    if top:
        n = len(poly)
        for v in o.data.vertices:
            if v.index >= n:
                x, y = top[v.index - n]
                v.co.x, v.co.y = x * K, y * K
    return o


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def box(name, x0, x1, y0, y1, z0, z1, color='WALL'):
    return solid(name, rect(x0, x1, y0, y1), z0, z1, color)


def ccw(p):
    p = list(p)
    return p if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else p[::-1]


def circle(x, y, r, n=64):
    return [(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n)) for i in range(n)]


def offset(poly, d):
    """Inset a counter-clockwise ring by d metres; negative grows it."""
    out = []
    for i, p in enumerate(poly):
        a, b, e = Vector(poly[i - 1]), Vector(p), Vector(poly[(i + 1) % len(poly)])
        u, v = (b - a).normalized(), (e - b).normalized()
        n1, n2 = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        k = n1 + n2
        out.append(tuple(b + k * (d / max(.35, k.dot(n1)))))
    return out


def join(objs, name):
    bm, mats = bmesh.new(), []
    for o in objs:
        me = o.data
        me.transform(o.matrix_world)
        remap = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        n = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]:
            f.material_index = remap[f.material_index] if remap else 0
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def cut(o, cutters):
    if not cutters:
        return o
    k = join(cutters, 'cut') if len(cutters) > 1 else cutters[0]
    md = o.modifiers.new('cut', 'BOOLEAN')
    md.object, md.operation, md.solver = k, 'DIFFERENCE', 'EXACT'
    md.use_self, md.material_mode = True, 'TRANSFER'
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    if len(me.polygons) < 4:
        raise RuntimeError('boolean emptied ' + o.name)
    o.data = me
    bpy.data.objects.remove(k)
    return o


def paint(o, color, test):
    me, m = o.data, mat(color)
    if m.name not in [x.name for x in me.materials if x]:
        me.materials.append(m)
    i = [x.name if x else '' for x in me.materials].index(m.name)
    for f in me.polygons:
        if test(f.center / K, f.normal):
            f.material_index = i
    return o


def cap(o, z=-99):
    """Grey tops, as on the sculpture's walls and steps."""
    return paint(o, 'CAP', lambda p, n: n.z > .55 and p.z > z)


def frame(x, y, z, n):
    """Puts a part that faces -Y on a wall with outward normal n."""
    return Matrix.Translation((x * K, y * K, z * K)) @ Matrix.Rotation(atan2(n[1], n[0]) + pi / 2, 4, 'Z')


def put(o, x, y, z, n=(0, -1), s=1, name=None, level='walls'):
    o.matrix_world = frame(x, y, z, n) @ Matrix.Scale(s, 4)
    if name:
        o.name = name
    return tag(o, level)


def hole(x, y, z, n, w, h, d, arched=True, color='WALL'):
    """Cutter going d metres into the wall behind the point."""
    m = Parts()
    p = c.arch(w * K, h * K) if arched else [(-w * K / 2, 0), (w * K / 2, 0), (w * K / 2, h * K), (-w * K / 2, h * K)]
    m.profile(p, -.3 * K, (d + .3) * K, color)
    o = m.finish('cut', 0)
    o.matrix_world = frame(x, y, z, n)
    return o


def through(x, y, axis, w, h, z, d=1.2, arched=True):
    """Cutter for a passage centred on the point, d metres each way."""
    n = {'x': (1, 0), 'y': (0, 1)}[axis]
    return hole(x + n[0] * d, y + n[1] * d, z, n, w, h, 2 * d, arched)


NICHES = []


def _leaf(w, h, r, side, louvred):
    """One leaf in metres, hinge on the local Z axis, reaching towards the middle of the opening."""
    m, t, d = Parts(), .09, .035                                   # border width, half thickness

    def top(x):                                                   # x from the middle of the opening
        x = min(abs(x), w / 2)
        return h - r + (r * (1 - (x / (w / 2)) ** 2) ** .5 if r else 0)
    X = lambda x: (x - side * w / 2) * K                          # middle-based x to hinge-based
    n = 8 if r else 1
    xs = [side * w / 2 * i / n for i in range(n + 1)]
    line = [(x, top(x) - .012) for x in xs]
    edge = side * .006
    ring = [(X(edge), .012 * K)] + [(X(x if i else edge), z * K) for i, (x, z) in enumerate(line)] + [(X(side * w / 2), .012 * K)]
    m.profile(ring, -.012 * K, .024 * K, 'NAVY')                  # board
    lim = top(side * w / 2) if not r else h - r
    for x0, x1, z1 in ((edge, edge + side * t, top(side * t)), (side * (w / 2 - t), side * w / 2, max(lim, .2))):
        m.box((X(x0) + X(x1)) / 2, -d * K, .012 * K, abs(X(x1) - X(x0)), 2 * d * K, (z1 - .03) * K, 'NAVY')
    wide = w / 2 - 2 * t
    mid = side * (w / 4)
    if louvred:
        k = max(4, round(h / .16))
        for i in range(k):
            z = .1 + (h - .2) * i / k
            reach = w / 2 - t
            if r and z + .12 > h - r:
                reach = min(reach, (w / 2 - .03) * max(0, 1 - ((z + .14 - h + r) / r) ** 2) ** .5)
            if reach < t + .06:
                continue
            x0, x1 = side * t, side * reach
            m.solid([[(-.05, z), (-.05, z + .03), (.045, z + .13), (.045, z + .10)]], lambda y, q, j: (X((x0, x1)[j]), y * K, q * K), 'NAVY')
    else:
        for z in (.12, h * .45, (h - r if r else h) - .22):
            m.box(X(mid), -d * K, z * K, wide * K, 2 * d * K, .12 * K, 'NAVY')
        for i in (1, 2):
            x = side * (t + wide * i / 3)
            m.box(X(x), -.016 * K, .02 * K, .012 * K, .032 * K, (top(x) - .06) * K, 'DARK')
    return m.finish('leaf', 0)


def hinged(x, y, z, n, w, h, arched, louvred, inward, angle=0, name='Leaf'):
    """A pair of leaves turning on hinges. Properties for viewer and film: hinge side, largest angle, sign of opening."""
    r = min(w / 2, h * .7) if arched else 0
    for side in (-1, 1):
        o = _leaf(w - .03, h - .02, r and min(w / 2 - .015, r), side, louvred)
        sign = side * (-1 if inward else 1)
        o['hinge'], o['open_max'], o['open_sign'], o['inward'] = side, 88 if inward else 100, sign, int(inward)
        o['turn'] = float(sign * angle)                           # angle in the saved pose, degrees
        o.matrix_world = frame(x, y, z, n) @ Matrix.Translation((side * (w / 2 - .015) * K, 0, .005 * K)) @ Matrix.Rotation(sign * angle * pi / 180, 4, 'Z')
        o.name = name + (' left' if side < 0 else ' right')
        tag(o, 'leaves')


def doors(items, z, angle=70):
    """Leaves for passages listed as x, y, axis, width, height."""
    for x, y, a, w, h in items:
        hinged(x, y, z, {'x': (1, 0), 'y': (0, 1)}[a], w, h, True, False, True, angle, 'Leaf door')


def fit(kind, x, y, z, n, w, h, deep=.09):
    """Window or door in an outer wall: hole to the room behind, frame, sill and hinged leaves."""
    arched, window = kind.startswith('arch'), 'window' in kind or kind == 'arch_shutter'
    NICHES.append((x, y, z, n, w, h, arched))
    if window:
        m = Parts()
        m.box(0, -.12 * K, -.13 * K, (w + .3) * K, .3 * K, .13 * K, 'CAP')
        put(m.finish('Sill', .002), x, y, z, n)
    hinged(x - n[0] * deep, y - n[1] * deep, z, n, w, h, arched, kind in ('shutter_window', 'arch_shutter'), not window, 0, 'Leaf shutter' if window else 'Leaf door')


def recess(objects, deep=1.3):
    """Cut the niches of all fitted shutters into the walls that hold them."""
    walls = []
    for o in objects:
        if o.get('level') == 'walls' and not any(k in o.name for k in CRISP + ('Sill',)):
            pts = [o.matrix_world @ Vector(p) for p in o.bound_box]
            walls.append((o, [min(p[i] for p in pts) / K for i in range(3)], [max(p[i] for p in pts) / K for i in range(3)]))
    for o, lo, hi in walls:
        ks = [hole(x, y, z - .005, n, w + .03, h + .02, deep, a) for x, y, z, n, w, h, a in NICHES
              if all(lo[i] - .05 < v < hi[i] + .05 for i, v in enumerate((x - n[0] * .1, y - n[1] * .1, z + h / 2)))]
        cut(o, ks)


def trim(x, y, z, n, w, h, t=.24, out=.14, deep=.5):
    """Dark blue arch surround that leaves the passage open."""
    m = Parts()
    w, h, t = w * K, h * K, t * K
    r = min(w / 2, h * .7)
    outer, inner = c.arch(w + 2 * t, h + t, r + t), c.arch(w, h, r)
    m.profile([outer[0], inner[0]] + inner[:0:-1] + outer[1:], -out * K, (out + deep) * K, 'NAVY')
    return put(m.finish('Arch trim', .001), x, y, z, n)


def parapet(name, path, z, h=1.25, t=.5, holes=True, pitch=1.35):
    """Walk wall with the sculpture's pointed openings. path: outer face, inside on the left."""
    pts, parts = [Vector(p) for p in path], []
    for a, b in zip(pts, pts[1:]):
        L, d = (b - a).length, (b - a).normalized()
        nrm = Vector((-d.y, d.x))
        rings = [[(0, z), (L, z), (L, z + h), (0, z + h)]]
        if holes and L > 1.6:
            k = max(1, int((L - 1) / pitch))
            q, e = z + h * .18, h * .62
            w = min(.46, (L - 1) / k * .5)
            for i in range(k):
                u = .5 + (L - 1) * (i + .5) / k
                rings.append([(u - w / 2, q), (u + w / 2, q), (u + w / 2, q + e * .62), (u + w * .2, q + e * .9), (u, q + e),
                              (u - w * .2, q + e * .9), (u - w / 2, q + e * .62)])
        m = Parts()
        m.solid(rings, lambda u, v, i: (*((a + d * u + nrm * t * i) * K), v * K), 'WALL')
        parts.append(m.finish(name, 0))
    return tag(cap(join(parts, name), z + h - .05), 'walk')


def merlons(name, path, z, h=1.5, t=1.0, merlon=2.0, gap=1.1, sill=.55):
    """Battlement of stout blocks on a low wall. path as for parapet."""
    pts, parts = [Vector(p) for p in path], []
    for a, b in zip(pts, pts[1:]):
        L, d = (b - a).length, (b - a).normalized()
        nrm = Vector((-d.y, d.x))
        w = min(merlon, L * .4)
        k = max(1, round((L - w) / (w + gap)))
        s = (L - w) / k
        top = []
        for i in range(k + 1):
            top += [(i * s, z + h), (i * s + w, z + h)]
            if i < k:
                top += [(i * s + w, z + sill), ((i + 1) * s, z + sill)]
        m = Parts()
        m.solid([[(0, z), (L, z)] + top[::-1]], lambda u, v, i: (*((a + d * u + nrm * t * i) * K), v * K), 'WALL')
        parts.append(m.finish(name, 0))
    return tag(cap(join(parts, name), z + sill - .05), 'walls')


def curtain(name, path, z0, z1, t=1.2, batter=1.0):
    """Thick outer wall whose foot stands `batter` further out."""
    pts = [Vector(p) for p in path]

    def off(k):
        out = []
        for i, p in enumerate(pts):
            ds = ([(p - pts[i - 1]).normalized()] if i else []) + ([(pts[i + 1] - p).normalized()] if i < len(pts) - 1 else [])
            ns = [Vector((-d.y, d.x)) for d in ds]
            s = sum(ns, Vector((0, 0)))
            out.append(tuple(p + s * (k / max(.4, s.dot(ns[0])))))
        return out
    inner = off(t)[::-1]
    return tag(cap(solid(name, off(-batter) + inner, z0, z1, 'WALL', [tuple(p) for p in pts] + inner), z1 - .05), 'walls')


def pave(name, poly, z, kind='FLAGS', lift=.112):
    """A floor of real stone, after photographs of the building. The stones themselves are drawn by ground() in finishes.py."""
    m = Parts()
    m.flat([(x * K, y * K) for x, y in ccw(poly)], (z - .02) * K, (lift + .02) * K, kind)
    return tag(m.finish(name, 0), 'floors')


def steps(name, x, y, z0, z1, d, w, run, count):
    """Straight flight. (x, y) is the middle of the lowest riser, d the direction of climb."""
    m = Parts()
    d = Vector(d).normalized()
    s, rise = Vector((-d.y, d.x)), (z1 - z0) / count
    end = Vector((x, y)) + d * run
    for i in range(count):
        a = Vector((x, y)) + d * run * i / count
        ring = [a - s * w / 2, end - s * w / 2, end + s * w / 2, a + s * w / 2]
        zt = z0 + rise * (i + 1)
        m.solid([[tuple(p) for p in ring]], lambda u, v, k: (u * K, v * K, (zt - rise - (.02 if i else 0), zt)[k] * K), 'WALL')
    return tag(cap(m.finish(name, 0)), 'floors')


def roof(name, slopes, ridges, pitch=.46, course=.62):
    """Red roof of single overlapping clay tiles. The first edge of each slope is its eave."""
    m, rng, marks = Parts(), Random(name), []
    rand = rng.uniform

    def piece(loop, pos, tint):
        n = len(m.bm.verts)
        m.solid([loop], pos, 'ROOF')
        marks.append((len(m.bm.verts) - n, tint))
    half = [(cos(a), sin(a)) for a in (pi * i / 6 for i in range(7))]
    r = pitch * .31 * K
    for poly in slopes:
        p = [Vector(q) * K for q in poly]
        e = (p[1] - p[0]).normalized()
        n = e.cross(p[2] - p[1])
        n = (n if n.z > 0 else -n).normalized()
        up = n.cross(e)
        up = up if up.z > 0 else -up
        uv = [((q - p[0]).dot(e), (q - p[0]).dot(up)) for q in p]

        def to(u, v, w):
            return p[0] + e * u + up * v + n * w
        piece(uv, lambda u, v, i: to(u, v, -.16 * K * i), .35)
        us = [u for u, _ in uv]
        L, u0 = max(us) - min(us), min(us)
        k = max(2, round(L / (pitch * K)))

        def span(u):
            vs = [b + (h - b) * (u - a) / (g - a) for (a, b), (g, h) in zip(uv, uv[1:] + uv[:1])
                  if abs(g - a) > 1e-9 and min(a, g) <= u <= max(a, g)]
            return (min(vs), max(vs)) if len(vs) > 1 else (0, 0)
        for j in range(2 * k + 1):                                # even: covers, odd: pans between them
            cover = j % 2 == 0
            u = min(max(u0 + L * j / (2 * k), u0 + r), u0 + L - r)
            lo, hi = span(u)
            lo -= .1 * K
            c0 = 0
            while hi - lo - c0 > .12 * K:
                a, b = lo + c0, min(lo + c0 + (course + .12) * K, hi)
                c0 += course * K
                du, turn, lift = rand(-.012, .012) * K, rand(-.02, .02) * K, rand(0, .018) * K
                a -= rand(0, .03) * K
                if cover:
                    piece(half, lambda x, z, i: to(u + du + turn * i + x * r * (1.08, .88)[i], (a, b)[i], z * r * (1.08, .9)[i] + (.05 * K + lift, .012 * K)[i]), rand(0, 1))
                else:
                    w = pitch * .34 * K
                    piece([(-w, 0), (0, -.02 * K), (w, 0), (w, .035 * K), (0, .012 * K), (-w, .035 * K)],
                          lambda x, z, i: to(u + du + x, (a, b)[i], z + (.03 * K + lift, .004 * K)[i]), rand(0, 1))
    for a, b in ridges:
        a, b = Vector(a) * K, Vector(b) * K
        if a.z > b.z:
            a, b = b, a
        d, L = (b - a).normalized(), (b - a).length
        s = d.cross(Vector((0, 0, 1))).normalized()
        n, k = s.cross(d), max(1, round(L / (.7 * K)))
        for j in range(k):
            q0, q1 = a + d * (L * j / k - .06 * K), a + d * (L * (j + 1) / k + .04 * K)
            lift, turn = rand(0, .02) * K, rand(-.02, .02) * K
            piece(half, lambda x, z, i: (q0, q1)[i] + s * (x * (.24, .19)[i] * K + turn * i) + n * (z * (.22, .18)[i] * K + (.04 * K + lift, 0)[i]), rand(0, 1))
    o = m.finish(name, 0)
    t = o.data.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT')
    i = 0
    for count, v in marks:
        for _ in range(count):
            t.data[i].color = (v, v, v, 1)
            i += 1
    return tag(o, 'roofs')


def hipped(name, x0, x1, y0, y1, ze, zr, ends=(1, 1), e=.55, along='x'):
    """Roof with its ridge along X or Y. ends: hipped (1) or open (0) at the low and high end."""
    if along == 'y':
        o = hipped(name, y0, y1, -x1, -x0, ze, zr, ends, e)
        o.data.transform(Matrix.Rotation(pi / 2, 4, 'Z'))
        return o
    x0, x1, y0, y1 = x0 - e * ends[0], x1 + e * ends[1], y0 - e, y1 + e
    ym, h = (y0 + y1) / 2, (y1 - y0) / 2 * .95
    A, B = (x0 + h * ends[0], ym, zr), (x1 - h * ends[1], ym, zr)
    a, b, g, f = (x0, y0, ze), (x1, y0, ze), (x1, y1, ze), (x0, y1, ze)
    sl, ri = [[a, b, B, A], [f, g, B, A]], [(A, B)]
    if ends[0]:
        sl.append([a, f, A])
        ri += [(A, a), (A, f)]
    if ends[1]:
        sl.append([b, g, B])
        ri += [(B, b), (B, g)]
    return roof(name, sl, ri)


def wedge(name, profile, x0, x1, color='WALL'):
    """Prism along X with a YZ profile."""
    m = Parts()
    m.solid([profile], lambda y, z, i: ((x0, x1)[i] * K, y * K, z * K), color)
    return tag(m.finish(name, 0), 'walls')


def spiral(name, x, y, r, z0, z1, count, a0=0, turns=1.0):
    """Winding stair round a newel."""
    m = Parts()
    rise, da = (z1 - z0) / count, 2 * pi * turns / count
    for i in range(count):
        a, zt = a0 + i * da, z0 + (i + 1) * rise
        ring = [(x, y)] + [(x + r * cos(a + da * 1.1 * j / 4), y + r * sin(a + da * 1.1 * j / 4)) for j in range(5)]
        m.solid([ring], lambda u, v, k: (u * K, v * K, (zt - rise * 1.3, zt)[k] * K), 'WALL')
    m.solid([circle(x, y, .16, 16)], lambda u, v, k: (u * K, v * K, (z0, z1 + 1)[k] * K), 'WALL')
    return tag(cap(m.finish(name, 0)), 'floors')


SMOOTH = ('Round tower', 'Well')
CRISP = ('Leaf', 'paving', 'roof', 'window', 'door', 'shutter', 'trim', 'Gate relief', 'Outer portal', 'Lettering', 'Fan steps', 'Plinth', 'Counterscarp', 'Yard ground')


def soften(o):
    n = o.name
    if any(k in n for k in CRISP):
        return
    b = o.modifiers.new('Edges', 'BEVEL')
    b.width, b.segments, b.limit_method, b.angle_limit = .05 * K, 2, 'ANGLE', .6
    if n.startswith(SMOOTH):
        for f in o.data.polygons:
            f.use_smooth = True
        o.data.set_sharp_from_angle(angle=.6)
