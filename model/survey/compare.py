"""Render the model from the solved photo cameras, for side by side checks.
  blender -b model/castle.blend -P model/survey/compare.py -- OUTDIR R B L F
"""
import json, os, sys
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:]
out, views = args[0], args[1:]
cams = json.load(open(os.path.join(HERE, 'cameras.json')))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = t; pr.get_devices(); break
    except Exception:
        pass
for d in pr.devices:
    d.use = True
sc.cycles.device = 'GPU'
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1200, 904
sc.view_settings.view_transform = 'Standard'
w = sc.world or bpy.data.worlds.new('W')
sc.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, .95, .88, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .55
l = bpy.data.objects.new('key', bpy.data.lights.new('key', 'AREA'))
l.data.energy, l.data.size = 900, 4
l.location = (3, 9, 9)
l.rotation_euler = (l.location * -1 + __import__('mathutils').Vector((0, 3, 0))).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(l)
for v in views:
    c = cams[v]
    cam = bpy.data.objects.new(v, bpy.data.cameras.new(v))
    sc.collection.objects.link(cam)
    R = Matrix(c['R'])
    M = Matrix((R[0], -R[1], -R[2])).transposed().to_4x4()
    M.translation = c['C']
    cam.matrix_world = M
    cam.data.sensor_width = 36
    cam.data.lens = c['f'] / 1200 * 36
    cam.data.clip_start = .05
    sc.camera = cam
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.filepath = os.path.join(out, v + '.jpg')
    bpy.ops.render.render(write_still=True)
