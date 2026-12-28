"""Builds the castle from layout.py and Codex's components (owner: Claude).

build_castle() makes everything in a collection named Castle. Run directly to save castle.blend:
  blender -b --factory-startup -P model/build.py
"""
import json
import os
import sys
from math import atan2, cos, pi, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import components as c
import gate_details
from components import Parts
from layout import *
from materials import mat

NORMAL = {'+x': (1, 0), '-x': (-1, 0), '+y': (0, 1), '-y': (0, -1)}


# ---------------------------------------------------------------- helpers
def prism(name, poly, z0, z1, color='WALL', top=None):
    """Closed prism, or a loft when `top` gives a second polygon."""
    m = Parts()
    pts = poly, (top or poly)
    m.solid([poly], lambda x, y, i: (x, y, (z0, z1)[i]), color)
    obj = m.finish(name, 0)
    if top:
        n = len(poly)
        for v in obj.data.vertices:
            v.co = (*pts[v.index // n][v.index % n], v.co.z)
    return obj


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def box(name, x0, x1, y0, y1, z0, z1, color='WALL'):
    return prism(name, rect(x0, x1, y0, y1), z0, z1, color)


def offset(poly, d):
    """Inset a counter-clockwise polygon by d."""
    out = []
    for i, p in enumerate(poly):
        a, b = Vector(poly[i - 1]), Vector(p)
        e = Vector(poly[(i + 1) % len(poly)])
        u, v = (b - a).normalized(), (e - b).normalized()
        n1, n2 = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        k = n1 + n2
        out.append(tuple(b + k * (d / max(.3, k.dot(n1)))))
    return out


def join(objs, name):
    bm = bmesh.new()
    mats = []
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


def cut(obj, cutters):
    if not cutters:
        return obj
    k = join(cutters, 'cut') if len(cutters) > 1 else cutters[0]
    md = obj.modifiers.new('cut', 'BOOLEAN')
    md.object, md.operation, md.solver = k, 'DIFFERENCE', 'EXACT'
    md.use_self = True
    md.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.clear()
    if len(me.polygons) < 4:
        raise RuntimeError('boolean emptied ' + obj.name)
    obj.data = me
    bpy.data.objects.remove(k)
    return obj


def paint(obj, color, test):
    """Give faces that satisfy test(centre, normal) another colour."""
    me = obj.data
    m = mat(color)
    if m.name not in [x.name for x in me.materials if x]:
        me.materials.append(m)
    i = [x.name if x else '' for x in me.materials].index(m.name)
    for f in me.polygons:
        if test(f.center, f.normal):
            f.material_index = i
    return obj


def cap(obj, z=-9):
    return paint(obj, 'CAP', lambda p, n: n.z > .55 and p.z > z)


def frame(x, y, z, n, tilt=0):
    """Matrix that puts a component (facing -Y) on a wall whose outward normal is n."""
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(atan2(n[1], n[0]) + pi / 2, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')


def put(obj, x, y, z, n=(0, -1), s=(1, 1, 1), tilt=0):
    obj.matrix_world = frame(x, y, z, n, tilt) @ Matrix.Diagonal((*s, 1))
    return obj


def arch_cutter(w, h, depth, M, color='WALL'):
    m = Parts()
    r = min(w / 2, h * .7)
    m.profile(c.arch(w, h, r), -.06, depth + .06, color)
    o = m.finish('cut', 0)
    o.matrix_world = M
    return o


def on_wall(key):
    axis, plane, items = OPENINGS[key]
    n = NORMAL[axis]
    for kind, u, z, w, h in items:
        yield kind, ((plane, u) if axis[1] == 'x' else (u, plane)), z, w, h, n


def reveals(*keys, only=None):
    """Holes for the arch_trim openings on the named walls."""
    out, seen = [], 0
    for key in keys:
        for kind, (x, y), z, w, h, n in on_wall(key):
            if kind == AT:
                seen += 1
                if only in (None, seen - 1):
                    depth = .42 if key == 'G+y' or (key == 'I-y' and seen == 1) else .158
                    out.append(arch_cutter(w + .02, h + .01, depth, frame(x, y, z, n), 'DARK'))
    return out


def joinery():
    seed = 0
    for key in OPENINGS:
        for kind, (x, y), z, w, h, n in on_wall(key):
            seed += 1
            # The skewed rear reveal meets the outer shell before full depth.
            opts = {'recess': .078} if key == 'COURT+y' and kind == AT else {}
            if kind == AT and (key == 'G+y' or (key == 'I-y' and x > -3.7)):
                opts['recess'] = .408
            o = getattr(c, kind)(w, h, seed=seed, **opts)
            if key == 'HALL+y' and kind == AT:
                paint(o,'WALL',lambda p,n:p.y<.144)
            put(o, x, y, z, n, s=(1, 1 if kind == AT else .5, 1))  # the timber stands barely proud of the wall
            o.name = f'{key} {kind}'


def wall(name, pts, thick, z0, z1, holes=None, closed=False):
    """Thin mitred wall. pts run along the outer face with the inside on the left.
    holes: segment index -> list of (distance along, sill z, w, h, pointed)."""
    P2 = [Vector(p) for p in pts]
    inner = []
    for i, p in enumerate(P2):
        dirs = []
        if i > 0:
            dirs.append((p - P2[i - 1]).normalized())
        if i < len(P2) - 1:
            dirs.append((P2[i + 1] - p).normalized())
        ns = [Vector((-d.y, d.x)) for d in dirs]
        k = sum(ns, Vector((0, 0)))
        inner.append(p + k * (thick / k.dot(ns[0])))
    parts = []
    for i in range(len(P2) - 1):
        a, b = P2[i], P2[i + 1]
        L = (b - a).length
        d = (b - a) / L
        rings = [[(0, z0), (L, z0), (L, z1), (0, z1)]]
        for u, z, w, h, pointed in (holes or {}).get(i, ()):
            if pointed:
                rings.append([(u - w / 2, z), (u + w / 2, z), (u + w / 2, z + h * .66), (u + w * .2, z + h * .92), (u, z + h), (u - w * .2, z + h * .92), (u - w / 2, z + h * .66)])
            else:
                rings.append([(u + x, z + y) for x, y in c.arch(w, h)])

        def pos(u, z, k):
            q = a + d * u
            if k:
                q = inner[i] if u < 1e-6 else inner[i + 1] if u > L - 1e-6 else q + Vector((-d.y, d.x)) * thick
            return (q.x, q.y, z)
        m = Parts()
        m.solid(rings, pos, 'WALL')
        parts.append(m.finish(name, 0))
    o = join(parts, name) if len(parts) > 1 else parts[0]
    return cap(o, z1 - .01)


def battens(name, slopes, ridges, pitch=.15, r=.034, board=.052):
    """Timber roof. slopes: 3D polygons whose first edge is the eave. ridges: ((a, b), ...)."""
    m = Parts()
    ix = m.color('ROOF')
    for poly in slopes:
        p = [Vector(q) for q in poly]
        e = (p[1] - p[0]).normalized()
        n = e.cross(p[2] - p[1])
        n = (n if n.z > 0 else -n).normalized()
        up = n.cross(e)
        up = up if up.z > 0 else -up
        uv = [((q - p[0]).dot(e), (q - p[0]).dot(up)) for q in p]
        to = lambda u, v, w: p[0] + e * u + up * v + n * w
        m.solid([uv], lambda u, v, i: to(u, v, -board * i), 'ROOF')
        us = [u for u, _ in uv]
        L = max(us) - min(us)
        k = max(2, round(L / pitch))
        for j in range(k + 1):
            u = min(us) + r * .9 + (L - 1.8 * r) * j / k
            vs = []
            for (a, b), (g, h) in zip(uv, uv[1:] + uv[:1]):
                if abs(g - a) > 1e-9 and min(a, g) - 1e-9 <= u <= max(a, g) + 1e-9:
                    vs.append(b + (h - b) * (u - a) / (g - a))
            if len(vs) < 2 or max(vs) - min(vs) < .07:
                continue
            lo, hi = min(vs) - .018, max(vs) - .01
            ring = [(r * cos(t), r * 1.05 * sin(t)) for t in (pi * i / 8 for i in range(9))]
            wob = .004 * sin(j * 2.7 + len(poly))
            fat = 1 + .07 * sin(j * 5.1 + len(poly) * 1.7)            # hand-planed: no two battens alike
            m.solid([ring], lambda x, z, i: to(u + x * fat + wob * i, (lo, hi)[i], z * (2 - fat) - .004), 'ROOF')
    for a, b in ridges:
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        s = d.cross(Vector((0, 0, 1))).normalized()
        n = s.cross(d)
        ring = [(-.047, -.01), (.047, -.01), (.047, .030), (.029, .034), (.027, .052), (-.027, .052), (-.029, .034), (-.047, .030)]  # stepped board, photo 163514130
        m.solid([ring], lambda x, z, i: (a, b)[i] + s * x + n * z + d * (.02 if i else -.02), 'ROOF')
    return m.finish(name, .004, 1)


def hip(name, x0, x1, y0, y1, ze, ridge, zr):
    """Roof with a hipped end. ridge: (axis, open end, hipped end)."""
    axis, o, h = ridge
    if axis == 'y':
        xm = (x0 + x1) / 2
        A, B = (xm, o, zr), (xm, h, zr)
        far = y1 if h > o else y0
        c0, c1 = (x0, far, ze), (x1, far, ze)
        s = [[(x1, o, ze), c1, B, A], [(x0, o, ze), c0, B, A], [c0, c1, B]]
    else:
        ym = (y0 + y1) / 2
        A, B = (o, ym, zr), (h, ym, zr)
        far = x1 if h > o else x0
        c0, c1 = (far, y0, ze), (far, y1, ze)
        s = [[(o, y0, ze), c0, B, A], [(o, y1, ze), c1, B, A], [c0, c1, B]]
    return battens(name, s, [(A, B), (B, c0), (B, c1)])


def crenellated(name, x0, x1, y0, y1, z0, z1, wallt=.085, deep=.15, notch=.075, gaps=2, w=.125, sides='xXyY'):
    o = box(name, x0, x1, y0, y1, z0, z1)
    cut(o, [box('p', x0 + wallt, x1 - wallt, y0 + wallt, y1 - wallt, z1 - deep, z1 + .1)])
    k = []
    for side in sides:
        lo, hi = (y0, y1) if side in 'xX' else (x0, x1)
        for i in range(gaps):
            u = lo + (hi - lo) * (i + .5 + (.12 if i == 0 else -.12 if i == gaps - 1 else 0)) / gaps
            a, b = u - w / 2, u + w / 2
            e = wallt + .02
            if side in 'xX':
                xx = (x0 - .02, x0 + e) if side == 'x' else (x1 - e, x1 + .02)
                k.append(box('n', *xx, a, b, z1 - notch, z1 + .1))
            else:
                yy = (y0 - .02, y0 + e) if side == 'y' else (y1 - e, y1 + .02)
                k.append(box('n', a, b, *yy, z1 - notch, z1 + .1))
    cut(o, k)
    return cap(o, z1 - deep - .02)


# ---------------------------------------------------------------- castle
def outer_walls():
    top = [t for _, t, _ in OUTER]
    base = [b for _, _, b in OUTER]
    T = {n: Vector(t) for n, t, _ in OUTER}
    neck = [tuple(Vector(t) - (Vector(b) - Vector(t)) * .28) for _, t, b in OUTER]
    # one closed skin: black skirt, battered wall, flared parapet
    skirt = offset(base, -.003)
    skirt[2:4] = base[2:4]
    low = [tuple(Vector(b) + (Vector(b) - Vector(q)) * .2) if 1 <= i <= 4 else k for i, (b, q, k) in enumerate(zip(base, neck, skirt))]
    for i in (0, 1, 4, 5):  # the front skirt board lies over the foot of the bastions
        skirt[i], low[i] = (skirt[i][0], -.128), (low[i][0], -.128)
    mid = lambda f: [tuple(Vector(b).lerp(Vector(q), f)) for b, q in zip(base, neck)]
    def flare(t, z0=1.14, z1=1.50):                                # soft outward curve below the battlement, photo 163355556
        ring = []
        for b, q, e in zip(base, neck, top):
            b, q, e = Vector(b), Vector(q), Vector(e)
            p, slope = b.lerp(q, z0 / 1.36), (q - b) * ((z1 - z0) / 1.36)
            ring.append(tuple(p * (2 * t ** 3 - 3 * t * t + 1) + slope * (t ** 3 - 2 * t * t + t) + e * (3 * t * t - 2 * t ** 3)))
        return ring, z0 + (z1 - z0) * t
    rings = [(low, -.30), (base, 0), (mid(.33), .45), (mid(.67), .91)] + [flare(i / 10) for i in range(11)] + [(top, None)]
    bm = bmesh.new()
    n = len(top)
    # the long walls twist between base and top, so split them finely to avoid creases
    cuts = [max(1, round((Vector(top[(i + 1) % n]) - Vector(top[i])).length / .3), 6) for i in range(n)]
    fine = lambda ring: [Vector(ring[i]).lerp(Vector(ring[(i + 1) % n]), j / cuts[i]) for i in range(n) for j in range(cuts[i])]
    tz = [TOP_Z.get(name, PARAPET) for name, *_ in OUTER]
    crest = [tz[i] + (tz[(i + 1) % n] - tz[i]) * j / cuts[i] for i in range(n) for j in range(cuts[i])]
    pz = [PAINT_Z.get(name, 0) for name, *_ in OUTER]
    line = [pz[i] + (pz[(i + 1) % n] - pz[i]) * j / cuts[i] for i in range(n) for j in range(cuts[i])]
    layers = [[bm.verts.new((*p, crest[k] if z is None else line[k] if z == 0 else z)) for k, p in enumerate(fine(ring))] for ring, z in rings]
    n = sum(cuts)
    bm.faces.new(layers[0][::-1])
    bm.faces.new(layers[-1])
    for a, b in zip(layers, layers[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('Outer walls')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat('WALL'))
    shell = bpy.data.objects.new('Outer walls', me)
    bpy.context.scene.collection.objects.link(shell)
    cut(shell, [prism('p', offset(top, .165), TERRACE, 3)])
    cut(shell, [box('p', -1.5, 3.6, 1.4, 5.3, -1, TERRACE + .1)])  # room for the courtyard
    # The paired arches at the foot of the gallery stair have dark reveals.
    cut(shell, [box('p', -4.115, -3.78, 1.97, 2.19, 1.279, 2.07)])
    # Clear the shell core behind the stair before cutting the parapet slots.
    cut(shell, [box('p', 3.104, 3.443, 5.23, 5.945, .692, 1.436)])
    ks = []
    for a, b, axis, notches, loops in CRENELS:
        p, q = T[a], T[b]
        d = (q - p).normalized()
        nrm = (d.y, -d.x)
        i = 'xy'.index(axis)

        def at(u):
            f = (u - p[i]) / (q[i] - p[i])
            return p.lerp(q, f)
        for u, dz in notches:
            g = at(u)
            m = Parts()  # crenel with a sill that slopes outwards
            m.solid([[(-.08, 1.545), (.20, 1.585), (.20, 1.9), (-.08, 1.9)]], lambda y, z, k: ((-.082, .082)[k], y, z), 'WALL')
            o = m.finish('n', 0)
            o.matrix_world = frame(g.x, g.y, dz, nrm)
            ks.append(o)
        for u, dz in loops:
            g = at(u)
            m = Parts()
            m.box(0, -.1, 1.44, .072, .4, .102)
            o = m.finish('l', 0)
            o.matrix_world = frame(g.x, g.y, dz, nrm)
            ks.append(o)
    for a, b in ARCH_HOLES:
        p, q = T[a], T[b]
        d = (q - p).normalized()
        g = p.lerp(q, .5)
        ks.append(arch_cutter(.21, .235, .30, frame(g.x, g.y, 1.335, (d.y, -d.x))))
    for f in (lambda: box('p', -.43, -.30, .4, .9, 1.66, 1.76), lambda: arch_cutter(.214, .204, .62, frame(.0323, .38, 1.423, (0, -1)))):
        ks.append(f())
    cut(shell, ks)
    cap(shell, 1.3)
    paint(shell, 'BASE', lambda p, n: p.z < .001 and not (abs(p.x) < 3.15 and -.08 < p.y < .62) and not (p.y < 0 and n.y < -.5))

    # deep black plinth under the middle and the gate side
    pl = prism('Plinth', [(-2.7, .56), (2.72, .56), (2.72, .6), (2.75, 6.42), (-2.70, 6.612), (-2.722, 5.60), (-2.6, .6)], -.70, -.05, 'BASE')
    cut(pl, [box('p', -1.5, 3.6, 1.4, 5.3, -.50, 1)])
    # front: paint line and skirt sag between the bastions
    m = Parts()
    # The pale face runs on under both bastions, down to a sloping paint line (F, FR, FL, F2).
    m.profile([(-3.11, -.47125), (-2.90, -.52), (3.10, -.52), (3.17, -.50207), (5.13, 0), (3.17, 0), (3.17, -.20), (1.98, -.20), (1.98, 0), (-2.16, 0), (-2.16, -.17), (-3.11, -.17), (-3.11, 0), (-5.14, 0)], -.132, .20)
    low = m.finish('Low front wall', 0)
    cut(low, [box('p', -.80, .60, -.3, .3, -.262, .2)])
    cap(low, -.25)
    m = Parts()
    m.profile([(-5.156, 0), (-5.156, -.28), (-3.22, -.79), (3.25, -.77), (5.146, -.28), (5.146, 0), (3.10, -.52), (-2.90, -.52)], -.144, .30, 'BASE')
    m.finish('Front skirt', .006)
    box('Moat floor', -3.0, 3.05, -.05, .6, -.6, -.285, 'BASE')
    for x, y in ((-3.9, 1), (3.9, 1), (4.1, 5.8), (0, 5.9), (-4.4, 3.6), (0, .8)):
        box('Foot', x - .35, x + .35, y - .35, y + .35, FLOOR, -.2, 'BASE')


def entrance():
    shell = bpy.data.objects['Outer walls']
    o = box('Gate wall', -.77, .48, .38, .60, -.45, 1.90)
    door = frame(-.11, .38, -.24, (0, -1))
    cut(o, [box('p', -.43, -.30, .3, .7, 1.66, 1.76), arch_cutter(.21, .2, .4, frame(.05, .38, 1.44, (0, -1))), arch_cutter(.47, .76, .158, door)])
    cap(o, 1.8)
    paint(o, 'BASE', lambda p, n: p.z < -.3 and abs(n.z) < .5)
    m = Parts()
    m.profile(c.arch(.47, .76), .150, .006, 'DARK')
    ring = c.arc(0, .525, .275, .275) + c.arc(0, .525, .235, .235, pi, 0)
    m.profile(ring, -.02, .05)
    m.finish('Inner gate arch', .003).matrix_world = door
    P = frame(-.105, .045, -.262, (0, -1)) @ Matrix.Diagonal((.725, .62, .755, 1))
    c.gate_portal().matrix_world = P
    gate_details.keystone().matrix_world = P
    R = frame(-.11, .38, .585, (0, -1)) @ Matrix.Diagonal((.81, .85, .86, 1))
    c.gate_relief().matrix_world = R
    gate_details.crown_band().matrix_world = R
    # threshold between the two gates
    box('Threshold', -.36, .15, -.14, .42, -.4, -.255, 'CAP')

    tree = BVHTree.FromPolygons([v.co for v in shell.data.vertices], [f.vertices for f in shell.data.polygons])
    for kind, x, z, s in (('title', 1.531, 1.206, .886), ('dates', 1.476, 1.086, .9)):  # follow the wall, vertex by vertex
        o = c.lettering(kind)
        for v in o.data.vertices:
            px, pz = x + v.co.x * s, z + v.co.z * s
            v.co = (px, tree.ray_cast(Vector((px, -2 + 2.2, pz)), Vector((0, 1, 0)))[0].y + v.co.y - .001, pz)
    put(c.lettering('signature'), 4.80, -.1015, .25, s=(.76, 1, 1.14), tilt=-.1215)
    # gate of no return on the battered +Y wall
    def gate(x, z):
        u = (2.76 - x) / 5.47
        return (6.40 + .20 * u) + (-.26 + .16 * u) * z / 1.36
    m = Parts()
    m.profile(c.arch(.41, .72), -.010, .04, 'NAVY')
    seam = Parts()  # the board joint that crosses the painted door
    xs = [-.203 + .0406 * i for i in range(11)]
    ys = [.402, .404, .403, .405, .404, .406, .403, .401, .403, .400, .401]
    seam.profile([(x, y - .0022) for x, y in zip(xs, ys)] + [(x, y + .0022) for x, y in zip(xs[::-1], ys[::-1])], -.012, -.009, 'CAP')
    # lay all three on the twisted wall, vertex by vertex
    for o, x, z, s, lift in ((seam.finish('gate seam', 0), .010, .10, 1, 0), (m.finish('Gate of No Return', 0), .010, .10, 1, 0), (c.lettering('gate'), .01, .935, .88, .006)):
        for v in o.data.vertices:
            px, pz = x - v.co.x * s, z + v.co.z * s
            v.co = (px, gate(px, pz) + lift - v.co.y, pz)


def ring_and_court():
    core = [box('Walk front', -.7, 3.93, 1.0, 1.638, COURT - .1, WALK), prism('Walk right', [(3.32, 1.0), (3.93, 1.0), (3.945, 1.63), (4.045, 5.0), (4.06, 5.83), (3.32, 5.83)], COURT - .1, WALK - .001), box('Walk gate side', -1.5, 3.93, 5.06, 5.83, COURT - .1, WALK - .002)]
    face = box('Walk front face', .70, 3.93, .93, 1.02, COURT - .1, WALK - .003)
    # its outer face runs from tower to tower and leans out at the foot (FR, 163731642)
    m = Parts()
    m.solid([[(-.04, 1.25), (.055, 1.25), (0, WALK - .004), (-.04, WALK - .004)]], lambda u, z, i: ((3.945, 4.045)[i] + u, (1.62, 5.02)[i], z), 'WALL')
    m.finish('Walk right foot', 0)
    cut(face, [box('p', 2.40, 2.64, .8, 1.1, 1.285, 1.74)])
    # 163553859: the stair, stepped reveal and corner door behind the keep.
    cut(core[0], [box('p', 2.09,2.32,1.47,1.7,.105,.515,'CAP'),
                  arch_cutter(.285,.46,.155,frame(2.685,1.638,.09,(0,1)),'DARK')])
    box('Niche sill',2.09,2.32,1.47,1.56,.1,.208,'CAP')
    for i in range(4):
        box('Court side stair',1.92+i*.104,2.025+i*.104,1.636,1.95,COURT-.01,COURT+.084*(i+1),'CAP')
    box('Side landing',2.336,2.89,1.636,1.95,COURT-.01,.09,'CAP')
    cut(core[0], [box('p', 2.40, 2.64, .9, 1.45, 1.285, 1.74)] + reveals('COURT-y'))
    # 163611393 shows daylight, the opposite shutter and the stair through
    # the tower return. C3 fixes the inner opening. Interpolate between sills.
    def tunnel(surveyed=False):
        m = Parts()
        profile = [(5.02,.715), (5.88,.715), (5.88,1.755), (5.02,1.127)]
        def corner(y,z,i):
            x = 3.12 + .08*(y-5.06)/.77 + .209*i
            return x, skew(x,y) if surveyed else y, z
        m.solid([profile],corner,'GROUT')
        return m.finish('Stair void',0)
    cut(core[2], [tunnel()] + reveals('COURT+y'))
    cut(core[1], [tunnel(True)])

    for i in range(8):
        y = 5.06 + i*.77/8
        x = 3.12 + .01*i
        box('Corner stair', x-.01, x+.225, y, y+.77/8, .70, .72+.56*i/8, 'CAP')
    # Carry the rear walkway over its surveyed offset to the hall sill (B).
    box('Hall threshold', -1.005, -.71, 4.99, 5.29, 1.738, 1.81, 'CAP')
    hole = lambda us, z=1.905: [(u, z, .092, .25, True) for u in us]
    front = [x - .724 for x in (.94, 1.16, 1.37, 1.59, 1.81, 2.03, 2.25, 2.88, 3.05)]
    wall('Outer arcade front', [(.70, .93), (3.25, .93)], .13, WALK, ARCADE + .05, {0: hole(front, 1.93) + [(2.52 - .724, 1.88, .22, .32, False)]})
    wall('Outer arcade right', [(3.944, 1.6), (4.046, 5.03)], .13, WALK, ARCADE, {0: [(y - 1.6, 1.905 - .033 * (y - 1.83), .092, .25, True) for y in (1.83, 2.09, 2.33, 2.60, 2.87, 3.13, 3.39, 3.65, 3.90, 4.18, 4.47, 4.74)]})
    ys = [x for x in (3.26, 3.01, 2.74, 2.47, 2.215, 1.945, 1.685, 1.43, 1.18, .925, .67, .41, .165, -.09, -.35, -.61)]
    wall('Outer arcade gate', [(3.47, 5.83), (-1.0, 5.83)], .13, WALK, ARCADE - .02, {0: [(3.47 - x, 1.91 + .011 * (3.47 - x), .08, .198, True) for x in ys]})
    pts = [(.70, 1.54), (2.89, 1.54), (3.45, 2.02), (3.45, 4.60), (2.93, 5.19), (-.66, 5.19)]
    holes = {0: hole([x - .70 for x in (.86, 1.14, 1.42, 1.70, 1.98, 2.26, 2.52, 2.76)]), 1: hole([.24, .50]),
             2: hole([y - 2.02 for y in (2.19, 2.44, 2.70, 2.96, 3.21, 3.47, 3.71, 3.97, 4.22, 4.46)]), 3: hole([.25, .54]),
             4: hole([2.93 - x for x in (2.87, 2.64, 2.393, 2.137, 1.881, 1.618, 1.355, 1.085, .815, .55, .29, .03, -.23, -.49)], 1.865)}
    wall('Inner arcade', pts, .13, WALK, ARCADE + .01, holes)
    # corner walls that carry the canted arcade over the square courtyard
    for a, b, k in (((2.80, 1.63), (3.33, 2.12), (3.33, 1.62)), ((3.33, 4.50), (2.82, 5.07), (3.33, 5.07))):
        lo = [tuple(Vector(k).lerp(Vector(q), .25)) for q in (a, k, b)]
        prism('Corner squinch', lo, 1.50, WALK - .004, 'WALL', [a, k, b])

    # joints between the floor boards, which the paint does not hide
    box('Floor joint', .15, 1.60, 3.994, 4.006, COURT, COURT + .0045, 'DARK')
    box('Floor joint', 1.594, 1.606, 1.64, 4.0, COURT, COURT + .0045, 'DARK')
    box('Courtyard floor', -.7, 3.4, 1.6, 5.1, COURT - .12, COURT - .02, 'GROUT')
    box('Stage', -.70, .15, 2.67, 4.29, COURT - .05, STAGE - .012)
    box('Stage back', -.70, -.28, 1.63, 5.07, COURT - .05, STAGE - .012)
    for y0, y1 in ((1.63, 2.675), (4.285, 5.07)):
        for i in range(5):
            x = -.29 + .087 * (i + 1)
            box('Court step', -.30, x, y0, y1, COURT - .05, STAGE - (STAGE - COURT) * (i + 1) / 6, 'CAP')
    put(c.balcony_stair(), -.655, 3.47, STAGE, (1, 0), s=(1.22, .86, 1.33))
    o = c.beehive_steps(.30, .37, treads=4)
    o.matrix_world = Matrix.Translation((-.655, 1.68, STAGE)) @ Matrix.Rotation(pi / 2, 4, 'Z')
    c.beehive_steps(.30, .506).matrix_world = Matrix.Translation((-.655, skew(-.655, 4.825), STAGE))
    o = box('Corner landing', -.67, -.355, 4.81, 5.07, STAGE - .02, .849)
    cap(cut(o, [arch_cutter(.182, .374, .255, frame(-.355, 4.938, STAGE, (1, 0)), 'DARK')]), .6)
    put(c.lettering('skull'), 1.073, 1.639, .264, (0, 1), s=(1.1, 1, 1.1))

    x0, x1, y0, y1, z1 = KEEP
    crenellated('Keep', x0, x1, y0, y1, COURT - .05, z1, .13, .11, .07, 3, .15, 'yYx')
    for y in (y0 + .035, y0 + .335, y1 - .335, y1 - .035):
        box('Keep strip', x0 - .055, x0 + .01, y - .035, y + .035, COURT, z1 - .09)
        for q in (y - .047, y + .035):
            box('Keep strip', x0 - .052, x0 - .044, q, q + .012, COURT, z1 - .10, 'ROOF')
    for y in (y0 + .19, y1 - .19):
        box('Keep step', x0 - .1, x0, y - .09, y + .09, COURT - .02, COURT + .07, 'CAP')


def buildings():
    w = box('Front wing', -1.55, .70, .97, 1.72, WALK - .02, 3.02)
    h = cut(box('Great hall', -1.55, -.66, 1.60, 5.02, COURT, 2.80), reveals('HALL+x', 'HALL+y', 'HALL-x'))
    # The two shadowed ends behind the stair and its intermediate landing
    # are visible in 163622155. The inside beyond them is unobserved.
    cut(h, [box('p', -.81, -.61, 3.355, 3.645, .637, 1.177, 'DARK'),
            box('p', -.82, -.61, 3.37, 3.62, .272, .508, 'DARK')])
    # 163526673: shallow paired rectangular incisions just clear of the west wing.
    # The photograph resolves the edges but not the depth or function.
    grooves = Parts()
    for y in (1.883, 1.987):
        for z in (1.515, 1.691):
            grooves.solid([rect(y, y+.072, z, z+.139),
                           rect(y+.009, y+.063, z+.009, z+.130)[::-1]],
                          lambda u, v, i: (-1.56+.019*i, u, v), 'WALL')
    cut(h, [grooves.finish('Panel grooves', 0)])
    v = box('West wing', -3.15, -1.5, 1.02, 1.87, TERRACE - .1, 2.95)
    m = Parts()
    m.solid([[(3.90, TERRACE - .1), (5.05, TERRACE - .1), (5.05, 2.89), (4.475, 3.19), (3.90, 2.89)]], lambda y, z, i: ((-3.2, -1.60)[i], y, z), 'WALL')
    g = cut(m.finish('North wing', 0), reveals('G+y') + [arch_cutter(.30, .46, .3, frame(x, 3.90, TERRACE, (0, -1))) for x in (-2.70, -2.28, -1.86)])
    # the round tower stands free of the wing, so its recesses stay open
    s = json.load(open(os.path.join(HERE, 'survey', 'shifts.json')))
    x, y, q, _ = ROUND
    d = Vector(s['round tower']) - Vector(s['north wing'])
    cut(g, [prism('p', [(x + d.x + (q - .02) * cos(a * pi / 36), y + d.y + (q - .02) * sin(a * pi / 36)) for a in range(72)], 0, 4)])
    i = cut(box('Lean-to block', -3.75, -3.17, 2.02, 4.6, TERRACE - .1, 2.79), reveals('I-y', only=0))
    # Pale mullions in 163553859. Recesses stop inside the timber.
    for y in (2.50,3.26):
        cut(i, [arch_cutter(.45,.535,.115,frame(-3.17,y,1.69,(1,0)))])
        for dy in (-.075,.075):
            box('Lean-to mullion',-3.29,-3.16,y+dy-.017,y+dy+.017,1.689,2.02)
        box('Lean-to rail',-3.29,-3.16,y-.224,y+.224,1.992,2.022)
    # box balcony on the west wing
    o = box('Box balcony', -3.19, -1.6, .63, 1.03, 2.60, 2.93)
    cap(cut(o, [box('p', -3.12, -1.5, .70, .99, 2.78, 3.2)]), 2.7)

    # octagonal tower with its tall back fin
    o = prism('Octagonal tower', OCTAGON, -.45, OCT_TOP)
    ins = offset(OCTAGON, .075)
    ins = [(x, y + (.2 if y > .8 else 0)) for x, y in ins]
    cut(o, [prism('p', ins, 2.97, 4)] + [arch_cutter(.19, .47, .158, frame(x, y, z, n), 'DARK') for x, y, z, n in ((-1.60, .85, 1.38, (-1, 0)), (-.64, .75, 1.42, (1, 0)))])
    cap(o, 2.9)
    paint(o, 'BASE', lambda p, n: p.z < -.3 and abs(n.z) < .5)
    cap(box('Tower fin', -1.60, -1.515, .96, 1.96, 2.60, OCT_TOP), 3)
    cap(box('Tower fin right', -.72, -.64, .96, 1.02, 2.90, OCT_TOP), 3)
    for i0, i1, w_ in ((1, 2, .19), (2, 3, .25), (3, 4, .19)):
        a, b = Vector(OCTAGON[i0]), Vector(OCTAGON[i1])
        d, g_ = (b - a).normalized(), (a + b) / 2
        for z in (2.10, 2.63):
            put(c.panel_window(w_, .30, seed=int(z * 10) + i0), g_.x, g_.y, z, (d.y, -d.x)).name = 'Octagonal window'
    put(c.arch_trim(.17, .46, .02, .012), -1.60, .85, 1.38, (-1, 0)).name = 'Tower side passage'
    put(c.arch_trim(.17, .46, .02, .012), -.64, .75, 1.42, (1, 0)).name = 'Tower side passage'

    for obj in bpy.context.scene.objects:
        if obj.name.startswith('Tower side passage'):
            paint(obj,'WALL',lambda p,n:p.y<.144)
    # roofs
    battens('Hall roof', *_hall_roof(), pitch=.163)
    hip('Front wing roof', -1.5, .83, .82, 1.90, 3.03, ('x', -1.50, .32), 3.29)
    hip('West wing roof', -3.24, -1.6, .83, 1.92, 2.96, ('x', -1.61, -2.82), 3.23)
    battens('North wing roof', [[(-2.95, 5.16, 2.88), (-1.54, 5.16, 2.88), (-1.54, 4.475, 3.24), (-2.95, 4.475, 3.24)], [(-2.95, 3.80, 2.88), (-1.54, 3.80, 2.88), (-1.54, 4.475, 3.24), (-2.95, 4.475, 3.24)]], [((-2.6, 4.475, 3.235), (-1.54, 4.475, 3.235))], pitch=.165)
    # C1 and L show rib ends on both eaves and a nearly level narrow roof.
    battens('Lean-to roof', [[(-3.79, 2.02, 2.86), (-3.79, 4.45, 2.86), (-3.06, 4.45, 2.832), (-3.06, 2.02, 2.832)]], [], .137)
    battens('Upper shed roof', [[(-4.60, 1.93, 2.32), (-4.60, 4.52, 2.33), (-3.76, 4.52, 2.72), (-3.78, 1.93, 2.71)], [(-4.60, 4.52, 2.33), (-4.60, 5.28, 2.34), (-3.62, 5.28, 2.82), (-3.76, 4.52, 2.72)]], [], .155, .036)
    battens('Lower shed roof', [[(-5.13, 2.66, 1.845), (-5.13, 5.32, 1.845), (-4.46, 5.32, 2.08), (-4.46, 2.66, 2.08)]], [], .148, .036)


def _hall_roof():
    e, r = 2.80, 3.04
    A, B = (-1.10, 1.45, r), (-1.10, 4.50, r)
    s = [[(-.53, 1.72, e), (-.53, 5.13, e), B, (-1.10, 1.72, r)], [(-1.66, 1.89, e), (-1.66, 5.13, e), B, (-1.10, 1.89, r)], [(-1.66, 5.13, e), (-.53, 5.13, e), B]]
    return s, [(A, B), (B, (-.53, 5.13, e)), (B, (-1.66, 5.13, e))]


def west_side():
    # warehouse with a sloped top under the lower shed roof
    m = Parts()
    m.solid([[(-5.05, -.12), (-4.48, -.12), (-4.48, 2.005), (-5.05, 1.80)]], lambda x, z, i: (x, (2.75, 5.30 - .045 * max(0, z))[i], z), 'WALL')
    cut(m.finish('Warehouse', 0), reveals('WARE-x'))
    for y, w in ((4.62, .27), (3.99, .33), (3.36, .23)):
        box('Warehouse sill', -5.075, -5.04, y - w / 2, y + w / 2, .862, .892, 'NAVY')
    box('Warehouse skirt', -5.062, -4.2, 2.738, 5.312, -.30, -.12, 'BASE')
    box('West link', -4.53, -4.11, 1.95, 2.8, 0, 1.72)
    box('West link skirt', -4.54, -3.9, 1.95, 2.8, -.28, 0, 'BASE')
    # gallery under the upper shed roof
    f = box('Gallery floor', -4.47, -4.09, 2.14, 5.20, 1.2, 1.71)
    cap(f, 1.69)
    e = box('Lean-to block end', -4.105, -3.75, 2.02, 2.15, TERRACE - .05, 2.47)
    cut(e, reveals('I-y', only=1))
    cap(box('Gallery parapet', -4.49, -4.40, 1.98, 5.20, 1.68, 2.03), 2.0)
    for y in (2.03, 2.87, 3.61, 4.40, 5.155):
        box('Gallery post', -4.49, -4.40, y - .045, y + .045, 1.9, 2.345)
    for y in (5.155,):
        box('Gallery end post', -4.14, -4.05, y - .045, y + .045, 1.2, 2.50)
    m = Parts()  # crossed railing on the tower side
    for a, b in (((-4.41, 1.74), (-4.13, 1.99)), ((-4.41, 1.99), (-4.13, 1.74))):
        t = .016
        m.solid([[(a[0], a[1] - t), (b[0], b[1] - t), (b[0], b[1] + t), (a[0], a[1] + t)]], lambda x, z, i: (x, 5.14 + .04 * i, z), 'WALL')
    m.box(-4.27, 5.13, 1.995, .30, .06, .04)
    m.finish('Crossed rail', .003)
    for i in range(6):  # white steps from the terrace
        top = 1.74 - .077 * i
        o = box('West step', -4.55, -4.12, 1.98 - .142 * (i + 1), 1.99 - .142 * i, TERRACE - .02 if i > 3 else top - .16, top)
        cap(o)

    # curved wall and the round tower
    arc = [(-2.71, 5.61), (-2.92, 5.71), (-3.15, 5.765), (-3.36, 5.775), (-3.56, 5.745), (-3.75, 5.66), (-3.93, 5.52), (-4.06, 5.36), (-4.16, 5.22), (-4.46, 5.21)]
    poly = (arc + [(-4.46, 4.6), (-2.70, 4.6)])
    o = prism('Curved wall', poly, 0, 1.79)
    cut(o, [prism('p', offset(poly, .11), .9, 3)])
    cap(o, 1.4)
    prism('Curved skirt', offset(poly, -.012), -.27, 0, 'BASE')
    x, y, r, z1 = ROUND
    N = 72
    circ = lambda q: [(x + q * cos(2 * pi * i / N), y + q * sin(2 * pi * i / N)) for i in range(N)]
    o = prism('Round tower', circ(r), .8, z1)
    win = [(AT, 100, 2.92, .14, .31), (AT, 154, 2.90, .14, .31), (AT, 99, 2.02, .28, .45), (AT, 157, 2.02, .23, .42), (P_, 74, 2.60, .26, .27), (P_, 165, 2.66, .26, .22)]
    ks = [prism('p', circ(r - .06), z1 - .07, z1 + .1)]
    spots = []
    for kind, a, z, w, h in win:
        a = a * pi / 180
        n = (cos(a), sin(a))
        M = frame(x + (r - .012) * n[0], y + (r - .012) * n[1], z, n)
        spots.append((kind, M, w, h))
        if kind == AT:
            ks.append(arch_cutter(w + .02, h + .01, .158, M, 'DARK'))
        else:
            pane=box('p',-w*.5,w*.5,-.065,.104,0,h,'DARK')
            pane.matrix_world=M
            ks.append(pane)
    cut(o, ks[:1])
    cut(o, ks[1:])
    cap(o, 3.3)
    for kind, M, w, h in spots:
        o = c.arch_trim(w, h, .035, .035) if kind == AT else c.panel_window(w, h)
        o.matrix_world, o.name = (M if kind==AT else M @ Matrix.Translation((0,.093,0))), 'Round tower window'

    # Paved sill between the bridge parapet and the north wing (B and BL).
    for x in (-2.474,-2.2):
        box('Bridge support',x,x+.108,5.065,5.24,1.279,1.541)
    box('Bridge sill', -2.48,-2.09,5.065,5.249,1.54,1.596,'GROUT')
    # Keep a dark stop at the unobserved end of each recess. In both photos
    # (163548188 and 163649378) painted paving continues inside the opening.
    for name,x,y,z,sign in [('North wing',-2.175,5.05,1.555,-1),('Lean-to',-3.48,2.02,1.29,1)]:
        box(name+' inner sill',x-.18,x+.18,min(y,y+sign*.405),max(y,y+sign*.405),z-.026,z+.002,'GROUT')
        pavement=Parts()
        for j in range(4):
            for k in range(2):
                a,b=x-.155+.157*k+.014*(j%2),y+sign*(j*.096+.012)
                pavement.flat([(a,b),(a+.09,b-.006),(a+.124,b+sign*.049),(a+.058,b+sign*.078),(a+.009,b+sign*.055)],
                              z+.002,.004,('STONE_YELLOW','STONE_PINK','STONE_MAROON')[(j+k)%3])
        pavement.finish(name+' painted sill',0)
    for x,y,colour in [(-2.41,5.18,'PINK'),(-2.26,5.158,'YELLOW'),(-2.15,5.20,'MAROON')]:
        m=Parts()
        m.flat([(x-.05,y-.015),(x-.024,y+.031),(x+.048,y+.027),(x+.05,y-.013),(x+.007,y-.042)],
               1.596,.004,'STONE_'+colour)
        m.finish('Bridge paving',0)

    # scrolled wall between the bastion and the tower
    m = Parts()
    outer = [(6.06, 1.50), (6.04, 1.69), (5.92, 1.73), (5.85, 1.84), (5.82, 1.98), (5.79, 2.12), (5.72, 2.22), (5.60, 2.29), (5.46, 2.30), (5.32, 2.24), (5.21, 2.12), (5.15, 1.96), (5.13, 1.75), (5.13, 1.60)]
    inner = [(5.22, 1.60), (5.23, 1.78), (5.28, 1.95), (5.38, 2.06), (5.50, 2.09), (5.60, 2.03), (5.65, 1.91), (5.67, 1.50)]
    m.solid([outer + inner], lambda yy, z, i: ((-2.70, -2.52)[i], yy, z), 'WALL')
    cap(m.finish('Scrolled wall', .006), 1.6)
    put(c.arched_bridge(.58, .46, .07), -2.28, 5.305, TERRACE, (0, 1))


def front_stair():
    """Grey timber stair from the arcade opening down to the right bastion, through surveyed post positions."""
    m = Parts()
    C = 'CAP'

    def slab(poly, z, th=.03):
        m.solid([poly], lambda x, y, i: (x, y, z - th * i), C)
    top_l, top_r, mid_l, mid_r = (2.42, .70), (2.71, .87), (2.90, .425), (3.10, .62)
    slab([(2.31, .74), top_l, top_r, (2.71, 1.0), (2.31, 1.0)], 1.84, .045)
    slab([mid_l, (3.05, .34), (3.27, .49), mid_r], 1.49)
    c.lower_stair()

    def flight(a, b, za, zb):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        n = Vector((-d.y, d.x)) * .016
        L = (b - a).length
        m.solid([[(0, za - .05), (L, zb - .05), (L, zb + .035), (0, za + .035)]], lambda u, z, i: (*(a + d * u + n * (2 * i - 1)), z), C)
    flight(top_l, mid_l, 1.82, 1.49)
    flight(top_r, mid_r, 1.82, 1.49)
    L0, L1, R0, R1 = map(Vector, (top_l, mid_l, top_r, mid_r))
    for i in range(5):
        f = (i + .45) / 5
        g = f + .13
        slab([L0.lerp(L1, f), L0.lerp(L1, g), R0.lerp(R1, g), R0.lerp(R1, f)], 1.84 - .35 * (i + 1) / 5.6)
    for x, y, z, top in ((2.32, .87, 1.72, 2.20), (2.42, .69, 1.70, 2.20), (2.73, .88, 1.76, 2.21), (2.89, .42, 1.30, 1.95), (3.04, .33, 1.30, 1.95), (3.12, .63, 1.30, 1.94), (3.28, .48, 1.30, 1.95), (3.60, .41, 1.28, 1.71), (3.59, .19, 1.28, 1.70)):
        k = .027
        m.profile([(x - k, z), (x + k, z), (x + k, top - .035), (x + .011, top), (x - .011, top), (x - k, top - .035)], y - k, 2 * k)
    m.finish('Front stair', .004)
    box('Doorway shade', 2.40, 2.64, 1.44, 1.46, 1.28, 1.75, 'DARK')


def build_castle():
    before = set(bpy.data.objects)
    outer_walls()
    entrance()
    ring_and_court()
    buildings()
    west_side()
    for k, (x0, x1, y0, y1, z1) in TOWERS.items():
        crenellated('Tower ' + k, x0, x1, y0, y1, 1.2, z1)
    joinery()
    front_stair()
    for o in set(bpy.data.objects) - before:
        if o.name.startswith(SKEWED):
            bpy.context.view_layer.update()
            back = o.matrix_world.inverted()
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                rise = .0127 * (3.47 - w.x) if o.name.startswith('Outer arcade gate') and w.z > ARCADE - .021 else 0
                v.co = back @ Vector((w.x, skew(w.x, w.y), w.z + rise))
    # small part moves found by comparing with the photos, see survey/refine.py
    path = os.path.join(HERE, 'survey', 'shifts.json')
    shifts = json.load(open(path)) if os.path.exists(path) else {}
    for o in set(bpy.data.objects) - before:
        if group(o.name) in shifts:
            o.matrix_world = Matrix.Translation(shifts[group(o.name)]) @ o.matrix_world
    # Surveyed patches already include skew and registration in world XY.
    from paving_data import AREAS
    for area in AREAS:
        patch = c.traced_paving(area)
        if area == 'Stage paving':
            patch.location.z = STAGE - AREAS[area][0]
    col = bpy.data.collections.new('Castle')
    bpy.context.scene.collection.children.link(col)
    for o in set(bpy.data.objects) - before:
        for q in o.users_collection:
            q.objects.unlink(o)
        col.objects.link(o)
        soften(o)
    return col


def soften(o):
    """Small rounded edges on the masonry, so enamel highlights run along them."""
    names = {'Outer walls', 'Gate wall', 'Inner arcade', 'Keep', 'Round tower', 'Octagonal tower', 'Curved wall', 'Warehouse', 'Box balcony'}
    plain = o.name.split('.')[0]
    if plain.endswith('painted sill'):
        return
    if plain in names or plain.startswith(('Tower', 'Outer arcade', 'Gallery', 'Stage', 'Court step', 'West step', 'Front wing', 'Great hall', 'West wing', 'North wing', 'Lean-to block', 'Corner landing', 'Walk ')) and 'roof' not in plain and 'paving' not in plain and 'passage' not in plain:
        b = o.modifiers.new('Edges', 'BEVEL')
        b.width, b.segments, b.limit_method, b.angle_limit = .002 if plain == 'Great hall' else .005 if 'arcade' in plain else .008, 2, 'ANGLE', .6
        b.harden_normals = plain == 'Outer walls'
    if plain in ('Outer arcade gate', 'Outer arcade front', 'Outer arcade right'):
        # Coalesce coincident bevel vertices at pointed arch tips.
        o.modifiers.new('Arch seams', 'WELD').merge_threshold = .00001
    if plain in ('Round tower', 'Curved wall', 'Outer portal', 'Outer walls'):
        for f in o.data.polygons:
            f.use_smooth = True
        o.data.set_sharp_from_angle(angle=.12 if plain == 'Outer walls' else .6)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build_castle()
    dg = bpy.context.evaluated_depsgraph_get()
    print('objects', len(bpy.data.objects), 'triangles', sum(len(o.evaluated_get(dg).data.loop_triangles) for o in bpy.data.objects if o.type == 'MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'castle.blend'))
