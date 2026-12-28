"""Blender -b model/castle.blend -P model/audit/visibility.py. Read-only visibility sampling."""
import bpy, json, csv, math, random, bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
root=Path(__file__).resolve().parent
cams=json.loads((root.parents[1]/'survey'/'cameras.json').read_text())
dg=bpy.context.evaluated_depsgraph_get()
verts=[]; faces=[]; samples={}; roofs={}
for o in sorted(bpy.context.scene.objects,key=lambda x:x.name):
    if o.type!='MESH': continue
    obj=o.evaluated_get(dg)
    m=obj.data
    n=len(verts)
    verts.extend(obj.matrix_world@v.co for v in m.vertices)
    tris=[tuple(n+i for i in t.vertices) for t in m.loop_triangles]
    faces.extend(tris)
    def area(t):
        a,b,c=(verts[i] for i in t)
        return (b-a).cross(c-a).length
    sel=sorted(tris,key=area,reverse=True)
    samples[o.name]=[(verts[i]+verts[j]+verts[k])/3 for i,j,k in sel[:36]+random.Random(42).sample(sel,min(80,len(sel)))]
    if 'roof' in o.name.lower():
        bm=bmesh.new();bm.from_mesh(m)
        chunks=[]
        for v in bm.verts:
            if v.tag:continue
            stack=[v]; pts=[];v.tag=True
            while stack:
                u=stack.pop();pts.append(obj.matrix_world@u.co)
                for e in u.link_edges:
                    w=e.other_vert(u)
                    if not w.tag:
                        w.tag=True;stack.append(w)
            chunks.append((len(pts),*[round(q,3) for q in sum(pts,Vector())/len(pts)]))
        roofs[o.name]=chunks
        bm.free()
(root/'roof-islands.json').write_text(json.dumps(roofs,indent=1))
tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
with (root/'visibility.csv').open('w',newline='') as f:
    writer=csv.writer(f); writer.writerow(['Object','views',*cams])
    for name,points in samples.items():
        cells=[]
        for v,c in cams.items():
            eye=Vector(c['C']); R=Matrix(c['R']); hits=[]
            for point in points:
                delta=point-eye
                x,y,z=R@delta
                if z<=0:continue
                scale=c['f']/z*(1+c['k']*(x*x+y*y)/(z*z))
                u,w=600+x*scale,451.75+y*scale
                if 0<=u<1200 and 0<=w<904 and tree.ray_cast(eye,delta.normalized(),delta.length-.00005)[0] is None:
                    hits.append((u,w))
            if hits:
                a,b=zip(*hits)
                cells.append('%d:%d,%d'%(len(hits),sum(a)/len(a),sum(b)/len(b)))
            else: cells.append('')
        writer.writerow([name,sum(bool(q) for q in cells),*cells])


