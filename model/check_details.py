"""Blender -b --factory-startup --python-exit-code 1 -P model/check_details.py
Pass -- render to also render the entrance study. Only writes in previews/.
"""
import json
from math import pi, cos, sin
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parent
sys.path.insert(0,str(root))
sys.dont_write_bytecode = True
import components as c
import gate_details as ornament


def check_letters(kind,width):
    obj = c.lettering(kind)
    rings = json.loads((root/'lettering'/(kind+'.json')).read_text())
    xs = [x for ring in rings for x,z in ring]
    scale = width/(max(xs)-min(xs))
    signed = sum(x*v-z*u for ring in rings
                 for (x,z),(u,v) in zip(ring,ring[1:]+ring[:1]))
    expected = abs(signed)*scale**2/2
    mesh = obj.data
    area = sum(t.area for t in mesh.loop_triangles
               if all(abs(mesh.vertices[i].co.y+.002)<.00001 for i in t.vertices))
    print(kind,'cap area / traced ink',round(area/expected,5))
    assert abs(area/expected-1)<.015,kind
    assert abs(obj.dimensions.x-width)<.0001
    return obj


def check_openings(obj,openings,solid):
    mesh = obj.data
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices],
                                [p.vertices[:] for p in mesh.polygons])
    for x,z in openings+solid:
        hit = tree.ray_cast((x,-2,z),(0,1,0))[0]
        assert (hit is None)==((x,z) in openings),(obj.name,x,z,hit)


def place(obj,x,y,z,angle=0):
    obj.location = (x,y,z)
    obj.rotation_euler.z = angle
    return obj


def facade():
    # Local placement study only. Claude owns the full castle layout.
    portal = place(c.gate_portal(),0,-.62,0)
    check_openings(portal,[(0,.1),(0,.77),(-.57,.36),(.57,.36)],
                   [(0,.92),(.58,.13),(-.86,.26)])
    place(ornament.keystone(),0,-.62,0)
    place(c.gate_relief(),0,0,1.32)
    place(ornament.crown_band(),0,0,1.32)
    m = c.Parts()
    opening = c.arch(.81,1.18)
    outline = [opening[0]]+opening[:0:-1]+[(1,0),(1,2.64),(-1,2.64),(-1,0)]
    m.profile(outline,0,.58,holes=[[(x+u,2.4+v) for u,v in
              [(-.083,-.063),(.083,-.063),(.083,.063),(-.083,.063)]] for x in (-.52,.52)])
    m.box(0,-.028,2.63,2.07,.66,.041,'CAP')
    m.box(0,.59,0,6.6,.62,3.48)
    m.box(0,.55,3.48,6.69,.7,.053,'CAP')
    for s in (-1,1):
        m.box(2.15*s,.16,0,2.3,.43,1.91)
        for i in range(5):
            x = s*(1.155+.466*i)
            if s<0 and i<2: continue
            m.box(x,.16,1.91,.29,.43,.17)
            m.box(x,.155,2.08,.302,.44,.027,'CAP')
        m.box(2.15*s,-.86,0,2.3,.24,.135)
        m.box(2.15*s,-.873,.135,2.3,.26,.026,'CAP')
    m.box(0,-1,-.145,6.6,2.25,.145)
    m.box(0,-.98,-.44,6.56,2.21,.295,'BASE')
    m.finish('Study | wall and plinth',.008)
    place(c.arch_trim(.77,1.15,.034,.025),0,.395,0)
    for i in range(-5,6):
        for j in range(2):
            if i in (-3,-2) or (j==0 and abs(i)<2): continue
            place(c.shutter_window(.302,.295,2*i+j),i*.56,.589,2.24+.547*j)
    for j in range(3):
        place(c.panel_window(.316,.365,j),-1.55,-.193,1.16+j*.744)
    tower = c.Parts()
    for z,r,h,col in [(0,.56,3.38,'WALL'),(3.38,.595,.062,'CAP')]:
        tower.flat([(-1.55+r*sin((i+.5)*pi/4),.325-r*cos((i+.5)*pi/4))
                    for i in range(8)],z,h,col)
    tower.finish('Study | octagonal tower',.007)
    for s in (-1,1):
        for j in range(3):
            place(c.panel_window(.301,.365,j),-1.55+s*.366,-.041,1.16+j*.744,s*pi/4)
    place(check_letters('title',1.75),2.11,.159,1.695)
    place(check_letters('dates',1.8),2.11,.159,1.581)
    for kind,width in [('signature',.42),('gate',.62),('skull',.36)]:
        obj = check_letters(kind,width)
        bpy.data.objects.remove(obj,do_unlink=True)
    bridge = c.arched_bridge()
    check_openings(bridge,[(0,.09)]+[(x*.75,z*.42) for x,z in c.BRIDGE_PORTS],
                   [(.18,.07),(0,.24)])
    bpy.data.objects.remove(bridge,do_unlink=True)
    c.paving([(-3.29,-.615),(3.29,-.615),(3.29,.14),(1,.14),
              (1,0),(.4,0),(.4,.45),(-.4,.45),(-.4,0),(-3.29,0)],.001,14)


def studio():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x,scene.render.resolution_y = 1680,1000
    scene.render.resolution_percentage = 100
    assert scene.world.node_tree is not None
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (.32,.37,.46,1)
    bg.inputs[1].default_value = .52
    scene.render.film_transparent = False
    target = Vector((0,0,1.62))
    bpy.ops.object.camera_add(location=(1.7,-12,3.72))
    cam = scene.camera = bpy.context.object
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 8.38
    for pos,power,size,color in [((-5,-3,6),660,2.8,(1,.87,.73)),
                                 ((4,-4,3),230,4,(.8,.89,1)),
                                 ((1,2,6),530,3,(1,.92,.76))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        light = bpy.context.object
        light.rotation_euler = (target-light.location).to_track_quat('-Z','Y').to_euler()
        light.data.energy,light.data.size,light.data.color = power,size,color
    bpy.ops.object.select_all(action='DESELECT')
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective = 'CAMERA'
            a.spaces.active.shading.color_type = 'MATERIAL'
            a.spaces.active.overlay.show_overlays = False
    scene.render.filepath = '//details.png'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'previews'/'details.blend'),compress=True)
    if 'render' in sys.argv:
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    facade()
    studio()


