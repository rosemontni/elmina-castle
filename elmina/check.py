"""Quick check views of model B (owner: Claude).
  blender -b elmina/elmina.blend -P elmina/check.py -- OUTDIR [view ...]
"""
import os
import sys
from math import pi

import bpy
from mathutils import Vector

K = 1 / 7
VIEWS = {  # eye, target in metres, focal length; None = parallel, last value = width in metres
    'entrance': ((-30, -105, 62), (0, 2, 0), 42), 'sea': ((130, -60, 60), (8, 4, 0), 45), 'rear': ((-60, 110, 60), (0, 6, 0), 42),
    'court': ((50, 3, 15), (0, 12, 5), 22), 'west': ((-110, -40, 45), (-20, 6, 2), 45), 'gate': ((-6, -48, 8), (6, -10, 5), 32),
    'bridges': ((-7, -31, 5), (5, -19, 2), 26), 'small-far': ((-13, 1.2, 9.5), (-13, 11.7, 7.5), 16), 'small-hall': ((-17, 6, 10.5), (-9, 6, 6), 15), 'small-gallery': ((-9.6, 10.5, 6), (-17, 2.5, 6.5), 14),
    'front': ((24, 11, 9), (0, 10.4, 8), 28), 'cell': ((23, 25, 1.7), (40, 25, 1.7), 18),
    'arcade': ((-24, -30, 22), (-14, -5, 9), 30), 'round': ((-62, 45, 40), (-24, 14, 8), 45),
    'terrace': ((67.5, -12, 7.2), (57, 2, 8.5), 24), 'block': ((22, 0.8, 1.8), (42, 9, 4.2), 24), 'wing': ((30, 21, 11), (13, 0, 7.5), 26), 'north': ((-34, 62, 34), (-15, 22, 8), 40),
    'top': ((0, 0, 300), (0, 0, 0), None, 165), 'se': ((300, 2, 6), (0, 2, 6), None, 100), 'nw': ((-300, 2, 6), (0, 2, 6), None, 100),
    'sw': ((0, -300, 6), (0, 2, 6), None, 170)}

args = sys.argv[sys.argv.index('--') + 1:]
out, names = args[0], args[1:] or list(VIEWS)
s = bpy.context.scene
s.render.engine = 'CYCLES'
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'
p.get_devices()
for d in p.devices:
    d.use = d.type == 'OPTIX'
s.cycles.device, s.cycles.samples, s.cycles.use_denoising = 'GPU', 48, True
s.render.resolution_x, s.render.resolution_y = 1600, 1000
w = s.world or bpy.data.worlds.new('w')
s.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .68, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .7
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy, sun.data.angle = 3, .03
sun.rotation_euler = (.75, .15, -.6)
s.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
s.collection.objects.link(cam)
s.camera = cam
for n in names:
    eye, at, f, *wide = VIEWS[n]
    cam.location = Vector(eye) * K
    q = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y')
    cam.rotation_euler = (0, 0, 0) if n == 'top' else q.to_euler()
    cam.data.type = 'PERSP' if f else 'ORTHO'
    if f:
        cam.data.lens = f
    else:
        cam.data.ortho_scale = wide[0] * K
    cam.data.clip_end = 200
    s.render.image_settings.file_format = 'JPEG'
    s.render.filepath = os.path.join(out, n + '.jpg')
    bpy.ops.render.render(write_still=True)
