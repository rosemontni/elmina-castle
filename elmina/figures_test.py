"""Still pictures of the realistic people in the castle, before they go into the film (owner: Claude). First make the people with figures.py.
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/figures_test.py -- OUT.png room PEOPLE.blend [--draft] [--light 45] [--size 1920]
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/figures_test.py -- OUT.png court SOLDIER.blend [--draft]"""
import json
import os
import sys
from math import radians

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]
import render as day
from hinges import set_lift, set_open

K, sc = 1 / 7, bpy.context.scene
opt = lambda name, d: float(args[args.index(name) + 1]) if name in args else d
PLACES = [70, 35, 160, 60]                                         # rows of people["400"] in web/room.json


def bring(path):
    """Load people made in metres and fit their materials to the castle's scale."""
    new = []
    for one in path.split(','):
        with bpy.data.libraries.load(one) as (src, dst):
            dst.objects = src.objects
        new += dst.objects
    for o in new:
        sc.collection.objects.link(o)
    for m in {s.material for o in new for s in o.material_slots if s.material}:
        for n in m.node_tree.nodes:
            if n.type == 'BUMP':
                n.inputs['Distance'].default_value *= K
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs['Subsurface Scale'].default_value *= K
    bpy.context.view_layer.update()
    return sorted((o for o in new if o.type == 'EMPTY'), key=lambda o: o.name)


def outline(e, turn=0):
    """Size of a person on the floor and the middle of it."""
    r = Matrix.Rotation(turn, 4, 'Z')
    p = [r @ v.co for o in e.children for v in o.data.vertices]
    lo, hi = [min(q[i] for q in p) for i in (0, 1)], [max(q[i] for q in p) for i in (0, 1)]
    return (hi[0] - lo[0], hi[1] - lo[1]), Vector(((hi[0] + lo[0]) / 2, (hi[1] + lo[1]) / 2, 0))      # with the cloth


day.DRAFT = True
cam = day.setup()
day.sky(41, 128)
set_lift(0)
set_open(.95)
group = bring(args[2])
if args[1] == 'room':
    rows = json.load(open(os.path.join(HERE, '..', 'web', 'room.json')))['people']['400']
    for e, i in zip(group, PLACES):
        x, y, deg, w, d, h, pose = rows[i]
        turn = radians(90) if pose == 'lie' else 0
        if str(i) in args[args.index('--flip') + 1].split(',') if '--flip' in args else False:      # the outline is the same both ways round
            deg += 180
        size, mid = outline(e, turn)
        print('>', e.name, pose, 'outline %.2f x %.2f, in the simulation %.2f x %.2f' % (*size, w, d), flush=True)
        e.matrix_world = Matrix.Translation(Vector((14.75 + x, 22.7 + y, .02)) * K) @ Matrix.Rotation(radians(deg), 4, 'Z') @ Matrix.Scale(K, 4) @ Matrix.Translation(-mid) @ Matrix.Rotation(turn, 4, 'Z')
    eye, at, lens, light = (24.5, 24.5, 1.05), (27.05, 24.0, .40), 30, 45
else:
    e = group[0]
    spot = Vector((27.6, 14.6, 3))
    bpy.context.view_layer.update()
    for o in e.children:
        o.hide_viewport = True
    hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), spot * K, Vector((0, 0, -1)))
    for o in e.children:
        o.hide_viewport = False
    z = hit[1].z / K
    print('> floor', round(z, 3), hit[4].name)
    e.matrix_world = Matrix.Translation(Vector((spot.x, spot.y, z + .004)) * K) @ Matrix.Rotation(radians(-62), 4, 'Z') @ Matrix.Scale(K, 4)
    eye, at, lens, light = (25.0, 12.9, z + 1.45), (27.75, 14.75, z + 1.02), 34, 0
if '--eye' in args:
    j = args.index('--eye')
    eye, at = (tuple(float(v) for v in args[j + n].split(',')) for n in (1, 2))
r = sc.render
w = int(opt('--size', 1000))
r.resolution_x, r.resolution_y, r.resolution_percentage = w, round(w * 9 / 16), 100
sc.cycles.samples, sc.cycles.adaptive_threshold = (64, .05) if '--draft' in args else (1024, .008)
sc.cycles.denoiser, sc.cycles.denoising_prefilter, sc.cycles.denoising_quality = 'OPENIMAGEDENOISE', 'ACCURATE', 'HIGH'      # the other one leaves dark specks
sc.cycles.adaptive_min_samples = 128
sc.cycles.max_bounces, sc.cycles.diffuse_bounces = 12, 10
cam.data.sensor_width, cam.data.lens = 36, opt('--lens', lens)
cam.location = Vector(eye) * K
cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
stops = opt('--light', light) / 10                                 # open the lens in the light itself: the denoiser needs normal brightness
for l in bpy.data.lights:
    l.energy *= 2 ** stops
for n in sc.world.node_tree.nodes:
    if n.type == 'BACKGROUND':
        n.inputs['Strength'].default_value *= 2 ** stops
sc.view_settings.exposure = 0
sc.cycles.sample_clamp_indirect = 4 * 2 ** stops
r.filepath, r.image_settings.file_format = args[0], 'PNG'
bpy.ops.render.render(write_still=True)
