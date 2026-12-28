"""Run with Blender -b model/castle.blend --python-exit-code 1 -P model/audit/render_checks.py"""
import json,sys,csv,bpy,bmesh
from pathlib import Path
from mathutils import Matrix, Vector
from datetime import datetime,timezone

out=Path(__file__).resolve().parent
model_root=out.parent
out=out/'counts'
sys.path.insert(0,str(model_root))
sys.dont_write_bytecode=True
import environment
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
with (out/'mesh.csv').open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['object','triangles','boundary edges','other non-manifold edges','near zero faces','inconsistent edges','zero area triangles'])
    for o in sorted(sc.objects,key=lambda o:o.name):
        if o.type!='MESH':continue
        data=o.evaluated_get(dg).data
        bm=bmesh.new()
        bm.from_mesh(data)
        writer.writerow([o.name,len(data.loop_triangles),sum(e.is_boundary for e in bm.edges),
             sum(not e.is_manifold and not e.is_boundary for e in bm.edges),
             sum(p.calc_area()<1e-10 for p in bm.faces),
             sum(e.is_manifold and not e.is_contiguous for e in bm.edges),sum(t.area==0 for t in data.loop_triangles)])
        bm.free()
stamp=datetime.fromtimestamp(Path(bpy.data.filepath).stat().st_mtime,timezone.utc)
(out/'source.txt').write_text(Path(bpy.data.filepath).name+' '+stamp.isoformat())
environment.build_gallery()
sc.render.engine='CYCLES'
sc.cycles.samples=3
sc.cycles.max_bounces=4
sc.cycles.use_denoising=True
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1200,904,100
sc.world=bpy.data.worlds.new('Gallery')
sc.world.color=(.42,.43,.46)
for pos,power,size,col in [((-5,-4,10),2050,5,(1,.9,.78)),((6,8,10),1700,5,(1,.94,.87)),((13,3,6),1600,8,(.84,.9,1)),((1,-7,6),540,6,(.87,.92,1))]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    light=bpy.context.object
    light.data.energy,light.data.size,light.data.color=power,size,col
    light.rotation_euler=(Vector((0,3,1))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
cams=json.loads((model_root/'survey/cameras.json').read_text())
for v in ('C2','C3','C1','F2','R','B','F','L','FR','FL','BL'):
    c=cams[v]
    r=Matrix(c['R'])
    m=Matrix((r[0],-r[1],-r[2])).transposed().to_4x4()
    m.translation=c['C']
    cam.matrix_world=m
    cam.data.lens=c['f']*36/1200
    cam.data.clip_start=.03
    sc.render.filepath=str(out/(v+'.png'))
    bpy.ops.render.render(write_still=True)


