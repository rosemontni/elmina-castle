from pathlib import Path
import sys,bmesh
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import components as c
for o in [c.arch_trim(.14,.32),c.arch_trim(.4,.53),c.arched_bridge(.62,.4,.07),c.arched_bridge(),c.gate_portal(),
          c.lower_stair(),c.balcony_stair(),c.beehive_steps(treads=4),c.beehive_steps()]:
    bm=bmesh.new()
    bm.from_mesh(o.data)
    flat=sum(t.area<1e-12 for t in o.data.loop_triangles)
    bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    print(o.name,flat,bad,min(t.area for t in o.data.loop_triangles))
    bm.free()
    assert not flat and not bad

stage = c.paving([(-.66,1.67),(-.28,1.67),(-.28,2.67),(.15,2.67),
                  (.15,4.29),(-.28,4.29),(-.28,5.06),(-.66,5.06)],.28,8,.20)
assert all(t.area>0 for t in stage.data.loop_triangles)
print('Clipped stage paving passed')

from mathutils.bvhtree import BVHTree
def tree(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices],
                                [tuple(f.vertices) for f in o.data.polygons])

for w,h,t in ((.62,.4,.07),(.75,.42,.08)):
    bridge=tree(c.arched_bridge(w,h,t))
    assert len(c.BRIDGE_PORTS)==9
    for x,z in c.BRIDGE_PORTS:
        assert bridge.ray_cast((x*w,-1,z*h),(0,1,0))[0] is None
        assert bridge.ray_cast(((x+.024)*w,-1,(z+.065)*h),(0,1,0))[0] is not None
    assert bridge.ray_cast((0,-1,h*.25),(0,1,0))[0] is None

bal=tree(c.balcony_stair())
for sign in (-1,1):
    heights=[bal.ray_cast((sign*(.18+.0648*(i+.5)),-.33,2),(0,0,-1))[0].z for i in range(5)]
    assert all(a>b for a,b in zip(heights,heights[1:]))
    assert min(heights)*1.33-.117>.004
    assert bal.ray_cast((sign*.147,-1,.55),(0,1,0))[0] is not None
assert bal.ray_cast((0,-1,.165),(0,1,0))[0] is None
steps=tree(c.lower_stair())
for i in range(5):
    for f,open_gap in ((.10+i*.2,False),(.19+i*.2,True)):
        pos=(3.16+(.435*f),.415-.115*f,2)
        hit=steps.ray_cast(pos,(0,0,-1))[0]
        assert (hit is None)==open_gap
for n in (4,6):
    fan=tree(c.beehive_steps(.30,.37,n))
    levels={round(fan.ray_cast((i*.002,-i*.002,1),(0,0,-1))[0].z,4)
            for i in range(1,106) if min(abs(i*.002*2**.5-.30*(1-.635*j/(n-1))) for j in range(n))>.004}
    assert len(levels)==n,levels
print("Bridge, lower stair, balcony, fan heights and stage clearance passed")
