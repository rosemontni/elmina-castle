"""Land and furnishings of the 1770s for the browser (owner: Claude).
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/export_1770s.py -- web
web/land.bin: grid of land heights. Int16, little end first: number of columns, number of rows, sea level in cm, then x in dm, y in dm, heights in cm.
web/1770s.glb: every shape once, simplified, and placed many times; `mark` and `about` go with each shape. 'Rocks' belongs to the land.
"""
import os
import sys

import bmesh
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import furnish
import render

OUT = os.path.abspath(render.args[0])
xs = [-3000, -2000, -1400, -1100, -900] + list(range(-760, -140, 20)) + list(range(-140, 76, 4)) + [44.5, 45.5, 74, 75.4, 76, 77, 78, 79, 80, 81, 82] + list(range(84, 128, 3)) + [130, 140, 155, 180, 220, 300, 500, 900, 1600, 3000]
ys = [-3000, -2000, -1400, -1000, -800] + list(range(-640, -180, 14)) + list(range(-180, -44, 5)) + list(range(-44, -24, 1)) + list(range(-24, 44, 5)) + list(range(44, 140, 4)) + list(range(140, 560, 20)) + [560, 700, 900, 1300, 2000, 3000]
e = render.OUTER_Y
ys += [e - .9, e - .6, e - .3, e, e + .2, e - 3.5, e - 3.2, e - 2.9, e - 2.6, e - 2.4]
xs, ys = (np.unique(np.round(a, 1)) for a in (xs, ys))
z = np.array([[render.ground(float(x), float(y)) for x in xs] for y in ys])
with open(os.path.join(OUT, 'land.bin'), 'wb') as f:
    for a in ([len(xs), len(ys), render.SEA * 100], xs * 10, ys * 10, np.clip(z, -30, 300).ravel() * 100):
        f.write(np.round(np.array(a)).astype('<i2').tobytes())

furnish.LIGHT = 3
furnish.furnish()
render.rocks()
rocks = bpy.data.objects['Rocks']
rocks.data['mark'], rocks.data['about'] = 'I', 'Rocks where the map of 1799 marks them. Their number and shape are imagined.'
MOST = {'House': 300, 'Palm': 700, 'Canoe': 420, 'Ship': 6000, 'Gun': 1500, 'Shot': 700, 'Rocks': 15000, 'Bridge': 7000}
RGB = {'FOLK': (1, 1, 1), 'FLAG_RED': (.235, .030, .024), 'FLAG_WHITE': (.56, .51, .42), 'FLAG_BLUE': (.026, .050, .125), 'Rocks': (.15, .122, .094)}
plain, light = {}, {}


def mat(name):
    name = name.removeprefix('F_')
    if name not in plain:
        m = plain[name] = bpy.data.materials.new('A_' + name)
        m.use_nodes = True
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        t = furnish.PAINTS.get(name)
        p.inputs['Base Color'].default_value = (*(RGB[name] if not t else [(a + b) / 2 for a, b in zip(t[0], t[1])]), 1)
        p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = max(.45, t[3]) if t else .9, t[2] * .5 if t else 0
        m.use_backface_culling = False
    return plain[name]


def simple(me):
    if me.name not in light:
        n = me.copy()
        old = [m.name for m in me.materials]
        n.materials.clear()
        for k in old:
            n.materials.append(mat(k))
        n.polygons.foreach_set('material_index', [p.material_index for p in me.polygons])
        bm = bmesh.new()                                            # close the seams first, so that simplifying opens none
        bm.from_mesh(n)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0002)
        bm.to_mesh(n)
        bm.free()
        most, tris = MOST.get(me.name.split()[0]), sum(len(p.vertices) - 2 for p in n.polygons)
        if most and tris > most:
            o = bpy.data.objects.new('t', n)
            bpy.context.scene.collection.objects.link(o)
            d = o.modifiers.new('d', 'DECIMATE')
            d.ratio = most / tris
            n = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(o)
        n.name = me.name + ' web'
        n['mark'], n['about'] = me['mark'], me['about']
        if len(n.polygons) > 1200: print('shape', me.name, sum(len(p.vertices) - 2 for p in n.polygons))
        light[me.name] = n
    return light[me.name]


bpy.ops.object.select_all(action='DESELECT')
total = 0
todo = list(furnish.layer().objects) + [rocks]
for o in todo:
    me = simple(o.data)
    q = bpy.data.objects.new(o.name.split('.')[0], me)
    bpy.context.scene.collection.objects.link(q)
    q.matrix_world = o.matrix_world
    q.select_set(True)
    total += sum(len(p.vertices) - 2 for p in me.polygons)
file = os.path.join(OUT, '1770s.glb')
bpy.ops.export_scene.gltf(filepath=file, use_selection=True, export_normals=True, export_texcoords=False, export_vertex_color='NAME', export_vertex_color_name='paint', export_extras=True, export_yup=True, export_animations=False)
print('layer:', len(todo), 'objects', len(light), 'shapes', total, 'triangles drawn', os.path.getsize(file), 'bytes; land', z.shape, os.path.getsize(os.path.join(OUT, 'land.bin')))
