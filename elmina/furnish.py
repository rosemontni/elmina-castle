"""The castle as it may have looked in the 1770s: things added to model B as a layer of their own (owner: Claude).
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/furnish.py -- OUTDIR [picture ...] [--draft]
Sizes in metres in the frame of plan.py. Every object carries two notes: `mark` and `about`.
  mark E recorded at Elmina, W recorded elsewhere on the coast or for the company, I imagined
Sources, with links, are in FURNISHINGS.md. Guns stand only at openings that the model has; the other guns of 1774 wait for the walls.
"""
import json
import os
import sys
from math import atan2, cos, hypot, pi, radians, sin
from random import Random

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'lib')]
sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Vector

from plan import ROUND, ROUND_TOP

K = 1 / 7
LAYER = 'Furnishings 1770s'
LIGHT = 1                                                           # above 1 for the browser: fewer sides on round things

# Guns at the openings of the model, from the three gun sheets of 1774 (VEL0779C, E and G): sheet and number, metal (M bronze, I iron),
# weight of the shot in pounds, opening x, y, floor, sill, direction out. Matched in order along each wall, one gun to one opening.
GUNS = json.load(open(os.path.join(HERE, 'guns.json'))) if os.path.exists(os.path.join(HERE, 'guns.json')) else []


# ---------------------------------------------------------------- shapes, in metres
class Shape:
    def __init__(self):
        self.v, self.f, self.m, self.names = [], [], [], []

    def add(self, vs, fs, mat, at=Matrix()):
        n = len(self.v)
        if mat not in self.names:
            self.names.append(mat)
        k = self.names.index(mat)
        self.v += [tuple(at @ Vector(p)) for p in vs]
        self.f += [tuple(n + i for i in f) for f in fs]
        self.m += [k] * len(fs)

    def rings(self, rows, mat, at=Matrix(), closed=True, ends=True):
        """Skin through rings of equal length."""
        w = len(rows[0])
        fs = [(j * w + i, j * w + (i + 1) % w, (j + 1) * w + (i + 1) % w, (j + 1) * w + i) for j in range(len(rows) - 1) for i in range(w if closed else w - 1)]
        if ends:
            fs += [tuple(range(w))[::-1], tuple((len(rows) - 1) * w + i for i in range(w))]
        self.add([p for r in rows for p in r], fs, mat, at)

    def turned(self, rows, mat, at=Matrix(), n=28, ends=True):
        """Lathe about x; rows of (x, radius)."""
        n = max(min(n, 8), n // LIGHT)
        self.rings([[(x, r * cos(2 * pi * i / n), r * sin(2 * pi * i / n)) for i in range(n)] for x, r in rows], mat, at, True, ends)

    def tube(self, pts, r, mat, at=Matrix(), n=8):
        pts, rows, n = [Vector(p) for p in pts], [], max(min(n, 4), n // LIGHT)
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
            b, q = d.cross(a), r[i] if isinstance(r, (list, tuple)) else r
            rows.append([tuple(p + a * q * cos(2 * pi * k / n) + b * q * sin(2 * pi * k / n)) for k in range(n)])
        self.rings(rows, mat, at)

    def slab(self, outline, y0, y1, mat, at=Matrix()):
        """Board: outline in (x, z), from y0 to y1."""
        self.rings([[(x, y, z) for x, z in outline] for y in (y0, y1)], mat, at)

    def done(self, name, mark, about, smooth=35):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x * K, y * K, z * K) for x, y, z in self.v], [], self.f)
        for n in self.names:
            me.materials.append(paint(n))
        me.polygons.foreach_set('material_index', self.m)
        me.update()
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=radians(smooth))
        me['mark'], me['about'] = mark, about
        return me


PAINTS = {  # two colours, metallic, roughness, size of the grain, stretch along x, bump
    'BRONZE': ((.055, .075, .050), (.200, .135, .060), .75, .48, 3, 1, .15),
    'IRON': ((.010, .010, .011), (.050, .036, .028), .55, .55, 5, 1, .35),
    'OAK': ((.060, .034, .018), (.165, .105, .060), 0, .78, 5, .12, .5),
    'STRAP': ((.012, .012, .013), (.060, .040, .030), .5, .6, 6, 1, .3),
    'MAST': ((.150, .088, .044), (.270, .175, .095), 0, .62, 4, .06, .3),
    'ROPE': ((.150, .110, .065), (.260, .205, .130), 0, .95, 30, 1, .05),
    'DUGOUT': ((.055, .036, .024), (.190, .130, .085), 0, .82, 3, .10, .05),
    'DUGOUT_IN': ((.120, .078, .046), (.270, .190, .120), 0, .85, 4, .12, .05),
    'PADDLE': ((.180, .115, .062), (.300, .205, .120), 0, .7, 6, .1, .3),
    'TOWN_WALL': ((.235, .165, .105), (.400, .300, .205), 0, .95, .8, 1, .5),
    'TOWN_WASH': ((.430, .390, .320), (.600, .565, .490), 0, .95, .8, 1, .4),
    'THATCH': ((.120, .090, .058), (.270, .215, .145), 0, 1, 7, .5, 1),
    'PALM_TRUNK': ((.120, .095, .070), (.240, .200, .155), 0, .95, 6, 1, .05),
    'PALM_LEAF': ((.030, .055, .012), (.085, .120, .028), 0, .55, 4, 1, .1),
    'EARTH': ((.300, .205, .122), (.400, .285, .175), 0, 1, 1.2, 1, .5),
    'RUBBLE': ((.150, .120, .090), (.330, .280, .215), 0, .95, 1.6, 1, .8),
    'LIME': ((.42, .40, .35), (.66, .64, .58), 0, .9, .35, 1, .3),
    'DARKNESS': ((.01, .01, .012), (.02, .02, .022), 0, .9, 1, 1, 0),
    'HULL': ((.022, .015, .011), (.060, .040, .026), 0, .6, 2, .05, .4),
    'HULL_BAND': ((.260, .170, .060), (.360, .245, .100), 0, .6, 2, .05, .3),
    'SAIL': ((.420, .370, .290), (.560, .510, .420), 0, .9, 3, 1, .3),
    'DECK': ((.200, .150, .100), (.300, .240, .170), 0, .8, 3, .06, .3),
}


def paint(name):
    m = bpy.data.materials.get('F_' + name)
    if m:
        return m
    a, b, metal, rough, size, along, bump = PAINTS[name]
    m = bpy.data.materials.new('F_' + name)
    m.use_nodes = True
    m.diffuse_color = (*b, 1)
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = metal, rough
    co, mp, t, r, bp, inf, add = (N(k) for k in ('ShaderNodeTexCoord', 'ShaderNodeMapping', 'ShaderNodeTexNoise', 'ShaderNodeValToRGB', 'ShaderNodeBump', 'ShaderNodeObjectInfo', 'ShaderNodeVectorMath'))
    mp.inputs['Scale'].default_value = (size / K * along, size / K, size / K)
    L(co.outputs['Object'], add.inputs[0]); L(inf.outputs['Random'], add.inputs[1]); L(add.outputs[0], mp.inputs['Vector']); L(mp.outputs[0], t.inputs['Vector'])
    t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 1, 8
    e = r.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = .35, .66, (*a, 1), (*b, 1)
    L(t.outputs[0], r.inputs[0]); L(r.outputs[0], p.inputs['Base Color'])
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = bump, .006 * K
    L(t.outputs[0], bp.inputs['Height']); L(bp.outputs[0], p.inputs['Normal'])
    return m


