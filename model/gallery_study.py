"""Build an independent gallery study from the assembled castle.
blender -b --factory-startup --python-exit-code 1 -P model/gallery_study.py -- render
"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(root))
import environment as env

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
with bpy.data.libraries.load(str(root/'castle.blend'),link=False) as (src,dst):
    assert 'Castle' in src.collections
    dst.collections = ['Castle']
castle = dst.collections[0]
scene.collection.children.link(castle)
room = bpy.data.collections.new('Gallery')
scene.collection.children.link(room)
gallery = env.build_gallery()
for obj in gallery.values():
    room.objects.link(obj)
    scene.collection.objects.unlink(obj)

# Signed distance to each boundary of the convex rope perimeter.
import numpy as np
points = np.asarray(env.POSTS)
edges = np.roll(points,-1,axis=0)-points
inward = np.column_stack((-edges[:,1],edges[:,0]))/np.linalg.norm(edges,axis=1)[:,None]
vertices = np.asarray([tuple(obj.matrix_world @ Vector(p)) for obj in castle.all_objects
                       if obj.type=='MESH' for p in obj.bound_box])
clearance = (vertices[:,:2] @ inward.T - np.sum(points*inward,axis=1)).min()
print('Castle objects',len(castle.all_objects),'minimum box clearance',clearance,flush=True)
assert clearance>.15
assert len(gallery['White rope'].data.splines)==len(points)
scene.world = bpy.data.worlds.new('Ambient')
scene.world.color = (.33,.37,.45)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 20
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.render.resolution_x,scene.render.resolution_y = 1920,1200
scene.render.resolution_percentage = 100
scene.render.filepath = '//gallery-study.png'


def aim(obj,target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


for pos,target,power,size,color in [
        ((-5,-4,10),(0,3,1),2150,5,(1,.88,.75)),
        ((6,8,10),(1,4,2),1650,5,(1,.94,.83)),
        ((13.4,3,6),(0,3,1),1850,8,(.8,.88,1)),
        ((1,-7,6),(0,2,1),530,6,(.87,.92,1))]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    light = bpy.context.object
    light.data.energy,light.data.size,light.data.color = power,size,color
    aim(light,target)

for frame,name,pos,target,lens in [
        (1,'Gallery overview',(-8,-11.6,8.65),(0,3.2,.53),36),
        (2,'Main entrance',(0,-6.6,3.24),(0,.6,1.25),39),
        (3,'Courtyard',(4.95,3.3,5.24),(-.53,3.42,1.23),32),
        (4,'Rear gate',(.2,13.4,5.6),(0,4.2,1.02),25)]:
    bpy.ops.object.camera_add(location=pos)
    cam = bpy.context.object
    cam.name,cam.data.lens = name,lens
    aim(cam,target)
    scene.timeline_markers.new(name,frame=frame).camera = cam
    if frame==1:
        scene.camera = cam
scene.frame_end = 4
scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space = area.spaces.active
        space.region_3d.view_perspective = 'CAMERA'
        space.shading.color_type = 'MATERIAL'
        space.overlay.show_overlays = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'previews'/'gallery-study.blend'),compress=True)
if 'render' in sys.argv:
    bpy.ops.render.render(write_still=True)


