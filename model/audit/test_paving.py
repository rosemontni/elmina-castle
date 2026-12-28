"""Run in Blender with --factory-startup --background."""
from pathlib import Path
import sys,bmesh
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import components as c
from paving_data import AREAS,STONES
assert len(AREAS)==11 and AREAS.keys()==STONES.keys()
for name,stones in STONES.items():
    mesh=c.traced_paving(name).data
    assert not mesh.validate(verbose=True),name
    bm=bmesh.new()
    bm.from_mesh(mesh)
    flat=sum(t.area<1e-12 for t in mesh.loop_triangles)
    bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    bm.free()
    print(name,len(stones),len(mesh.loop_triangles),flat,bad)
    if flat: print(next([tuple(mesh.vertices[i].co) for i in t.vertices] for t in mesh.loop_triangles if t.area<1e-12))

    assert not flat and not bad,name
