import json, numpy as np
from PIL import Image

def simplify(p):
    a,b=p[0],p[-1]
    x,y=b[0]-a[0],b[1]-a[1]
    d,i=max((abs((u-a[0])*y-(v-a[1])*x),i) for i,(u,v) in enumerate(p))
    if d<=1.05*np.hypot(x,y): return [a]
    return simplify(p[:i+1])+simplify(p[i:])

def trace(kind,id,box,slope,stretch,threshold):
    a=np.asarray(Image.open(f'photos/PXL_20261227_{id}.jpg').crop(box),int)
    mask=a[:,:,0]-a[:,:,1]>73 if not threshold else a.mean(2)<threshold
    if kind=='skull': mask[196:,70:160]=False
    # Bridge diagonal pixel contacts before walking contour edges.
    for patch in (mask,mask[:,::-1]):
        diag=patch[:-1,:-1] & patch[1:,1:] & ~patch[:-1,1:] & ~patch[1:,:-1]
        patch[:-1,1:] |= diag
    edges={}
    for y,x in zip(*np.where(mask)):
        x,y=int(x),int(y)
        p=[(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
        for u,v in zip(p,p[1:]+p[:1]):
            if (v,u) in edges: del edges[v,u]
            else: edges[u,v]=1
    nxt={}
    for u,v in edges: nxt.setdefault(u,[]).append(v)
    loops=[]
    while nxt:
        u=next(iter(nxt))
        path=[]
        while True:
            path.append(u)
            v=nxt[u].pop()
            if not nxt[u]: del nxt[u]
            u=v
            if u==path[0]: break
        if len(path)<16: continue
        k=len(path)//2
        path=simplify(path[:k+1])+simplify(path[k:]+path[:1])
        if len(path)>=3:
            loops.append([[round(x+slope*y,2),round((slope*x-y)*stretch,2)] for x,y in path])
    loops.sort(key=lambda p:abs(sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))),reverse=True)
    print(kind,len(loops),[tuple(map(int,np.ptp(l,axis=0))) for l in loops])
    with open('model/lettering/'+kind+'.json','w') as f: json.dump(loops,f,separators=(',',':'))

trace('title',164640614,(2310,1560,3270,1647),.006,1,0)
trace('dates',164640614,(2260,1644,3260,1701),.011,1,90)
trace('gate',163711907,(2870,2480,3300,2690),.273,1.13,0)
trace('signature',163355556,(2930,2705,3110,2830),.45,1,103)
trace('skull',163601473,(1990,1266,2240,1471),.048,1.12,111)
