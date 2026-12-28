"""Walks model B on foot from the approach and reports what can be reached (started by Claude).
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/route_check.py
A person needs 1.75 m of headroom and climbs at most .6 m within a quarter metre. Doors count as open."""
import os
import sys
from collections import deque
from math import floor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import plan

K, C, HEAD, STEP = 1 / 7, .25, 1.75, .6
verts, faces = [], []
for o in bpy.data.objects:
    if o.type != 'MESH' or 'Leaf' in o.name or 'Sill' in o.name or 'Lettering' in o.name:
        continue
    n, m = len(verts), o.matrix_world
    verts += [m @ v.co / K for v in o.data.vertices]
    faces += [[n + i for i in f.vertices] for f in o.data.polygons]
tree = BVHTree.FromPolygons(verts, faces)
DOWN, UP = Vector((0, 0, -1)), Vector((0, 0, 1))
X0, Y0, NX, NY = -74, -37, 592, 300
cells = {}
for i in range(NX):
    for j in range(NY):
        p, out = Vector((X0 + i * C + .013, Y0 + j * C + .017, 25)), []
        while True:
            hit, nrm, _, _ = tree.ray_cast(p, DOWN, 40)
            if hit is None:
                break
            if nrm.z > .5 and tree.ray_cast(hit + UP * .05, UP, HEAD)[0] is None:
                out.append(hit.z)
            p = hit + DOWN * .02
        if out:
            cells[i, j] = out


def at(x, y, z):
    i, j = floor((x - X0) / C), floor((y - Y0) / C)
    near = [((a, b), q) for a in range(i - 2, i + 3) for b in range(j - 2, j + 3) for q in cells.get((a, b), ()) if abs(q - z) < .7]
    return min(near, key=lambda c: (c[0][0] - i) ** 2 + (c[0][1] - j) ** 2) if near else None


start = at(2, -34, plan.GROUND)
seen, todo = {start}, deque([start])
while todo:
    (i, j), z = todo.popleft()
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for q in cells.get((i + a, j + b), ()):
            n = ((i + a, j + b), q)
            if n in seen or abs(q - z) > STEP:
                continue
            p = Vector((X0 + i * C + .013, Y0 + j * C + .017, max(z, q) + .35))
            d = Vector((a, b, 0))
            if tree.ray_cast(p, d, C)[0] is None and tree.ray_cast(p + UP * 1.0, d, C)[0] is None:
                seen.add(n)
                todo.append(n)

places = {'inner gate': (6.9, -7.6, 0), 'Great Court': (20, 10, 0), 'stage': (5, 11, 1.7), 'hall landing': (1.4, 10.4, plan.FIRST), 'inner court': (-12, 8, 0),
          'entrance walk': (35, -3, plan.WALK), 'sea walk': (55, 10, plan.WALK), 'rear walk': (20, 25, plan.WALK), 'sea terrace': (64, 10, plan.BASTION),
          'entrance ledge': (30, -6.3, plan.LEDGE), 'rear ledge': (20, 30, plan.REAR), 'rear terrace': (-16, 25, plan.REAR), 'west bastion': (-30, -14, plan.WEST),
          'west arcade': (-14, -6.5, plan.SECOND), 'west ledge': (-10, -8.6, plan.SECOND), 'gallery': (-30, 6, 9.9), 'warehouse ground': (-36, 10, plan.YARD), 'warehouse upper': (-36, 8, .5), 'gallery block ground': (-29, 6, 0),
          'gallery block upper': (-29, 6, 4.9), 'Service Yard': (-50, 5, plan.YARD), 'river passage': (-66, -6.4, plan.YARD), 'smithy': (-66, 15, plan.YARD), 'yard store': (-66, 5, plan.YARD), 'west store': (-64, -15, plan.YARD), 'cooper': (-50.5, 23.5, plan.YARD), 'outer walk': (30, -19.3, -.1), 'new building large room': (-35, 13, .5), 'new building small room': (-34.5, 4, .5), 'French Battery': (-62, 28, plan.BATTERY), 'court block ground': (42, 10, 0),
          'court block upper': (42, 10, 4.2), 'South Bastion': (60, -24, .2), 'roof terrace': (-22.5, 6, 12.2), 'Gate of No Return passage': (38, 31.2, 0),
          'entrance wing 1': (15, -3.5, plan.WALK + .3), 'entrance wing 2': (15, -3.5, 12.6), 'round tower 1': (-26.6, 16.6, plan.SECOND), 'round tower 2': (-26.6, 16.6, 12.6),
          'octagon 1': (1, -8, 4.75), 'octagon 2': (1, -8, plan.WALK + .3), 'octagon 3': (1, -8, 12.6), 'court gallery': (-18.2, 6, plan.FIRST)}
for k, (x0, x1, y0, y1) in plan.ROOMS.items():
    levels = (0,) if k in plan.HALL_ROOMS + ('55',) else (0, 4.75)
    for f, z in enumerate(levels):
        places[f'room {k} floor {f}'] = ((x0 + x1) / 2, (y0 + y1) / 2, z)
for k, (x0, x1, y0, y1) in plan.UP.items():
    for f, z in enumerate((plan.FIRST, plan.SECOND), 1):
        places[f'{k} floor {f}'] = ((x0 + x1) / 2, (y0 + y1) / 2, z)
for k, (x0, x1, y0, y1, _) in plan.TOWERS.items():
    places['tower ' + k] = ((x0 + x1) / 2, (y0 + y1) / 2, plan.WALK)
bad = []
for name, p in places.items():
    n = at(*p)
    if n not in seen:
        bad.append(name + ('' if n else ' (no floor)'))
print('REACHED', len(places) - len(bad), 'of', len(places))
print('NOT REACHED:', '; '.join(bad))
if '--walk' in sys.argv:                                          # reachable cells for the browser: x, y, z in cm, open sides
    import struct
    data = bytearray()
    for (i, j), z in sorted(seen):
        mask = 0
        for bit, (a, b) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            for q in cells.get((i + a, j + b), ()):
                if ((i + a, j + b), q) in seen and abs(q - z) <= STEP:
                    p, d = Vector((X0 + i * C + .013, Y0 + j * C + .017, max(z, q) + .35)), Vector((a, b, 0))
                    if tree.ray_cast(p, d, C)[0] is None and tree.ray_cast(p + UP, d, C)[0] is None:
                        mask |= 1 << bit
        data += struct.pack('<hhhh', i, j, round(z * 100), mask)
    open(sys.argv[sys.argv.index('--walk') + 1], 'wb').write(data)
    print('REACHED cells', len(seen))