def layer():
    c = bpy.data.collections.get(LAYER)
    if not c:
        c = bpy.data.collections.new(LAYER)
        bpy.context.scene.collection.children.link(c)
    return c


def stand(me, x, y, z, turn=0, tilt=(0, 0), s=1, name=None):
    o = bpy.data.objects.new(name or me.name, me)
    o.matrix_world = Matrix.Translation(Vector((x, y, z)) * K) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'Y') @ Matrix.Rotation(tilt[1], 4, 'X') @ Matrix.Scale(s, 4)
    o['mark'], o['about'], o['level'] = me['mark'], me['about'], 'furnishings'
    layer().objects.link(o)
    return o


# ---------------------------------------------------------------- cannon
def gun(pounds, metal, sill):
    """Muzzle-loading gun on a low ship's carriage. Origin on the floor under the trunnions, muzzle towards +x.
    Bore from the weight of an iron ball; a 12-pounder is 2.4 m long after a model of about 1800, the others in proportion (I)."""
    name = 'Gun %d-pounder %s %d' % (pounds, 'bronze' if metal == 'M' else 'iron', round(sill * 100))
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    d = .1157 * (pounds / 12) ** (1 / 3) * 1.04                   # bore
    L, r = 2.4 * (pounds / 12) ** .32, d / 2
    skin = 'BRONZE' if metal == 'M' else 'IRON'
    q = 1 if metal == 'M' else 1.12                                 # iron guns are thicker
    a, z = -.43 * L, max(sill + .12 + r * 2.4, .52 + 1.9 * d)       # breech behind the trunnions; height of the bore, clear of the sill
    s = Shape()
    x = lambda t: a + t * L
    rows = [(x(0) - d * 1.55, 0), (x(0) - d * 1.5, r * .55), (x(0) - d * 1.25, r * .95), (x(0) - d * .95, r * .8), (x(0) - d * .75, r * .5), (x(0) - d * .55, r * .55), (x(0) - d * .35, r * 1.4), (x(0) - d * .1, r * 2.5 * q),
            (x(0), r * 2.95 * q), (x(.018), r * 2.95 * q), (x(.024), r * 2.72 * q), (x(.10), r * 2.68 * q), (x(.104), r * 2.8 * q), (x(.116), r * 2.8 * q), (x(.12), r * 2.66 * q),
            (x(.285), r * 2.55 * q), (x(.29), r * 2.68 * q), (x(.305), r * 2.68 * q), (x(.31), r * 2.4 * q), (x(.50), r * 2.25 * q), (x(.505), r * 2.36 * q), (x(.52), r * 2.36 * q), (x(.525), r * 2.08 * q),
            (x(.86), r * 1.68 * q), (x(.865), r * 1.82 * q), (x(.878), r * 1.82 * q), (x(.883), r * 1.68 * q), (x(.93), r * 1.78 * q), (x(.965), r * 2.12 * q), (x(.985), r * 2.2 * q), (x(1), r * 2.0 * q), (x(1), r), (x(.8), r * .98)]
    up = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(radians(-.6), 4, 'Y')
    s.turned(rows, skin, up, 32, False)
    s.turned([(x(.8), r * .98), (x(.8) + .001, .001)], 'IRON', up, 32, False)
    w = r * 2.35 * q + .012                                         # half the space between the cheeks
    t = max(.055, d * .85)                                          # their thickness
    s.turned([(-w - t * 1.05, d * .47), (w + t * 1.05, d * .47)], skin, up @ Matrix.Translation((0, 0, -r * .5)) @ Matrix.Rotation(pi / 2, 4, 'Z'), 20)
    if metal == 'M':                                                # two handles over the balance
        for e in (-1, 1):
            s.tube([(x(.33) + .13 * L * k / 8, e * r * .95, r * 1.95 + r * 1.15 * sin(pi * k / 8)) for k in range(9)], r * .22, skin, up)
    front, rear = d * 1.9, a - d * .2
    R1, R2 = max(.10, d * 1.35), max(.085, d * 1.15)                 # wheels, the front pair larger
    top = z - r * .5
    foot = R2 * .95
    H = top - foot
    cheek = [(front, foot + .02), (front, top - d * .25), (front - d * .55, top + d * .12), (d * .62, top + d * .12)] + [(d * .5 * cos(b), top + 0 - d * .5 * sin(b)) for b in (pi * k / 8 for k in range(1, 8))] + [(-d * .62, top + d * .12), (-d * 1.6, top + d * .1)]
    n = 4
    x0 = -d * 1.6
    for k in range(n):                                              # the steps behind
        xa = x0 + (rear - x0) * (k + 1) / n
        cheek += [(x0 + (rear - x0) * k / n - .001, top - H * .60 * (k + .55) / n), (xa, top - H * .60 * (k + .55) / n)]
    cheek += [(rear, foot + .02), (rear + d * 1.6, foot + .02), (rear + d * 2.2, foot + H * .16), (front - d * 2.6, foot + H * .16), (front - d * 2.0, foot + .02)]
    for e in (-1, 1):
        s.slab(cheek, e * w, e * (w + t), 'OAK')
        for px in (front - d * .5, -d * 1.25, x0 + (rear - x0) * .62):   # bolts through the cheeks
            s.turned([(e * (w + t), d * .16), (e * (w + t + .012), d * .16), (e * (w + t + .018), d * .08)], 'STRAP', Matrix.Translation((px, 0, foot + H * .38)) @ Matrix.Rotation(pi / 2, 4, 'Z'), 10)
        s.slab([(-d * .95, top + d * .10), (-d * .62, top + d * .10)] + [(-d * .56 * cos(b), top + d * .56 * sin(b)) for b in (pi * k / 10 for k in range(11))] + [(d * .95, top + d * .10), (d * .95, top + d * .17)]
               + [(d * .66 * cos(b), top + d * .66 * sin(b)) for b in (.27 + (pi - .54) * k / 10 for k in range(11))] + [(-d * .95, top + d * .17)], e * (w + t * .12), e * (w + t * .88), 'STRAP')      # iron over the trunnion
    for px, R in ((front - d * 1.0, R1), (rear + d * .8, R2)):
        side = Matrix.Translation((px, 0, R)) @ Matrix.Rotation(pi / 2, 4, 'Z')
        s.slab([(px - R * .62, foot - R * .1), (px + R * .62, foot - R * .1), (px + R * .62, foot + R * .75), (px - R * .62, foot + R * .75)], -w - t * .9, w + t * .9, 'OAK')
        s.turned([(-w - t - R * .95, R * .36), (w + t + R * .95, R * .36)], 'OAK', side, 16)
        for e in (-1, 1):
            p, u = e * (w + t + .012), e * R * .62
            s.turned([(p, R * .93), (p + u * .06, R), (p + u * .94, R), (p + u, R * .93)], 'OAK', side, 28)
            s.tube([(px + .0, p + u * 1.18, R + R * .46), (px, p + u * 1.18, R - R * .46)], R * .06, 'STRAP')
    s.slab([(rear + d * .2, foot + H * .26), (-d * 1.7, foot + H * .26), (-d * 1.7, foot + H * .26 + .05), (rear + d * .2, foot + H * .26 + .05)], -w, w, 'OAK')      # bed
    low = z - r * 2.7 * q
    s.slab([(a - d * .3, foot + H * .26 + .05), (a + d * 3.2, foot + H * .26 + .05), (a + d * 3.2, foot + H * .26 + .08), (a - d * .1, low + .005), (a - d * .3, low + .005)], -w * .5, w * .5, 'OAK')      # wedge under the breech
    return s.done(name, 'E', '%d-pounder, %s, recorded in 1774 (gun sheets VEL0779). The sea walls were rebuilt up to 6 m further out in 1782 and 1783, so the guns there stand at the later wall. Low carriages with small wheels were ordered in 1715. Shape after guns of about 1800 (I).' % (pounds, 'bronze' if metal == 'M' else 'iron'))


