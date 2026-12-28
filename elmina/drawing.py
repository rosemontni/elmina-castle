"""Drawings of the castle cut open, in the colours of the site: cut walls in oxblood, everything else in limewash (owner: Claude).
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/drawing.py -- OUTDIR section|plan [--draft]
section: lengthwise through the larger holding room, looking towards the Great Court. plan: ground floor from above.
The people are placed by film_people.mjs, with the size and number the simulation gives.
"""
import os
import sys
from math import radians

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bmesh
import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]
OUT, KIND, DRAFT = args[0], args[1], '--draft' in args
import film
from hinges import set_lift, set_open

K, sc = 1 / 7, bpy.context.scene
PLANE = {'section': (Vector((0, 25.0, 0)), Vector((0, 1, 0))), 'plan': (Vector((0, 0, 1.75)), Vector((0, 0, 1)))}[KIND]
VIEW = {'section': (31.0, -1.6, 48.0, 15.6), 'plan': (0, 1.5, 158, 80)}[KIND]          # middle, lower edge or middle, width, height in metres


def flat(name, color, glow=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (*color, 1), 1
    b.inputs['Specular IOR Level'].default_value = 0
    if glow:
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*color, 1), 1
    return m


CUT, LIME, SOFT, PEOPLE = flat('Cut', (.205, .0103, .0086), True), flat('Lime', (.80, .79, .76)), flat('Wood', (.42, .41, .39)), flat('Figure', (.10, .098, .11))
film.crowd()
if KIND == 'plan':
    film.crowd('women', '53', 99)
set_lift(0)
set_open(1)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
co, no = PLANE[0] * K, PLANE[1]
made = []
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.hide_render:
        continue
    person = o.name.startswith('Person')
    if o.name.startswith(('Lettering', 'Plinth', 'Counterscarp')) and KIND == 'section':
        continue
    box = [o.matrix_world @ Vector(c) for c in o.bound_box]
    side = [(p - co).dot(no) for p in box]
    if min(side) > 0 or person and max(side) > 0 and KIND == 'section':
        continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.transform(o.matrix_world)
    me.materials.clear()
    wood = any(k in o.name for k in ('Leaf', 'door', 'shutter', 'Sill', 'frame', 'beam'))
    me.materials.append(PEOPLE if person else SOFT if wood else LIME)
    me.materials.append(CUT)
    me.polygons.foreach_set('material_index', [0] * len(me.polygons))
    if max(side) > 0 and not person:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True, dist=1e-6)
        edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
        if edges:
            f = bmesh.ops.triangle_fill(bm, use_beauty=False, use_dissolve=False, edges=edges, normal=no)
            for g in f['geom']:
                if isinstance(g, bmesh.types.BMFace):
                    g.material_index, g.smooth = 1, False
        bm.to_mesh(me)
        bm.free()
    q = bpy.data.objects.new('Cut ' + o.name, me)
    made.append(q)
for o in list(bpy.data.objects):
    o.hide_render = True
for q in made:
    sc.collection.objects.link(q)
    q.hide_render = False
print('drawn', len(made), flush=True)

w = bpy.data.worlds.new('Paper')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value, w.node_tree.nodes['Background'].inputs[1].default_value = (1, 1, 1, 1), .62
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
sc.collection.objects.link(sun)
sun.data.energy, sun.data.angle = 1.6, radians(6)
way = Vector((-.55, -1, -.95)) if KIND == 'section' else Vector((.6, -.75, -1.25))
sun.rotation_euler = way.to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new('Drawing', bpy.data.cameras.new('Drawing'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type, cam.data.clip_end = 'ORTHO', 1000
x, z, wide, high = VIEW
if KIND == 'section':
    cam.location, cam.rotation_euler = Vector((x, 60, z + high / 2)) * K, (radians(90), 0, radians(180))
else:
    cam.location = Vector((x, z, 60)) * K
cam.data.ortho_scale = wide * K
sc.render.engine = 'CYCLES'
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'
p.get_devices()
for d in p.devices:
    d.use = d.type == 'OPTIX'
c = sc.cycles
c.device, c.use_denoising, c.denoiser = 'GPU', True, 'OPENIMAGEDENOISE'
c.samples = 48 if DRAFT else 384
r = sc.render
r.film_transparent = True
r.resolution_x = 1400 if DRAFT else 3200
r.resolution_y = round(r.resolution_x * high / wide)
r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'
sc.view_settings.view_transform, sc.view_settings.look = 'Standard', 'None'
r.filepath = os.path.join(OUT, KIND + '.png')
bpy.ops.render.render(write_still=True)
