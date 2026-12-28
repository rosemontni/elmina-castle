"""Independent binary checks of the local, uncompressed Three.js export."""
from pathlib import Path
import json,struct
import numpy as np
out=Path(__file__).resolve().parent
file=out.parents[2]/'web/castle.glb'
data=file.read_bytes()
magic,v,size,n,kind=struct.unpack_from('<4sIII4s',data)
assert (magic,v,size,kind)==(b'glTF',2,len(data),b'JSON')
doc=json.loads(data[20:20+n])
length,kind=struct.unpack_from('<I4s',data,20+n)
assert kind==b'BIN\0' and length+28+n==size and size<12*1024**2
def read(index):
    a=doc['accessors'][index]
    view=doc['bufferViews'][a['bufferView']]
    dt=np.dtype({5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
    width={'VEC3':3,'SCALAR':1}[a['type']]
    stride=view.get('byteStride',dt.itemsize*width)
    start=view.get('byteOffset',0)
    off=a.get('byteOffset',0)
    assert start+view['byteLength']<=length
    assert off+(a['count']-1)*stride+dt.itemsize*width<=view['byteLength']
    return np.ndarray((a['count'],width),dt,data,28+n+start+off,(stride,dt.itemsize))
counts={}
points=[]
bad=flat=0
for mesh in doc['meshes']:
    for prim in mesh['primitives']:
        assert prim.get('mode',4)==4
        p=read(prim['attributes']['POSITION'])
        normals=read(prim['attributes']['NORMAL'])
        idx=read(prim['indices']).reshape(-1,3)
        assert idx.max()<len(p)==len(normals)
        assert np.isfinite(p).all() and np.isfinite(normals).all()
        bad+=int(np.count_nonzero(abs(np.linalg.norm(normals,axis=1)-1)>.001))
        tris=p[idx].astype('float64')
        area=np.linalg.norm(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]),axis=1)/2
        flat+=int((area==0).sum())
        name=doc['materials'][prim['material']]['name']
        counts[name]=counts.get(name,0)+len(idx)
        points.append(p)
p=np.vstack(points)
report=dict(bytes=size,meshes=len(doc['meshes']),primitives=len(points),triangles=sum(counts.values()),
            non_unit_normals=bad,collapsed=flat,bounds=[p.min(0).tolist(),p.max(0).tolist()],materials=counts)
(out/'glb.json').write_text(json.dumps(report,indent=2))
print({k:v for k,v in report.items() if k!='materials'})
print(sorted(counts))
assert not bad and not flat and file.stat().st_mtime>=(out.parents[1]/'castle.blend').stat().st_mtime
