"""Plain human figures for the simulation, in the four positions it uses. Writes web/people.glb and outlines seen from above.

blender -b --factory-startup -P elmina/people.py -- web/people.glb OUTLINES.json [triangles per figure]
Mean man of the simulation: 1.633 m tall, shoulders .46, chest .235, buttock to knee .537. Every figure is fitted to its
box and stored one unit wide, deep and high, so the page scales it to each person: x across, y to the front (feet when lying), z up.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

GLB, OUTLINES = sys.argv[sys.argv.index('--') + 1:][:2]
V = Vector


def blob(parts, name, tris=int(sys.argv[sys.argv.index('--') + 3]) if len(sys.argv) > sys.argv.index('--') + 3 else 1300):
    """parts: (a, b, radius a, radius b, flatten) rounded limbs, joined into one soft skin."""
    bpy.ops.object.select_all(action='DESELECT')
    obs = []
    for a, b, ra, rb, flat in parts:
        a, b = V(a), V(b)
        n = max(2, int((b - a).length / .02) + 1)
        for i in range(n):
            t = i / (n - 1)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=a.lerp(b, t))
            o = bpy.context.object
            r = ra + (rb - ra) * t
            o.scale = V(flat) * r
            obs.append(o)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = o.data.name = name
    m = o.modifiers.new('skin', 'REMESH')
    m.mode, m.voxel_size = 'VOXEL', .011
    m = o.modifiers.new('soft', 'SMOOTH')
    m.factor, m.iterations = .5, 7
    dg = bpy.context.evaluated_depsgraph_get()
    k = len(o.evaluated_get(dg).data.polygons) * 2
    m = o.modifiers.new('light', 'DECIMATE')
    m.ratio = min(1, tris / k)
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object


O = (1, 1, 1)
HEAD = lambda x, y, z: [((x, y, z - .035), (x, y, z + .035), .072, .078, (1, 1.16, 1))]


def standing(arm=.0):
    p = HEAD(0, .01, 1.525) + [((0, -.005, 1.33), (0, .005, 1.45), .052, .05, O)]
    p += [((-.135, -.01, 1.335), (.135, -.01, 1.335), .052, .052, O),                      # shoulders
          ((-.12, -.01, 1.345), (0, 0, 1.44), .046, .046, O), ((.12, -.01, 1.345), (0, 0, 1.44), .046, .046, O),
          ((0, 0, 1.255), (0, 0, 1.06), .152, .132, (1, .70, 1)),                           # chest to waist
          ((0, 0, 1.0), (0, -.005, .88), .128, .15, (1, .72, 1))]                           # hips
    for s in (-1, 1):
        p += [((s * .165, -.01, 1.31), (s * .190, -.015 + arm * .5, 1.06), .049, .041, O),
              ((s * .190, -.015 + arm * .5, 1.06), (s * .188, .02 + arm, .82), .040, .030, O),
              ((s * .188, .024 + arm, .80), (s * .182, .032 + arm, .71), .03, .022, (.7, 1.2, 1)),
              ((s * .078, 0, .84), (s * .078, .008, .47), .080, .058, O),
              ((s * .078, 0, .47), (s * .078, -.02, .09), .057, .038, O),
              ((s * .08, -.055, .035), (s * .088, .085, .026), .036, .03, (1, 1, .85))]
    return p


def sitting():
    p = HEAD(0, .135, .705) + [((0, .06, .53), (0, .115, .635), .054, .05, O),
        ((-.135, .05, .525), (.135, .05, .525), .055, .055, O), ((-.12, .05, .535), (0, .10, .62), .046, .046, O), ((.12, .05, .535), (0, .10, .62), .046, .046, O),
        ((0, .045, .45), (0, .0, .27), .142, .128, (1, .74, 1)), ((0, -.005, .22), (0, -.01, .12), .135, .15, (1, .78, .8))]
    for s in (-1, 1):
        p += [((s * .08, .0, .095), (s * .085, .35, .43), .080, .060, O),                   # thigh up to the knee
              ((s * .085, .35, .43), (s * .085, .33, .07), .057, .038, O),                   # shin
              ((s * .085, .30, .035), (s * .09, .40, .026), .036, .03, (1, 1, .85)),
              ((s * .165, .05, .50), (s * .20, .17, .33), .045, .036, O),
              ((s * .20, .17, .33), (s * .10, .405, .29), .035, .026, O), ((s * .10, .405, .29), (s * .03, .42, .285), .028, .024, O)]
    return p


def inside(co, pieces, size):
    """Moves every point that lies outside the outline the simulation packs to the nearest place inside it."""
    moved = []
    pieces = [np.array(q, float) for q in pieces]
    for p in co:
        best = None
        for q in pieces:
            a, e = q, np.roll(q, -1, 0) - q
            turn = np.sign(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)))
            if np.all(turn * (e[:, 0] * (p[1] - a[:, 1]) - e[:, 1] * (p[0] - a[:, 0])) >= -1e-7):
                best = None
                break
            mid = q.mean(0)
            t = np.clip(np.sum((p[:2] - a) * e, 1) / np.sum(e * e, 1), 0, 1)
            near = a + e * t[:, None]
            near += (mid - near) * .004
            d = np.hypot(*((near - p[:2]) * size).T)
            k = d.argmin()
            if best is None or d[k] < best[0]:
                best = d[k], near[k]
        if best:
            p[:2] = best[1]
            moved.append(best[0])
    return moved


PACKED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'simulation', 'simulation-site.json'), encoding='utf8'))['packed_outlines']
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
SIZE = {'stand': (.46, .235, 1.633), 'sit': (.46, .537, .797), 'lie': (.235, 1.633, .46), 'lie_back': (.46, 1.633, .235)}
out = {}
for name in SIZE:
    o = blob(sitting() if name == 'sit' else standing(.03 if name == 'lie' else 0), name)
    if name.startswith('lie'):                                      # head to -y, feet to +y, face up
        o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    if name == 'lie':                                               # roll on to the side
        o.data.transform(Matrix.Rotation(np.pi / 2, 4, 'Y'))
    co = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    lo, hi = co.min(0), co.max(0)
    print(name, 'size before fitting', np.round(hi - lo, 3), 'box', SIZE[name], 'triangles', sum(len(f.vertices) - 2 for f in o.data.polygons))
    co = (co - (lo + hi) / 2) / (hi - lo)
    co[:, 2] += .5
    if name == 'stand':                                             # packed as an ellipse, so the figure stays inside it
        co[:, :2] /= max(1, 2 * np.hypot(co[:, 0], co[:, 1]).max())
    else:
        if name == 'lie':                                           # the feet lie on the side the outline gives them
            co[:, 0] *= -1
            o.data.flip_normals()
        moved = inside(co, PACKED[name], np.array(SIZE[name][:2]))
        print(name, 'moved into the outline', len(moved), 'points, at most', round(float(max(moved, default=0)), 3), 'm')
    o.data.vertices.foreach_set('co', co.ravel())
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    o.data.update()
    out[name] = dict(v=np.round(co, 4).tolist(), f=[list(f.vertices) for f in o.data.polygons], size=SIZE[name])
json.dump(out, open(OUTLINES, 'w'))
for o in bpy.data.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', export_materials='NONE', export_texcoords=False, export_yup=True)
