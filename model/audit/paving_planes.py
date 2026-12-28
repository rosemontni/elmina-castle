"""Blender -b model/castle.blend -P model/audit/paving_planes.py"""
from pathlib import Path
import bpy,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1]
names=set(json.loads((root/'audit/planes.json').read_text()))
cams=json.loads((root/'survey/cameras.json').read_text())
verts=[];faces=[];areas={}
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    data=o.data
    if o.name in names:
        p=max((f for f in data.polygons if data.materials[f.material_index].name=='GROUT' and f.normal.z>.9),key=lambda f:f.area)
        pts=[o.matrix_world@data.vertices[i].co for i in p.vertices]
        areas[o.name]=(round(pts[0].z,4),[(round(q.x,6),round(q.y,6)) for q in pts])
        continue
    n=len(verts)
    verts.extend(o.matrix_world@v.co for v in data.vertices)
    faces.extend(tuple(i+n for i in t.vertices) for t in data.loop_triangles)
tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
output={}
for name,(z,poly) in sorted(areas.items()):
    xmin,ymin=np.min(poly,axis=0)
    xmax,ymax=np.max(poly,axis=0)
    w,h=np.ceil((np.array([xmax-xmin,ymax-ymin]))*40).astype(int)+1
    views=['C1','C2','C3'] if name.split()[0] in ('Walk','Stage','Courtyard') else ['F','FL','L','R','FR','B','BL']
    masks=np.zeros((len(views),h,w),np.uint8)
    for j,v in enumerate(views):
        cam=cams[v];eye=Vector(cam['C'])
        for row in range(h):
            for col in range(w):
                pt=Vector((xmin+col/40,ymax-row/40,z+.009))
                delta=eye-pt
                if tree.ray_cast(pt,delta.normalized(),delta.length)[0] is None:
                    masks[j,row,col]=255
    output[name]=masks
    print(name,z,len(poly),flush=True)
(root/'audit/planes.json').write_text(json.dumps(areas))
np.savez_compressed(root/'audit/sightlines.npz',**output)

