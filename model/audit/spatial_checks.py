"""Run with Blender -b model/castle.blend -P model/audit/spatial_checks.py."""
from pathlib import Path
import bpy, json, csv
from mathutils import Vector
out=Path(__file__).resolve().parent
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
def ray(a,b):
    d=Vector(b)-Vector(a)
    ok,p,n,i,o,_=sc.ray_cast(dg,Vector(a),d.normalized(),distance=d.length)
    if not ok: return 'clear',None
    data=o.evaluated_get(dg).data
    return o.name+'/'+data.materials[data.polygons[i].material_index].name,p
def ground(x,y,z):
    name,p=ray((x,y,z),(x,y,-1))
    return name,round(p.z,4) if p is not None else None

rows=[]
for o in sorted(sc.objects,key=lambda o:o.name):
    if not any(k in o.name for k in ('arch_door','panel_door','arch_trim','Tower side passage','Corner doorway','Gate of No Return')):continue
    box=[o.matrix_world@Vector(p) for p in o.bound_box]
    c=sum(box,Vector())/8
    n=o.matrix_world.to_3x3()@Vector((0,-1,0))
    if o.name=='Gate of No Return': n=Vector((0,1,0))
    z=min(q.z for q in box)
    pt=c+n.normalized()*.155
    surface,h=ground(pt.x,pt.y,z+.11)
    rows.append((o.name,round(z,4),surface,h,round(z-h,4) if h!=None else None))
with (out/'sills.csv').open('w',newline='') as f:
    csv.writer(f).writerows([('Opening','Bottom','Outside sample','Surface Z','Difference'),*rows])

paths=[
('West',(-4.285,1.04),(-4.285,2.35),1.94),
('Front lower',(3.72,.28),(3.17,.4),1.59),
('Front upper',(3.10,.44),(2.55,1.125),1.87),
('Court front',(.23,2.27),(-.35,2.27),.45),
('Court rear',(.23,4.35),(-.35,4.35),.45),
('Balcony left',(-.32,2.82),(-.32,3.48),.75),
('Balcony right',(-.32,4.17),(-.32,3.49),.75),
('Fan front',(-.39,1.91),(-.632,1.70),.80),
('Fan rear',(-.40,4.52),(-.63,4.92),.88),
('Threshold',(-.11,-.125),(-.11,.37),.06),
('Corner stair',(3.23,5.06),(3.30,5.88),1.38),
('Gallery turn',(-4.29,2.3),(-4.29,5.05),1.86)]
with (out/'floor_samples.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Run','X','Y','First surface','Z'])
    for name,a,b,z in paths:
        seq=[]
        for i in range(81):
            x,y=Vector(a).lerp(Vector(b),i/80)
            obj,h=ground(x,y,.98+.56*i/80 if name=='Corner stair' else z)
            w.writerow([name,round(x,4),round(y,4),obj,h])
            if not seq or seq[-1]!=h: seq.append(h)
        print(name,seq[:24])
segments=[
('Corner out to in',(3.30,5.93,1.52),(3.21,4.92,.94)),
('Corner in to out',(3.21,4.92,.94),(3.30,5.93,1.52)),
('Upper gate',(.032,.22,1.5),(.032,.905,1.5)),
('Outer arch',(-.11,-.25,.09),(-.11,.29,.09)),
('Inner gate',(-.11,.29,.09),(-.11,.64,.09)),
('Under balcony',(.1,3.49,.86),(-1,3.49,.86)),
('Hall balcony',(.1,3.49,1.44),(-1,3.49,1.44)),
('Under stair',(.1,3.49,.42),(-1,3.49,.42)),
('West stair to gallery',(-4.28,1.95,1.82),(-4.28,2.38,1.82)),
('Rear side strip',(4.13,1.78,1.41),(4.13,5.88,1.41)),
('Upper stair to walk',(2.55,.84,1.989),(2.55,1.35,1.989)),
('Front walk',(1,1.26,1.95),(3.10,1.26,1.95)),
('Long walk',(3.64,1.74,1.95),(3.64,4.95,1.95)),
('Rear walk',(-.74,5.62,1.95),(3.4,5.62,1.95))]
with (out/'passages.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Probe','Start','End','First hit','Location'])
    for name,a,b in segments:
        obj,p=ray(a,b)
        w.writerow([name,a,b,obj,tuple(round(t,4) for t in p) if p else ''])
        print(name,obj,p)

