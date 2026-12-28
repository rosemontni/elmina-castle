"""Run in Blender with --factory-startup --python-exit-code 1 -P model/test_components.py."""
import sys
from pathlib import Path
import bpy
import bmesh

root = Path(__file__).resolve().parent
sys.path.insert(0,str(root))
sys.dont_write_bytecode = True
import components as c

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 1320
scene.render.resolution_percentage = 100
scene.render.filepath = str(root/'previews'/'components.png')
scene.world.color = (.85,.83,.81)


def show(obj,x,z,scale=1,tilt=0,turn=0):
    mesh = obj.data
    assert not mesh.validate(verbose=True),obj.name
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bad = sum(not e.is_manifold for e in bm.edges)
    print(obj.name,len(mesh.loop_triangles),'triangles',bad,'open edges',flush=True)
    bm.free()
    assert bad == 0, obj.name
    assert obj.scale[:] == (1,1,1)
    obj.location = (x,.3199 if obj.name in ("title","dates","signature","skull","gate") else 0,z)
    obj.scale = (scale,)*3
    obj.rotation_euler = (tilt,0,turn)


show(c.gate_portal(),-1.55,.47,1,.12,.15)
show(c.gate_relief(),.23,.63,1.15,.09,.16)
for i,fn in enumerate([c.shutter_window,c.panel_window,c.arch_shutter,
                       c.panel_door,c.arch_door,c.arch_trim]):
    show(fn(.28,.26 if i<3 else .49,i+1) if i<5 else fn(.28,.45),
         1.38+.48*(i%3),1.49 if i<3 else .62,1.33,.04,.09)
show(c.timber_stair(),-2.06,-.51,.72,.42,-.55)
show(c.balcony_stair(),-.84,-.57,.93,.32,.26)
show(c.beehive_steps(),.18,-.52,1.8,.45,-.68)
show(c.arched_bridge(),1.74,-.54,1.7,.24,-.2)
show(c.paving([(-1.13,-.7),(1.13,-.7),(1.13,.7),(-1.13,.7)],0,45),-1.42,-1.55,1,1.45)
for kind,x,z,s in [('title',1.24,-.94,1.42),('dates',1.24,-1.13,1.42),
                   ('gate',.55,-1.65,1.84),('signature',1.49,-1.65,1.32),
                   ('skull',2.25,-1.65,1.63)]:
    show(c.lettering(kind),x,z,s)
back = c.Parts()
back.box(0,.32,-3,7,.1,6)
back.finish('Backdrop',0)
bpy.ops.object.camera_add(location=(0,-9,-.13),rotation=(1.5707963,0,0))
scene.camera = bpy.context.object
scene.camera.data.type = 'ORTHO'
scene.camera.data.ortho_scale = 5.6
bpy.ops.object.light_add(type='AREA',location=(-2,-5,3))
lamp = bpy.context.object
lamp.rotation_euler = (-lamp.location).to_track_quat('-Z','Y').to_euler()
lamp.data.energy = 660
lamp.data.size = 5
bpy.ops.render.render(write_still=True)

