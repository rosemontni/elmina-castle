import bpy,bmesh
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    if o.name=='COURT+y arch_trim':
        from mathutils import Vector
        for z in [.1,.35,.59]:
            pt=o.matrix_world@Vector((0,-.01,z))
            print('arch',pt,bpy.context.scene.ray_cast(dg,pt,(0,1,0))[:5])
    if not any(t.area==0 for t in o.evaluated_get(dg).data.loop_triangles):continue
    w=o.modifiers.new('Seams','WELD')
    for d in [1e-6,1e-5,.00005,.0001]:
        w.merge_threshold=d
        bpy.context.view_layer.update()
        mesh=o.evaluated_get(dg).data
        bm=bmesh.new()
        bm.from_mesh(mesh)
        print(o.name,d,sum(t.area==0 for t in mesh.loop_triangles),sum(not e.is_manifold or not e.is_contiguous for e in bm.edges))
        bm.free()
