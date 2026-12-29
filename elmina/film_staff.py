"""The garrison and the Company's men in the castle film: made by figures.py, placed at their posts, breathing and turning their heads (owner: Claude).
Every one of them is imagined. Make them first:  blender -b --python-exit-code 1 -P elmina/figures.py -- renders/figures/staff/ROLE.blend --soldier ROLE"""
import os
from math import atan2, cos, pi, sin

import bpy
import numpy as np
from mathutils import Matrix, Vector

K = 1 / 7
HERE = os.path.dirname(os.path.abspath(__file__))
STAFF = os.path.join(HERE, '..', 'renders', 'figures', 'staff')
# role: place, point faced (metres), head turn (from second, to second, radians), breaths a minute
CAST = {
    'Outer sentry': ((3.45, -18.65), (4.3, -22), (20.3, 22.1, .43), 14),
    'Court sentry': ((13.85, 3.1), (9.4, -.5), (30.6, 32.8, -.41), 13),
    'Clerk': ((18.1, 12.85), (19.2, 12.32), (33.1, 35.3, -.22), 15),
    'Company agent': ((19.2, 12.32), (18.1, 12.85), (34.8, 36.4, .29), 12),
    'Stair sentry': ((30.25, 19.63), (29.8, 17.2), (41.1, 44.8, .80), 14)}


def bring(path):
    """Load people made in metres and fit their materials to the castle's scale. Returns the empties that hold them."""
    new = []
    for one in path.split(','):
        with bpy.data.libraries.load(one) as (src, dst):
            dst.objects = src.objects
        new += dst.objects
    for o in new:
        bpy.context.scene.collection.objects.link(o)
    for m in {s.material for o in new for s in o.material_slots if s.material}:
        for n in m.node_tree.nodes:
            if n.type == 'BUMP':
                n.inputs['Distance'].default_value *= K
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs['Subsurface Scale'].default_value *= K
    bpy.context.view_layer.update()
    return sorted((o for o in new if o.type == 'EMPTY'), key=lambda o: o.name)


def points(o):
    co = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get('co', co)
    return co.reshape(-1, 3)


moves = lambda o: o.type == 'MESH' and 'turn' in o.data.attributes        # the hard things in their hands have no such weights


def share(o, name):
    a = o.data.attributes.get(name)
    w = np.zeros(len(o.data.vertices), np.float32)
    if a:
        a.data.foreach_get('value', w)
    return w


class Mover:
    """One person whose head turns and whose chest rises. Everything else stands still."""
    def __init__(self, e, rate, phase, sway=1):
        self.rate, self.phase, self.sway = rate / 60, phase, sway
        self.parts = [(o, points(o), share(o, 'turn'), share(o, 'breath')) for o in e.children if moves(o)]
        self.parts = [p for p in self.parts if p[2].any() or p[3].any()]
        neck = np.concatenate([c[(t > .25) & (t < .6)] for _, c, t, _ in self.parts])
        chest = np.concatenate([c[b > .7] for _, c, _, b in self.parts])
        self.neck, self.chest = neck.mean(0), chest.mean(0)

    def pose(self, t, yaw=0):
        yaw = self.sway * (yaw + .022 * sin(t * .7 + self.phase) + .012 * sin(t * 1.9 + 2 * self.phase))       # nobody holds the head quite still
        air = .5 - .5 * cos(2 * pi * (self.rate * t + self.phase / 6.283))
        for o, co, turn, breath in self.parts:
            out = co.copy()
            if breath.any():
                d = co - self.chest
                d[:, 2] *= .3
                d /= np.maximum(np.linalg.norm(d, axis=1), .05)[:, None]
                out += d * (breath * .0055 * air)[:, None]
            out[:, 2] += (np.maximum(breath, turn) * .0025 * air)
            if turn.any():
                a = yaw * turn
                x, y = out[:, 0] - self.neck[0], out[:, 1] - self.neck[1]
                out[:, 0], out[:, 1] = self.neck[0] + x * np.cos(a) - y * np.sin(a), self.neck[1] + x * np.sin(a) + y * np.cos(a)
            o.data.vertices.foreach_set('co', out.ravel())
            o.data.update()


def add_staff():
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()

    def ground(x, y):
        ok, at, *_ = sc.ray_cast(dg, Vector((x, y, .6)) * K, Vector((0, 0, -1)), distance=1.4 * K)
        if not ok:
            raise RuntimeError('No floor at %.2f %.2f' % (x, y))
        return at.z / K
    spots = {}
    for role, ((x, y), (tx, ty), _, _) in CAST.items():               # floor heights before anyone stands there
        turn = Matrix.Rotation(atan2(tx - x, y - ty), 4, 'Z')
        spots[role] = (turn, {(i, j): ground(*(Vector((x, y, 0)) + turn @ Vector((i / 50, j / 50, 0))).xy) for i in range(-30, 31) for j in range(-30, 31)})
    staff = {}
    for n, (role, ((x, y), _, _, rate)) in enumerate(CAST.items()):
        e = bring(os.path.join(STAFF, role + '.blend'))[0]
        turn, floor = spots[role]
        at = lambda p: floor[max(-30, min(30, round(p[0] * 50))), max(-30, min(30, round(p[1] * 50)))]
        z = at((0, 0))
        body = [o for o in e.children if moves(o)]
        soles = np.concatenate([c[c[:, 2] < .02] for c in map(points, body)])
        for left in (True, False):                                    # each shoe stands on its own stone
            foot = soles[(soles[:, 0] > -.03) == left]
            delta, mid = np.sort([at(p) for p in foot])[-len(foot) // 5] - z, (foot.min(0) + foot.max(0)) / 2
            for o in body:
                c = points(o)
                near = (np.hypot(c[:, 0] - mid[0], c[:, 1] - mid[1]) < .22) & ((c[:, 0] > (.7 * mid[0] - .02)) == left) & (c[:, 2] < .44)
                c[:, 2] += near * delta * np.clip((.44 - c[:, 2]) / .3, 0, 1)
                o.data.vertices.foreach_set('co', c.ravel())
        tool = [o for o in e.children if o not in body]
        low = min((o.matrix_local @ v.co for o in tool if o.type == 'MESH' for v in o.data.vertices), key=lambda p: p.z)
        if low.z < .1:
            for o in tool:
                o.matrix_local = Matrix.Translation((0, 0, at(low) - z - low.z)) @ o.matrix_local
        e.matrix_world = Matrix.Translation(Vector((x, y, z + .002)) * K) @ turn @ Matrix.Scale(K, 4)
        staff[role] = Mover(e, rate, n * 1.7)
        print('staff', role, 'floor %.3f' % z, flush=True)
    bpy.context.view_layer.update()
    return staff


def pose_staff(staff, t):
    """Heads turn to whoever comes by. t: film time in seconds."""
    for role, m in staff.items():
        a, b, angle = CAST[role][2]
        q = max(0, min(1, (t - a) / (b - a)))
        m.pose(t, angle * q * q * (3 - 2 * q))
