import bpy
from collections import Counter
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
seen=Counter()
for x in range(-29,31):
    for y in range(1,6):
        hit,p,n,i,o,_=sc.ray_cast(dg,(x/10,y/10,.035),(0,0,-1))
        if hit:
            mesh=o.evaluated_get(dg).data
            seen[o.name,mesh.materials[mesh.polygons[i].material_index].name,round(p.z,2),round(n.z,1)]+=1
print(seen.most_common(12))
