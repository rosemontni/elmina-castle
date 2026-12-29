"""Lighter copy of model B for the browser (owner: Claude): joined by material, leaves separate, no paint streaks.
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/export_web.py -- web/elmina.glb
"""
import os
import sys

import bmesh
import bpy

K = 1 / 7
RGB = {'WALL': (.70, .68, .62, .9), 'CAP': (.27, .26, .24, .9), 'BASE': (.36, .26, .15, .95), 'NAVY': (.010, .014, .06, .5), 'DARK': (.004, .004, .006, .9), 'ROOF': (.17, .03, .022, .7),
       'STONE_MAROON': (.11, .024, .025, .7), 'FLAGS': (.20, .185, .165, .9), 'SETTS': (.23, .20, .165, .9), 'SCREED': (.24, .225, .20, .9), 'CELL': (.11, .095, .08, .9), 'PEBBLES': (.085, .075, .05, .9), 'LETTER_RED': (.48, .01, .016, .6), 'LETTER_BLACK': (.01, .01, .012, .6)}
mats = {}
for k, (r, g, b, q) in RGB.items():
    m = bpy.data.materials.new('W_' + k)
    m.use_nodes = True
    s = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    s.inputs['Base Color'].default_value, s.inputs['Roughness'].default_value = (r, g, b, 1), q
    m.use_backface_culling = True
    mats[k] = m
out = bpy.data.collections.new('Web')
bpy.context.scene.collection.children.link(out)
groups = {}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import defences                                                     # the page swaps the wall tops of today and those of 1774
for o in defences.tops()[0]:
    o['level'] = 'now'
bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o.type != 'MESH':
        continue
    leaf = 'hinge' in o or 'lift' in o
    level = 'leaf' if leaf else o.get('level', 'walls')
    names = [(m.name.split('.')[0] if m else 'WALL') for m in o.data.materials]
    if leaf:
        me = bpy.data.meshes.new('leaf')
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.to_mesh(me)
        bm.free()
        me.materials.clear()
        for n in names:
            me.materials.append(mats[n if n in mats else 'NAVY'])
        q = bpy.data.objects.new('Leaf' if 'hinge' in o else 'Lift', me)
        q.matrix_world = o.matrix_world
        for k in ('hinge', 'open_max', 'open_sign', 'inward', 'turn', 'lift', 'part', 'arm'):
            if k in o:
                q[k] = o[k]
        out.objects.link(q)
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    for i, n in enumerate(names):
        if n.startswith('STREAK') or n not in mats and n not in RGB:
            if o.name.startswith('Court block pilaster') or 'paving' not in o.name:
                continue
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == i], context='FACES')
    if 'paving' in o.name:                                         # undersides are never seen
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.5], context='FACES')
    for i, n in enumerate(names or ['WALL']):
        key = (level, n if n in mats else 'WALL')
        g = groups.setdefault(key, [[], []])
        idx = {}
        for f in bm.faces:
            if f.material_index == i:
                for v in f.verts:
                    if v.index not in idx:
                        idx[v.index] = len(g[0])
                        g[0].append(tuple(v.co))
                g[1].append([idx[v.index] for v in f.verts])
    bm.free()
total = 0
for (level, n), (vs, fs) in groups.items():
    if fs:
        me = bpy.data.meshes.new(level + '_' + n)
        me.from_pydata(vs, [], fs)
        me.materials.append(mats[n])
        out.objects.link(bpy.data.objects.new(level + '_' + n, me))
        me.calc_loop_triangles()
        total += len(me.loop_triangles)
print('web triangles', total, 'leaves', len([o for o in out.objects if 'hinge' in o]))
bpy.ops.object.select_all(action='DESELECT')
for o in out.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=sys.argv[-1], use_selection=True, export_normals=False, export_texcoords=False, export_extras=True, export_yup=True, export_animations=False)
