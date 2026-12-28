"""Headless gallery study using only a grey footprint proxy."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
sys.path.insert(0,str(root))
sys.dont_write_bytecode = True
import environment as env

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
scene = bpy.context.scene
gallery = env.build_gallery()
assert len(gallery)==6
for obj in gallery.values():
    assert obj.type in ('MESH','CURVE')
    if obj.type=='MESH':
        assert not obj.data.validate(verbose=True),obj.name
assert abs(gallery['Oak strips'].bound_box[0][2]-env.FLOOR)<1e-5
bpy.ops.mesh.primitive_cube_add(location=(0,3.35,.55))
box = bpy.context.object
box.dimensions = (10.6,7.1,2.7)
box.data.materials.append(env.material('proxy',(.37,.37,.37))[0])
scene.world = bpy.data.worlds.new('Test')
scene.world.color = (.32,.32,.32)
for location,target,power,size in [((-6,-2,11),(0,3,0),2300,6),
                                    ((4,8,10),(2,4,0),1600,5),
                                    ((14.4,4,5),(0,4,4),3200,9)]:
    bpy.ops.object.light_add(type='AREA',location=location)
    lamp = bpy.context.object
    lamp.rotation_euler = (Vector(target)-lamp.location).to_track_quat('-Z','Y').to_euler()
    lamp.data.energy = power
    lamp.data.size = size
bpy.ops.object.camera_add(location=(-15,-4,7.6))
scene.camera = cam = bpy.context.object
cam.rotation_euler = (Vector((0,3.35,.48))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens = 32
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.filepath = str(root/'previews'/'environment.png')
bpy.ops.render.render(write_still=True)