def shot(pounds):
    name = 'Shot %d-pounder' % pounds
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    r, s = .1157 * (pounds / 12) ** (1 / 3) / 2, Shape()
    for lv in range(4):
        n = 4 - lv
        for i in range(n):
            for j in range(n):
                s.turned([(r * -cos(pi * k / 8), max(1e-4, r * sin(pi * k / 8))) for k in range(9)], 'IRON', Matrix.Translation(((i - (n - 1) / 2) * 2 * r, (j - (n - 1) / 2) * 2 * r, r + lv * r * 1.414)), 12, False)
    return s.done(name, 'I', 'Iron balls beside the gun. 3,000 lay in the castle in 1645; where they lay is imagined.')


def cannon():
    rng = Random(1774)
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()

    def floor(x, y, z):                                             # top of the paving
        hit, p, *_ = sc.ray_cast(dg, Vector((x, y, z + .9)) * K, Vector((0, 0, -1)), distance=1.4 * K)
        return p.z / K if hit else z
    for g in GUNS:
        x, y, n = g['x'], g['y'], Vector(g['out']).normalized()
        me = gun(g['shot'], g['metal'], g['sill'])
        d = .1157 * (g['shot'] / 12) ** (1 / 3) * 1.04
        back = g['thick'] + d * 1.9 + .12 + rng.uniform(0, .12)     # front of the carriage stands clear of the wall
        turn = atan2(n.y, n.x) + radians(rng.uniform(-1.2, 1.2))
        a, b = x - n.x * back, y - n.y * back
        stand(me, a, b, max(floor(a + n.x * u, b + n.y * u, g['z']) for u in (-.8, -.4, 0)), turn, name='Gun ' + g['no'])
        if g['shot'] >= 6 or rng.random() < .4:
            side = Vector((-n.y, n.x)) * rng.choice((-1, 1)) * (.95 + d)
            p = Vector((x, y)) - n * (g['thick'] + .45) + side
            stand(shot(g['shot']), p.x, p.y, floor(p.x, p.y, g['z']), turn, name='Shot ' + g['no'])


def powder():
    """A chest for cartridges, a leather bucket and a rammer on two rests, at each battery."""
    s = Shape()
    s.slab([(-.55, .08), (.55, .08), (.55, .55), (-.55, .55)], -.28, .28, 'OAK')
    s.slab([(-.59, .55), (.59, .55), (.5, .66), (-.5, .66)], -.32, .32, 'OAK')
    for x in (-.4, .4):
        s.slab([(x - .05, 0), (x + .05, 0), (x + .05, .08), (x - .05, .08)], -.27, .27, 'OAK')
        s.slab([(x - .02, .1), (x + .02, .1), (x + .02, .6), (x - .02, .6)], -.29, .29, 'STRAP')
    me = s.done('Cartridge chest', 'I', 'Chest for the cartridges and tools of the battery. In 1774 the powder itself lay in a store inside the castle. The chest and its place are imagined.')
    t = Shape()
    for x in (-1.0, 1.0):
        for e in (-1, 1):
            t.tube([(x, e * .22, 0), (x, -e * .08, .72)], .028, 'OAK')
    for y, z in ((-.03, .59), (.05, .60)):
        t.tube([(-1.5, y, z), (1.45, y, z)], .024, 'MAST')
        t.turned([(-1.62, .055), (-1.4, .055)], 'MAST', Matrix.Translation((0, y, z)), 12)
        t.turned([(1.35, .06), (1.7, .06)], 'SAIL', Matrix.Translation((0, y, z)), 12)
    rest = t.done('Gun tools', 'I', 'Sponges and rammers for the guns, imagined. Tools of this kind are in Dutch gunnery books.')
    for x, y, z, a in ((54.6, -9.4, 5.3, 0), (64.0, -4.2, 5.3, pi / 2), (57.2, 31.4, 5.3, 0), (-61.5, 32.0, .9, .13), (-38.6, 28.9, .9, 0), (-34.6, -13.4, 7.6, .16), (-20.4, 27.8, 4.6, 0)):
        stand(me, x, y, z + .02, a)
        stand(rest, x + 2.4 * cos(a), y + 2.4 * sin(a), z + .02, a)


# ---------------------------------------------------------------- flag
DECK = None
FLAG = (9.0, 6.0)                                                   # "very large" in the prints; the size is I
MAST = 17.5


def flag_cloth(phase=0.0, sag=1.0):
    """A flag in a steady sea wind: waves run along the cloth towards the free end, which hangs a little. The cloth keeps its length along the wind."""
    nx, nz = 96 // LIGHT, 48 // LIGHT
    vs = []
    for j in range(nz + 1):
        v, x, y, z = j / nz, 0.0, 0.0, 0.0
        for i in range(nx + 1):
            u = i / nx
            vs.append((x, y, FLAG[1] * v + z))
            grow = min(1, u * 3.2) * (.62 + .38 * u)
            t = 2 * pi * (2.05 * u ** 1.12 - .42 * v) - phase
            side = grow * (.86 * sin(t) + .30 * sin(2.3 * t + 1.1 + 2.2 * v) + .10 * sin(5.1 * t + 3 * v)) + .10 * sin(2 * pi * v + phase)
            drop = -sag * (.10 + .20 * u + .30 * u * u * (.35 + .65 * v)) + .10 * grow * sin(t + 1.3)
            d = FLAG[0] / nx
            x, y, z = x + d * cos(side) * cos(drop), y + d * sin(side) * cos(drop), z + d * sin(drop)
    return nx, nz, vs


