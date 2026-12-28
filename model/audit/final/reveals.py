"""Check which surfaces are actually visible through framed openings."""
import bpy,csv
from mathutils import Vector
from pathlib import Path
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
with Path(__file__).with_name("reveals.csv").open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['object','samples','dark or navy','other first surfaces'])
    for o in sorted(scene.objects,key=lambda o:o.name):
        if not any(k in o.name for k in ('arch_trim','Round tower window','Tower side passage','shutter_window','skull','Corner doorway')):continue
        from collections import Counter
        hits=Counter()
        a,b,c,d,e,f,g,h=map(Vector,o.bound_box)
        for i in range(1,8):
            for j in range(1,8):
                p=Vector((a.x+(g.x-a.x)*i/8,a.y-.035,a.z+(g.z-a.z)*j/8))
                ok,loc,normal,k,target,M=scene.ray_cast(dg,o.matrix_world@p,o.matrix_world.to_3x3()@Vector((0,1,0)),distance=.53)
                if ok:
                    m=target.evaluated_get(dg).data
                    hits[(target.name,m.materials[m.polygons[k].material_index].name)]+=1
                else:hits[('none','none')]+=1
        dark=sum(n for (obj,col),n in hits.items() if col in ('NAVY','DARK','LETTER_BLACK'))
        w.writerow([o.name,49,dark,repr({k:v for k,v in hits.items() if k[1] not in ('NAVY','DARK','LETTER_BLACK')})])