def cloth_paint(name, rgb):
    m = bpy.data.materials.get('F_' + name) or bpy.data.materials.new('F_' + name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    N, L = m.node_tree.nodes.new, m.node_tree.links.new
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = (*rgb, 1), .92
    thin, mix = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader')      # sun through the bunting
    thin.inputs[0].default_value, mix.inputs[0].default_value = (*rgb, 1), .35
    out = next(n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
    L(p.outputs[0], mix.inputs[1]); L(thin.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
    return m


def flag_mesh(name, phase, sag=1.0):
    nx, nz, vs = flag_cloth(phase, sag)
    w = nx + 1
    me = bpy.data.meshes.new(name)
    me.from_pydata([(a * K, b * K, c * K) for a, b, c in vs], [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nz) for i in range(nx)])
    for n, rgb in (('FLAG_BLUE', (.026, .050, .125)), ('FLAG_WHITE', (.56, .51, .42)), ('FLAG_RED', (.235, .030, .024))):
        me.materials.append(cloth_paint(n, rgb))
    me.polygons.foreach_set('material_index', [j * 3 // nz for j in range(nz) for i in range(nx)])
    me.shade_smooth()
    me['mark'], me['about'] = 'E', 'A very large flag of three stripes in prints of 1704 to 1747. Red, white and blue are the colours recorded for Dutch ships of 1715 (W).'
    return me


def flag():
    x, y, z = ROUND[0], ROUND[1], ROUND_TOP - .8
    s = Shape()
    rows = [(0, .17), (1.5, .17), (MAST * .55, .135), (MAST - .25, .075), (MAST - .2, .15), (MAST - .12, .17), (MAST - .04, .12), (MAST, .001)]
    s.turned(rows, 'MAST', Matrix.Rotation(-pi / 2, 4, 'Y'), 18)
    for h in (.25, 1.3):                                            # two frames hold its foot
        for turn in (0, pi / 2):
            s.slab([(-1.05, h), (1.05, h), (1.05, h + .16), (-1.05, h + .16)], -.29, -.17, 'OAK', Matrix.Rotation(turn, 4, 'Z'))
            s.slab([(-1.05, h), (1.05, h), (1.05, h + .16), (-1.05, h + .16)], .17, .29, 'OAK', Matrix.Rotation(turn, 4, 'Z'))
    wind = radians(78)                                              # wind from the sea in the south-west, across the castle
    dx, dy = cos(wind), sin(wind)
    for e in (.13, .17):
        s.tube([(dx * e, dy * e, .9), (dx * (e + .04), dy * (e + .04), MAST * .5), (dx * .10, dy * .10, MAST - .25)], .009, 'ROPE')
    for k in range(3):                                              # stays to the wall of the tower
        a = wind + pi / 3 + k * 2 * pi / 3
        s.tube([(cos(a) * .1, sin(a) * .1, MAST * .62), (cos(a) * 3.25, sin(a) * 3.25, .75)], .012, 'ROPE')
    stand(s.done('Flagpole', 'E', 'The pole of the castle flag stood on this tower in 1774 (key to the plan). A mended topmast in 1715. Its height is imagined.'), x, y, z)
    me = flag_mesh('Flag', 0.6)
    stand(me, x + dx * .16, y + dy * .16, z + MAST - .4 - FLAG[1], wind)


# ---------------------------------------------------------------- boats
def canoe(length=4.1, beam=.66, seed=0):
    """Dugout with raised, pointed ends. Length of a fishing canoe after an account of 13 to 14 feet; its beam is imagined."""
    name = 'Canoe %.1f m %d' % (length, seed)
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    s, rng, n, m = Shape(), Random(seed), 34, 9
    deep = beam * .62
    out, inn = [], []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        full = max(0, 1 - abs(t) ** 2.6)
        half = beam / 2 * full ** .62 + .018
        rail = deep + .30 * beam * abs(t) ** 4 + .10 * beam * (t > 0) * t ** 6
        keel = rail - .03 - (deep - .03 + (rail - deep)) * (full ** .42)
        keel = max(0, keel if full else rail - .10)
        ring, core = [], []
        thick = .028 + .02 * (1 - full)
        for j in range(m):
            a = pi * j / (m - 1)
            c, q = -cos(a), sin(a) ** .72
            ring.append((t * length / 2, half * c * (1 + .05 * sin(a)), rail - (rail - keel) * q))
            hi, ki = max(.004, half - thick), min(rail - .01, keel + .05)
            core.append((t * length / 2, hi * c, rail - (rail - ki) * q))
        out.append(ring); inn.append(core)
    s.rings(out, 'DUGOUT', closed=False, ends=False)
    s.rings([r[::-1] for r in inn], 'DUGOUT_IN', closed=False, ends=False)
    for e in (0, m - 1):                                            # the rim
        rim = [p for r, c in zip(out, inn) for p in (r[e], c[e])]
        s.add(rim, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], 'DUGOUT_IN')
    for i in (0, n):
        s.add(out[i] + inn[i], [(j, j + 1, m + j + 1, m + j) for j in range(m - 1)], 'DUGOUT')
    seats = max(2, round(length / 1.5))
    for k in range(seats):                                          # cross sticks
        t = (k + .8) / (seats + .6) * 2 - 1
        h = beam / 2 * max(0, 1 - abs(t) ** 2.6) ** .62 - .01
        s.tube([(t * length / 2, -h, deep - .05), (t * length / 2, h, deep - .05)], .022, 'PADDLE')
    for k in range(1 if length < 5 else 4):                         # paddles laid inside
        x0, side = rng.uniform(-.25, .1) * length, (-1) ** k * beam * .16
        at = Matrix.Translation((x0, side, .16 + .02 * k)) @ Matrix.Rotation(radians(rng.uniform(-4, 4)), 4, 'Z') @ Matrix.Rotation(radians(-4), 4, 'Y')
        s.tube([(0, 0, 0), (1.05, 0, 0)], .017, 'PADDLE', at)
        blade = [(1.0 + .52 * i / 10, .085 * sin(pi * min(1, .06 + i / 10.4)) ** .7) for i in range(11)]
        s.rings([[(p, -h, -.006), (p, h, -.006), (p, h, .006), (p, -h, .006)] for p, h in blade], 'PADDLE', at)
    big = length > 5
    return s.done(name, 'W' if big else 'E', 'Large canoes with paid African paddlers carried goods between the forts in 1715. The size is imagined.' if big else
                  'Fishing canoe of Mina, 13 to 14 feet long in an account printed in 1771. The width and the shape of the ends are imagined after prints.')


def ship():
    """Three-masted merchant ship at anchor with furled sails, about 36 m on deck. A general type of the time (I)."""
    s, n, m = Shape(), 40, 11
    L, B, rows = 36, 9.2, []
    sheer = lambda t: 4.6 + 1.5 * t * t + (1.7 * max(0, -t - .3))
    for i in range(n + 1):
        t = -1 + 2 * i / n
        full = (1 - max(0, t) ** 3.2) ** .7 * (1 - .32 * max(0, -t) ** 2.5)
        row = []
        for j in range(m):
            u = j / (m - 1)                                         # from the rail down to below the water
            h = sheer(t) * (1 - u) - 1.2 * u
            w = B / 2 * full * (.80 + .20 * sin(pi * min(1, u * 1.35) * .5 + .3) if u < .75 else .97 - .5 * (u - .75))
            row.append((t * L / 2 + (1.6 * (1 - u) * max(0, t) ** 5), max(.03, w), h))
        rows.append(row)
    for e in (-1, 1):
        for j in range(m - 1):
            c = 'HULL_BAND' if j == 3 else 'HULL'
            s.add([(x, e * y, z) for r in rows for x, y, z in (r[j], r[j + 1])], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], c)
    s.add([(x, e * y, z) for x, y, z in rows[0] for e in (-1, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(m - 1)], 'HULL_BAND')
    s.add([(r[0][0], e * r[0][1], r[0][2] - (1.0 if i > 11 else .5)) for i, r in enumerate(rows) for e in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], 'DECK')
    for k in range(9):                                              # closed ports
        i = 7 + 3 * k
        for e in (-1, 1):
            x, y, z = rows[i][3]
            s.slab([(x - .32, z - .75), (x + .32, z - .75), (x + .32, z - .1), (x - .32, z - .1)], e * (y - .1), e * (y + .06), 'HULL')
    masts = [(9.5, 25, .30), (-1.5, 28.5, .34), (-12, 21, .24)]
    s.tube([(16.5, 0, 5.4), (22, 0, 8.0), (28, 0, 10.6)], [.28, .22, .10], 'MAST')
    for x, h, r in masts:
        s.tube([(x, 0, 2), (x - h * .01, 0, h * .55), (x - h * .02, 0, h + 3)], [r, r * .8, r * .25], 'MAST')
        s.turned([(h * .5, .3), (h * .5 + .05, 1.15), (h * .5 + .2, 1.2)], 'MAST', Matrix.Translation((x - h * .01, 0, 0)) @ Matrix.Rotation(-pi / 2, 4, 'Y'), 14)
        for f, w in ((.42, .36), (.68, .27), (.90, .18)):
            z, hw = h * f + 2, h * w
            s.tube([(x + .3, -hw, z), (x + .3, 0, z), (x + .3, hw, z)], [.06, .17, .06], 'MAST')
            rng = Random(int(x * 10 + f * 100))
            s.tube([(x + .38, hw * .93 * (k / 9 - 1), z + .16) for k in range(19)], [.05 + (.20 + rng.uniform(-.03, .05)) * sin(pi * (k + .5) / 19) ** .4 for k in range(19)], 'SAIL')
            for e in (-1, 1):
                s.tube([(x + .3, e * hw * .95, z), (x - .1, 0, min(h + 2, z + h * .16))], .03, 'ROPE', n=4)
        for e in (-1, 1):                                           # shrouds with their ratlines
            feet = [(x - .4 - .8 * k, e * (B / 2 * .93), sheer(2 * x / L)) for k in range(6)]
            head = (x - h * .01, e * .3, h * .52)
            for p in feet:
                s.tube([p, head], .035, 'ROPE', n=4)
            for q in range(1, 15):
                t = q / 16
                s.tube([tuple(a + (b - a) * t for a, b in zip(feet[0], head)), tuple(a + (b - a) * t for a, b in zip(feet[-1], head))], .018, 'ROPE', n=3)
            s.tube([(x - 4.4, e * B * .44, sheer(2 * x / L)), (x - h * .02, 0, h * .97 + 1)], .03, 'ROPE', n=4)
    tops = [(x - h * .02, 0, h + 2) for x, h, _ in masts]
    for a, b in ((tops[0], (28, 0, 10.6)), ((9.4, 0, 14), (22, 0, 8)), (tops[1], (9.4, 0, 14)), (tops[2], (-1.7, 0, 16))):
        s.tube([a, b], .035, 'ROPE', n=4)
    s.tube([(17.6, .6, 4.4), (22, .7, 1.4), (30, .9, -2)], .07, 'ROPE', n=6)
    return s.done('Ship', 'E', 'Ships anchored off the castle in views of about 1665 and 1745. This ship is a general type of the time, imagined.')


def boats():
    import render                                                   # height of the land and the sea
    rng = Random(82)
    sea, land = render.SEA, render.ground
    small = [canoe(4.1, .66, k) for k in range(4)]

    def beach(me, x, y, turn, lean=0, length=4.1):
        """Lies on the sand along its slope."""
        d = Vector((cos(turn), sin(turn))) * length * .3
        a, b = land(x - d.x, y - d.y), land(x + d.x, y + d.y)
        z = max((a + b) / 2, land(x, y)) - .03
        stand(me, x, y, z, turn, (-atan2(b - a, length * .6), lean))
    for k in range(13):                                             # drawn up on the sea beach below the outer works
        y = -60 + 5.6 * k + rng.uniform(-1.4, 1.4)
        x = 84
        while land(x, y) > sea + 1.25 and x < 120:
            x += .25
        beach(small[k % 4], x - rng.uniform(0, 2.6), y, radians(rng.uniform(-16, 16)) + pi * (rng.random() < .3), radians(rng.uniform(-9, 9)))
    big = canoe(9.0, 1.25, 7)
    for y, t in ((26, 8), (30.5, -5)):
        x = 84
        while land(x, y) > sea + 1.3 and x < 120:
            x += .25
        beach(big, x - 2.5, y, radians(t), 0, 9)
    for k in range(9):                                              # in the river, by the stair of the service yard
        x, y = -94.5 - rng.uniform(0, 5), -14 + 3.1 * k + rng.uniform(-.8, .8)
        stand(small[k % 4], x, y, sea - .13, radians(rng.uniform(60, 120)))
    stand(big, -96, 20, sea - .22, radians(84))
    for x, y, t in ((560, 330, 215), (820, -60, 232)):
        stand(ship(), x, y, sea - .4, radians(t))


def bridge():
    """Timber bridge over the river to St. Jago, on piles, with one span that lifts. Its line comes from the plans of 1786 and 1799; the timbers are imagined."""
    import render
    from terrain import LINES
    pts = [Vector(p) for p in LINES['bridge_full_estimate']]
    draw = [Vector(p) for p in LINES['draw_span_candidate']]
    from life import FAR
    a, b = pts[0] + (pts[0] - pts[1]).normalized() * 4, Vector(FAR)      # onto the banks
    while render.ground(*a) < render.SEA + 2.2 and (a - pts[0]).length < 14:
        a += (pts[0] - pts[1]).normalized() * .5
    while render.ground(*b) < render.SEA + 1.6 and (b - Vector(FAR)).length < 8:
        b += (Vector(FAR) - pts[0]).normalized() * .5
    d, L = (b - a).normalized(), (b - a).length
    global DECK
    turn, deck, wide = atan2(d.y, d.x), max(render.ground(*a), render.ground(*b), render.SEA + 2.6) + .15, 1.7
    s = Shape()
    span = sorted((p - a).dot(d) for p in draw)
    rng = Random(86)
    k = 0
    while k * .26 < L:                                              # planks
        x = k * .26
        dz = rng.uniform(-.012, .012)
        s.slab([(x, deck + dz), (x + .235, deck + dz), (x + .235, deck + .07 + dz), (x, deck + .07 + dz)], -wide + rng.uniform(-.06, .06), wide + rng.uniform(-.06, .06), 'OAK')
        k += 1
    for y in (-1.25, 0, 1.25):
        s.slab([(0, deck - .28), (L, deck - .28), (L, deck), (0, deck)], y - .1, y + .1, 'OAK')
    stations = [span[0] * i / 4 for i in range(1, 4)] + span + [span[1] + (L - span[1]) * i / 4 for i in range(1, 4)]
    for x in stations:
        q = a + d * x
        foot = min(render.ground(q.x, q.y), render.SEA - .5) - 1
        for e in (-1, 1):
            s.tube([(x, e * 1.75, foot), (x, e * 1.35, deck - .28)], .15, 'OAK', n=10)
        s.slab([(x - .13, deck - .5), (x + .13, deck - .5), (x + .13, deck - .28), (x - .13, deck - .28)], -1.75, 1.75, 'OAK')
        s.tube([(x + .16, -1.7, render.SEA + .5), (x + .16, 1.5, deck - .5)], .07, 'OAK')
    for e in (-1, 1):                                               # rails, open at the lifting span
        for x0, x1 in ((0, span[0]), (span[1], L)):
            m = max(2, round((x1 - x0) / 2.2))
            for i in range(m + 1):
                x = x0 + (x1 - x0) * i / m
                s.slab([(x - .05, deck), (x + .05, deck), (x + .05, deck + 1.05), (x - .05, deck + 1.05)], e * 1.62 - .05, e * 1.62 + .05, 'OAK')
            for h in (.5, 1.0):
                s.slab([(x0, deck + h), (x1, deck + h), (x1, deck + h + .09), (x0, deck + h + .09)], e * 1.62 - .035, e * 1.62 + .035, 'OAK')
    x = span[0]
    for e in (-1, 1):                                               # frame and arms of the lifting span
        s.slab([(x - .16, deck), (x + .16, deck), (x + .13, deck + 4.2), (x - .13, deck + 4.2)], e * 1.75 - .15, e * 1.75 + .15, 'OAK')
        s.slab([(x - 3.4, deck + 4.0), (x + span[1] - span[0] - .4, deck + 4.35), (x + span[1] - span[0] - .4, deck + 4.52), (x - 3.4, deck + 4.28)], e * 1.45 - .11, e * 1.45 + .11, 'OAK')
        s.tube([(x + span[1] - span[0] - .5, e * 1.45, deck + 4.4), (x + span[1] - span[0] - .5, e * 1.45, deck + .05)], .018, 'STRAP', n=6)
    s.slab([(x - .16, deck + 4.2), (x + .16, deck + 4.2), (x + .16, deck + 4.5), (x - .16, deck + 4.5)], -2.1, 2.1, 'OAK')
    s.slab([(x - 3.5, deck + 3.95), (x - 3.1, deck + 3.95), (x - 3.1, deck + 4.35), (x - 3.5, deck + 4.35)], -1.7, 1.7, 'OAK')
    DECK = a, d, L, deck + .07
    for q0, way, sx in ((a, -1, 0), (b, 1, L)):                     # landing: a stone wall under the end of the deck, then earth sloping down to the path
        rows, k = [], 0
        while k < 60:
            u = k * .5
            p = q0 + d * way * u
            top, low = deck + .06 - .15 * max(0, u - 1), render.ground(p.x, p.y)
            x = sx + way * u
            side = [render.ground(p.x - d.y * e * w, p.y + d.x * e * w) for e, w in ((-1, 3.4), (1, 3.4))]
            lift = max(top, low + .03)
            rows.append([(x, -max(3.4, 1.9 + (lift - side[0]) * 1.1), min(side[0], low) - .3), (x, -1.95, lift - .04), (x, -.9, lift + .02), (x, .9, lift + .02), (x, 1.95, lift - .04), (x, max(3.4, 1.9 + (lift - side[1]) * 1.1), min(side[1], low) - .3)])
            if top < low - .05:
                break
            k += 1
        s.rings(rows, 'EARTH', closed=False, ends=False)
        foot = render.ground(q0.x, q0.y) - 1.5
        s.slab([(sx - .35, foot), (sx + .35, foot), (sx + .30, deck - .28), (sx - .30, deck - .28)], -2.5, 2.5, 'RUBBLE')
        print('landing', round(q0.x, 1), round(q0.y, 1), 'deck', round(deck, 2), 'ground', round(render.ground(q0.x, q0.y), 2), 'length', k * .5)
    stand(s.done('Bridge to St. Jago', 'E', 'Bridge to St. Jago, letter K on the plan of 1786, with a lifting span in the prints. Place within about 5 m on the castle side and 12 m on the far side. Its timbers and landings are imagined.'), a.x, a.y, 0, turn)


# Fort Coenraadsburg from VEL0780, 1774, metres from its middle, +x towards the bridge and the castle (read by Codex, likely error .6 m on the sheet)
OUTER = [(-28.4, -28.9), (-27.4, -23.5), (-24.9, -23.3), (-19.7, -1.6), (-24.4, 23.0), (-26.9, 23.3), (-28.6, 28.5), (-3.9, 23.9), (-3.6, 21.4), (21.0, 21.9),
        (21.5, 24.5), (27.3, 24.4), (18.3, 2.6), (18.3, -0.9), (27.4, -22.8), (21.6, -22.9), (21.6, -20.6), (-3.5, -20.6), (-3.7, -24.2)]
INNER = [(-21.4, -23.8), (-17.7, -10.2), (-13.8, -9.8), (-13.8, 9.2), (-17.9, 9.7), (-20.9, 23.5), (-6.9, 21.0), (-6.9, 17.4), (13.7, 17.8), (21.5, 18.3),
        (17.8, 10.2), (14.0, 9.8), (13.9, -8.5), (17.9, -8.8), (21.3, -16.9), (-7.0, -17.7), (-7.4, -21.4)]
FORT_GUNS = [  # key, weight, opening in the parapet, direction in degrees
        (7, 4, 20.1, 7.5, -22), (8, 2, 22.1, 12.8, -22), (9, 2, 23.9, 17.8, -21), (10, 2, 21.8, 22.5, 169), (21, 2, 24.8, -17.8, 21),
        (22, 2, 22.5, -12.1, 21), (23, 4, 20.1, -6.3, 21), (44, 3, 14.9, -9.1, 84), (45, 12, 18.9, -12.6, 22), (47, 6, 15.7, -16.4, -90),
        (48, 3, 11.9, -16.5, -90), (49, 6, -7.6, -18.2, -7), (50, 6, -11.5, -21.5, -82), (51, 8, -14.7, -22.0, -82), (54, 4, -19.3, -18.1, 166),
        (55, 4, -18.4, -14.6, 166), (56, 3, -15.4, -10.5, 110), (59, 3, -14.9, 10.1, -112), (60, 6, -18.4, 14.8, -168), (61, 8, -19.2, 18.2, -168),
        (64, 6, -15.1, 21.8, 101), (65, 6, -11.4, 21.1, 101), (66, 6, -7.5, 17.9, 2), (67, 8, 11.5, 17.3, 90), (68, 8, 14.8, 17.4, 90),
        (70, 12, 18.8, 13.6, -24), (71, 3, 14.9, 10.4, -84)]


def fort():
    """Fort Coenraadsburg on St. Jago: two walls and 27 guns after the plan of 1774, place on the hill after the maps, heights imagined but for the tower."""
    import render
    from forms import offset
    from terrain import LINES
    proxy = LINES['fort_1770s_proxy']
    cx, cy = ((min(p[k] for p in proxy) + max(p[k] for p in proxy)) / 2 for k in (0, 1))
    z = render.ground(cx, cy)
    turn = lambda r: r if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(r, r[1:] + r[:1])) > 0 else r[::-1]
    s = Shape()
    low, high = 1.6, 5.2                                            # floors of the outer wall and of the bastions
    for r, foot, deck in ((turn(OUTER), -8, low), (turn(INNER), low - .5, high)):
        at = lambda d, h: [(p[0], p[1], h) for p in offset(r, d)]
        lean = min(1.0, .13 * (deck - foot))
        s.rings([at(-lean, foot), at(0, deck + .65), at(.55, deck + .65), at(.55, deck)], 'LIME', ends=False)
        s.add(at(.5, deck), [tuple(range(len(r)))], 'LIME')
    block = lambda x0, x1, y0, y1, h0, h1, c: s.slab([(x0, h0), (x1, h0), (x1, h1), (x0, h1)], y0, y1, c)
    block(-13, 13, -16.5, -10, 0, 9.5, 'LIME'); block(-13, 13, 10, 16.4, 0, 9.5, 'LIME'); block(-13, -7.5, -10.5, 10.5, 0, 9.5, 'LIME'); block(7.5, 13, -10.5, 10.5, 0, 9.5, 'LIME')
    block(8, 14, -3, 3, 0, 14.1, 'LIME')                            # square tower, 45 Rhineland feet in the key of 1774
    for i in range(6):
        for y in (-16.53, 16.43):
            block(-11.4 + 4.2 * i, -10.4 + 4.2 * i, y - .02, y + .02, 6.6, 8.1, 'DARKNESS')
        block(12.98, 13.03, -14.3 + 5.4 * i, -13.4 + 5.4 * i, 6.6, 8.1, 'DARKNESS')
    for x, y in ((21.5, 18.3), (21.3, -16.9), (-21.4, -23.8), (-20.9, 23.5)):      # a sentry box at the point of each bastion: 46, 53, 62 and 69
        d = hypot(x, y)
        x, y = x * (1 - 1.7 / d), y * (1 - 1.7 / d)
        block(x - .5, x + .5, y - .5, y + .5, high - .1, high + 2.2, 'LIME')
        s.rings([[(x - .65, y - .65, high + 2.2), (x + .65, y - .65, high + 2.2), (x + .65, y + .65, high + 2.2), (x - .65, y + .65, high + 2.2)], [(x - .02, y - .02, high + 2.8), (x + .02, y - .02, high + 2.8), (x + .02, y + .02, high + 2.8), (x - .02, y + .02, high + 2.8)]], 'LIME')
    s.tube([(11, 0, 13), (11, 0, 25)], [.11, .05], 'MAST')
    stand(s.done('Fort Coenraadsburg', 'E', 'The fort on St. Jago, after its plan of 1774: two walls, four bastions with a sentry box each, 27 guns, and a square tower of 45 Rhineland feet with a flagpole. In 1788 the staff roll lists 14 soldiers here. Its place on the hill may be off by 22 m. The other heights, the building inside and its windows are imagined.', 30), cx, cy, z)
    for key, ball, x, y, a in FORT_GUNS:
        o = Vector((cos(radians(a)), sin(radians(a))))
        back = 1.35 + .02 * ball
        stand(gun(ball, 'M' if key in (8, 9, 10, 21, 22) else 'I', .5), cx + x - o.x * back, cy + y - o.y * back, z + (low if key < 40 else high), radians(a), name='Gun of the fort')
    x, y = cx + 11, cy
    me = flag_mesh('Flag 2', 3.4, 1.5)
    stand(me, x, y, z + 25 - FLAG[1] * .55, radians(78), s=.55, name='Flag of the fort')


def modern(hide=True):
    """The painted signs and the skull over a door are of our time."""
    for o in bpy.data.objects:
        if o.name.startswith('Lettering'):
            o.hide_render = hide


def furnish():
    import defences
    for o in defences.tops()[0]:
        o.hide_render = o.hide_viewport = True
    bpy.context.view_layer.update()
    cannon()
    powder()
    flag()
    bridge()
    fort()
    boats()
    import town
    town.add(sys.modules[__name__])
    import people
    people.add(sys.modules[__name__], LIGHT > 1)
    import courtyard
    courtyard.add(sys.modules[__name__])
    import chambers
    chambers.add(sys.modules[__name__])
    import life
    life.add(sys.modules[__name__])
    modern()
    c = layer()
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    print('furnishings', len(c.objects), 'objects,', len([o for o in c.objects if o.name.startswith('Gun')]), 'guns,', sum(len(p.vertices) - 2 for m in {o.data for o in c.objects} for p in m.polygons), 'triangles in', len({o.data for o in c.objects}), 'shapes', flush=True)


VIEWS = {  # eye, target in metres, lens, sun height, sun turn, exposure
    'def-sea': ((100, 6, 13), (62, 10, 5), 30, 36, 118, -2.3),
    'def-church': ((76, 52, 15), (60, 28, 5), 30, 36, 60, -2.3),
    'def-west': ((-56, -42, 17), (-46, -10, 4), 28, 40, 150, -2.3),
    'def-river': ((-92, 8, 13), (-58, 6, 1), 26, 38, 60, -2.3),
    'def-french': ((-44, 62, 14), (-44, 28, 1), 30, 38, 60, -2.3),
    'def-crew': ((63.5, -7.2, 7.4), (58.6, -12.6, 6.0), 26, 40, 120, -2.3),
    'def-patrol': ((60.6, 2.0, 7.0), (64, 12, 6.0), 26, 40, 60, -2.3),
    'def-gate': ((22, -60, 9), (10, -14, 6), 30, 38, 120, -2.3),
    'def-ship': ((190, -26, 9), (40, 6, 4), 60, 36, 118, -2.3),
    'def-fort': ((-305, -52, 62), (-374, -16, 27), 36, 38, 100, -2.3),
    'guns-sea': ((61.5, 24.5, 7.2), (68.0, 37.6, 5.9), 27, 36, 118, -2.3),
    'gun-near': ((63.0, 33.2, 6.7), (62.5, 36.4, 5.9), 40, 36, 60, -2.3),
    'french': ((-61.5, 24.0, 3.2), (-66, 37, 1.4), 25, 38, 60, -2.3),
    'gun-side': ((58.6, 33.0, 6.75), (61.6, 36.2, 5.75), 34, 40, 20, -2.3),
    'town-side': ((-30, -150, 46), (-14, 0, 6), 36, 36, 128, -2.3),
    'town': ((78, -96, 30), (-22, -108, -3), 32, 34, 128, -2.3),
    'lane': ((4.6, -66, 1.2), (2.4, -100, -1.4), 26, 44, 100, -2.3),
    'whole': ((235, -330, 150), (-30, -60, 0), 32, 36, 112, -2.3),
    'shore': ((103, -66, -4.2), (84, -34, -5.2), 32, 36, 112, -2.3),
    'path': ((50, -57, 1.4), (12, -34, 1.2), 30, 40, 100, -2.3),
    'street': ((6.5, -54, 1.3), (4.5, -80, -.8), 26, 48, 80, -2.3),
    'court': ((2.5, 2.0, 8.6), (24, 13, 0), 20, 58, 128, -2.3),
    'millet': ((-48.7, -9.6, -1.05), (-45.9, 0, -2.35), 24, 58, 210, -2.0),
    'yard-plan': ((-54, 4, 44), (-54, 4.4, 0), 24, 60, 60, -2.3),
    'yard': ((-30.5, 26, 7.5), (-56, 2, -3), 22, 50, 60, -2.3),
    'yard-low': ((-46, -3, -1.3), (-60, 14, -2.2), 24, 50, 60, -2.3),
    'kitchen': ((41.0, 20.6, 2.3), (47.2, 14.2, 1.2), 24, 60, 215, -2.3),
    'well': ((40.6, 2.4, 2.0), (48.2, 5.4, .9), 28, 60, 128, -2.3),
    'work': ((-52.6, 3.4, -1.2), (-43.5, 12.5, -2.2), 24, 50, 60, -2.3),
    'smith': ((-54.6, 9.2, -1.2), (-62.0, 15.0, -2.2), 24, 50, 60, -2.3),
    'soldiers': ((39.9, 24.9, 6.45), (28, 25.0, 5.55), 20, 50, 200, .05),
    'small-quarters': ((44.2, -3.4, 6.4), (37, -2.0, 5.4), 20, 50, 20, .05),
    'sick': ((54.1, 20.3, 6.4), (56.3, 13, 5.4), 20, 50, 90, .05),
    'books': ((17.6, 24.2, 6.4), (11.8, 26.8, 5.6), 24, 50, 200, .05),
    'hall': ((-3.9, 8.2, 6.4), (-2.6, 2, 5.5), 20, 50, 60, .05),
    'governor': ((-5.0, -1.15, 11.0), (-2.2, -4.0, 10.1), 19, 40, 200, .05),
    'stores': ((30.6, -2.4, 1.6), (22, -3.6, .7), 20, 50, 20, .3),
    'landing': ((-62, -47, 6.5), (-92, -34.5, -4.5), 32, 40, 128, -2.3),
    'flag-near': ((-62, -30, 33), (-20, 14, 34), 60, 36, 128, -2.3),
    'far-landing': ((-108, -58, 1.0), (-130, -32, -4.4), 30, 40, 200, -2.3),
    'hill-path': ((-121, -39, -1.2), (-200, -26, 1.5), 26, 38, 200, -2.3),
    'before-gate': ((38, -56, 1.6), (0, -36, -.6), 28, 42, 100, -2.3),
    'court-top': ((25, 11, 70), (25, 11.1, 0), 40, 70, 128, -2.3),
    'yard-top': ((-52, 3, 75), (-52, 3.1, 0), 40, 70, 128, -2.3),
    'flag': ((-78, -58, 20), (-22, 14, 20.5), 34, 36, 128, -2.3),
    'beach': ((97, -62, -3.7), (84, 10, 0), 28, 32, 112, -2.3),
    'above': ((150, -120, 62), (10, 8, 0), 34, 30, 118, -2.3),
    'hill': ((60, 5, 34), (-380, -10, 8), 34, 36, 40, -2.3),
    'map': ((-120, 0, 1100), (-120, .1, 0), 30, 50, 128, -2.3),
    'far': ((210, 190, 95), (-120, -20, 0), 30, 36, 60, -2.3),
    'bridge': ((-70, -64, 6), (-118, -30, -4), 30, 36, 200, -2.3),
    'paper': ((-88, -150, 118), (-6, -7, 0), 32, 36, 128, -2.3),
    'river': ((-108, -34, -3.6), (-82, 10, 1), 28, 34, 128, -2.3),
}

if __name__ == '__main__':
    import render
    cam = render.setup()
    for m in bpy.data.materials:
        if m.node_tree and 'Wear' in m.node_tree.nodes:
            m.node_tree.nodes['Wear'].inputs[1].default_value = .92
    sc = bpy.context.scene
    furnish()
    if '--web' in render.args:                                      # a size for looking at together
        render.args.remove('--web')
        sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples, sc.cycles.adaptive_threshold = 1920, 1200, 192, .02
    for name in render.args[1:] or VIEWS:
        eye, at, lens, high, turn, exposure = VIEWS[name]
        render.sky(high, turn)
        sc.view_settings.exposure = exposure
        cam.location = Vector(eye) * K
        cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens, cam.data.clip_start = lens, .004
        if name == 'paper':                                         # the wind a little to the side, so that the flag can be seen
            bpy.data.objects['Flag'].rotation_euler.z = radians(28)
        inside = exposure > 0                                       # shutters open, and a weak light from above
        if inside:
            render.set_open(1)
            lamp = bpy.data.objects.get('Room light') or bpy.data.objects.new('Room light', bpy.data.lights.new('Room light', 'AREA'))
            if not lamp.users_collection:
                sc.collection.objects.link(lamp)
            mid = Vector(eye).lerp(Vector(at), .55)
            lamp.location = Vector((mid.x, mid.y, eye[2] + 1.0)) * K
            lamp.data.size, lamp.data.energy, lamp.data.color = 3 * K, 1.8, (1, .90, .76)
        sc.render.filepath = os.path.join(os.path.abspath(render.args[0]), name + '.jpg')
        bpy.ops.render.render(write_still=True)
