"""Trace the painted stones. Requires numpy, OpenCV, Shapely 2 and Pillow.
First run Blender on the castle with audit/paving_planes.py. No photos are
required by components.traced_paving at build time.
"""
from pathlib import Path
import json, math, random, sys
import numpy as np
import cv2
from PIL import Image
from shapely.geometry import Polygon, Point
from shapely import affinity, contains_xy, union_all
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
AUDIT=ROOT/'audit'
CAM=json.loads((ROOT/'survey/cameras.json').read_text())
AREAS=json.loads((AUDIT/'planes.json').read_text())
VIS=np.load(AUDIT/'sightlines.npz')
S=200
@lru_cache(maxsize=7)
def photo(v):
    img=Image.open(ROOT.parent/'photos'/('PXL_20261227_'+CAM[v]['photo']+'.jpg'))
    return np.array(img.resize((2400,1808)).convert('RGB'))

def ortho(name):
    z,ring=AREAS[name]
    bounds=Polygon(ring)
    xmin,ymin,xmax,ymax=bounds.bounds
    h,w=math.ceil((ymax-ymin)*S)+1,math.ceil((xmax-xmin)*S)+1
    row,col=np.indices((h,w),dtype=np.float32)
    x,y=xmin+col/S,ymax-row/S
    inside=contains_xy(bounds,x,y)
    views=['C1','C2','C3'] if name.split()[0] in ('Walk','Stage','Courtyard') else ['F','FL','L','R','FR','B','BL']
    score=np.zeros((h,w),np.float32)
    best=np.zeros((h,w,3),np.uint8)
    source=np.zeros((h,w),np.uint8)
    # Forward form of survey.measure.ray, including its radial distortion term.
    for j,v in enumerate(views):
        c=CAM[v]
        a,b,d=c['C']
        X,Y,Z=[u*(x-a)+q*(y-b)+t*(z-d) for u,q,t in c['R']]
        f=c['f']/np.maximum(.001,Z)
        m=f*(1+c['k']*(X*X+Y*Y)/np.maximum(.001,Z*Z))
        u=600+X*m
        r=451.75+Y*m
        see=cv2.remap(VIS[name][j],col*40/S,row*40/S,cv2.INTER_LINEAR)>125
        visible=inside&see&(u>2)&(u<1198)&(r>2)&(r<902)&(Z>0)
        if not visible.any(): continue
        quality=(f*f*(d-z)/Z)*(.25+.75*np.minimum(1,cv2.distanceTransform(visible.astype('uint8'),cv2.DIST_L2,3)/14))
        keep=visible&(quality>score)
        if not keep.any(): continue
        pixels=cv2.remap(photo(v),(2*u).astype('float32'),(2*r).astype('float32'),cv2.INTER_LINEAR)
        best[keep]=pixels[keep]
        source[keep]=j+1
        score[keep]=quality[keep]
    return best,inside,source,views,(xmin,ymax)

def draw_preview(name,img):
    im=Image.fromarray(img)
    im.thumbnail((900,800))
    im.save(AUDIT/(name+'.jpg'),quality=94)


def pieces(shape):
    if shape.is_empty: return
    if shape.geom_type=='Polygon':
        yield shape
    elif hasattr(shape,'geoms'):
        for g in shape.geoms: yield from pieces(g)

def simplify(poly,n=9,eps=.003):
    q=poly.simplify(eps)
    while len(q.exterior.coords)>n+1:
        eps*=1.24
        q=poly.simplify(eps)
    return q

def longest(poly):
    box=np.array(poly.minimum_rotated_rectangle.exterior.coords)
    v=np.diff(box,axis=0)
    lens=np.linalg.norm(v,axis=1)
    return max(lens),min(lens),v[lens.argmax()]/max(lens)

def path(poly):
    # Remove collinear pixels also across the seam of a closed contour.
    pts=list(poly.simplify(.0001).exterior.coords)[:-1]
    while len(pts)>3:
        a,b,c=np.array([pts[-1],pts[0],pts[1]])
        if abs(np.linalg.det([b-a,c-a]))>.00005*np.linalg.norm(c-a): break
        pts.pop(0)
    # A subpixel smoothing pass avoids pixel-grid collinearity across cap diagonals.
    p=np.array(pts)
    smoothed=p+.002*(np.roll(p,1,0)+np.roll(p,-1,0)-2*p)
    if Polygon(smoothed).is_valid: pts=smoothed
    return [(round(float(x),6),round(float(y),6)) for x,y in pts]

def candidates(mask,origin,minimum):
    outlines,_=cv2.findContours(mask.astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    for contour in outlines:
        if cv2.contourArea(contour)<minimum*S*S: continue
        p=Polygon(contour[:,0]*[1/S,-1/S]+origin).buffer(0)
        for q in pieces(p):
            if q.area>minimum:yield q

def mask_for(p,origin,shape):
    canvas=np.zeros(shape,np.uint8)
    pts=np.rint((np.array(p.exterior.coords)-origin)*[S,-S]).astype('int32')
    cv2.fillPoly(canvas,[pts],1)
    return canvas

def extract(name):
    img,inside,src,views,origin=ortho(name)
    r,g,b=cv2.GaussianBlur(img,(3,3),.7).astype('float32').transpose(2,0,1)
    # Grout stays nearly neutral under both the warm spotlight and the shadow.
    paint=((r-g+.32*(g-b)>.185*r+6)&(r-b>21)&(r>1.105*g)&(r>53)&inside).astype('uint8')
    paint=cv2.medianBlur(paint,3)
    paint=cv2.morphologyEx(paint,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    hue=(g-b)/np.maximum(r-g,10)
    bounds=Polygon(AREAS[name][1]).buffer(-.0006)
    keep=[]
    labels=np.where((g-b)>.50*(r-g),1,np.where((r<158)&(g<.72*r),3,2)).astype('uint8')
    labels=cv2.medianBlur(labels,11)
    # First isolate intact silhouettes irrespective of the stripe colour.
    isolated=[]
    leftovers=paint.copy()
    for q in candidates(paint,origin,.0025):
        length,width,_=longest(q)
        if q.area<.046 and length<.385 and q.area/(length*width)>.54:
            isolated.append(q)
            leftovers[mask_for(q,origin,src.shape)>0]=0
    for k in [1,2,3]:
        mask=((labels==k)&(leftovers>0)).astype('uint8')
        mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
        isolated.extend(candidates(mask,origin,.0025))
    for poly in isolated:
        # A narrow seam lost to glare can join adjacent stones. Split only
        # where a substantial neck is present after eroding a broad blob.
        blobs=[poly]
        if poly.area>.049:
            seeds=[p for p in pieces(poly.buffer(-.026)) if p.area>.001]
            if len(seeds)>1:
                blobs=[p.buffer(.025).intersection(poly) for p in seeds]
        for blob in blobs:
            for raw in pieces(blob.intersection(bounds)):
                # the colour threshold and smoothing eat about .01 off every painted edge
                q=max(pieces(raw.buffer(.010).intersection(bounds)),key=lambda p:p.area,default=raw)
                q=simplify(q)
                if q.area<.0025 or q.area>.066 or q.interiors: continue
                length,width,_=longest(q)
                if length>.44 or length<.080 or width<.037 or width> .30: continue
                if q.area/(length*width)<.36: continue
                m=mask_for(q,origin,src.shape)
                yy,xx=np.where((m>0)&(paint>0)&(src>0))
                if len(xx)<75: continue
                ids=np.bincount(src[yy,xx])
                evidence=tuple(views[i-1] for i in ids.argsort()[::-1] if i and ids[i]>.1*len(xx))
                if not evidence:continue
                R,G,H=[np.median(a[yy,xx]) for a in (r,g,hue)]
                color='YELLOW' if H>.48 else 'MAROON' if R<165 and G/R<.75 else 'PINK'
                # Trace high-contrast streaks inside this individual paint dab.
                # Dark stones have lighter rose strokes.
                signal=(r+g) if color=='MAROON' else (r-g)-.18*g
                sample=signal[yy,xx]
                threshold=np.percentile(sample,75)
                stripe_mask=(signal>threshold)&(cv2.erode(m,np.ones((3,3),'uint8'))>0)&(paint>0)
                stripe_mask=cv2.morphologyEx(stripe_mask.astype('uint8'),cv2.MORPH_CLOSE,np.ones((2,2),'uint8'))
                strokes=[]
                for stripe in sorted(candidates(stripe_mask,origin,.00026),key=lambda s:-s.area):
                    for part in pieces(stripe.intersection(q.buffer(-.001))):
                        if part.area<.00025:continue
                        a,bw,_=longest(part)
                        if a>.24*length and a>1.6*bw:
                            strokes.append(simplify(part,8,.0025))
                    if len(strokes)>=3:break
                keep.append((q,color,strokes[:3],evidence))
    return keep,src,origin,inside

def preview(name,stones,src,origin,inside):
    a=np.zeros((*src.shape,3),np.uint8)
    a[inside]=(85,84,82)
    a[(src==0)&inside]=(43,47,51)
    palette={'YELLOW':((241,185,119),(195,104,59)),'PINK':((227,150,131),(185,86,75)),'MAROON':((98,47,44),(171,110,99))}
    for q,col,strokes,views in stones:
        for obj,rgb in [(q,palette[col][0])]+[(t,palette[col][1]) for t in strokes]:
            pts=np.rint((np.array(obj.exterior.coords)-origin)*[S,-S]).astype('int32')
            cv2.fillPoly(a,[pts],rgb)
            if not views and obj is q:cv2.polylines(a,[pts],True,(151,210,215),1)
    draw_preview('trace-'+name,a)


def clipped(poly,limit):
    if not poly.is_valid:poly=poly.buffer(0)
    for piece in pieces(poly.intersection(limit)):
        if piece.area<.00006 or piece.interiors:continue
        q=simplify(piece,9,.001)
        if not limit.covers(q):q=q.intersection(limit)
        if q.geom_type=='Polygon' and q.area>.00006 and not q.interiors:yield q

def accent(q):
    # Faint paint has no reliable pigment boundary. Use a tapered brush stroke
    # along the major axis and explicitly record it as inferred.
    l,w,d=longest(q)
    n=np.array([-d[1],d[0]])
    mid=np.array(q.centroid.coords[0])
    return Polygon([mid+u*l*d+v*w*n for u,v in
                    [(-.40,.03),(-.28,-.07),(-.08,-.10),(.22,-.06),(.38,-.015),(.1,.067),(-.17,.062)]])

def complete(name,extracted,templates):
    raw,src,origin,inside=extracted
    bounds=Polygon(AREAS[name][1]).buffer(-.00035)
    rng=random.Random(name)
    stones=[]
    occupancy=np.zeros_like(src)
    def register(q,col,marks,views):
        occupied=mask_for(q,origin,src.shape)
        if (occupied & occupancy).any():
            for other,_,_,_ in stones:
                if q.intersects(other):
                    q=max(pieces(q.difference(other.buffer(.002))),key=lambda a:a.area,default=None)
                    if q is None or q.area<.002:return
        if q.interiors:return
        q=simplify(q,9,.001)
        if not bounds.covers(q) or any(q.intersects(b) for b,_,_,_ in stones if q.bounds[0]<b.bounds[2] and q.bounds[2]>b.bounds[0]):
            return
        use=[]
        core=q.buffer(-.0015)
        for m in marks:
            use.extend(clipped(m,core))
        if not use and q.area>.004:use=list(clipped(accent(q),core))
        if len(use)>3:use=sorted(use,key=lambda p:-p.area)[:3]
        stones.append((q,col,use,views))
        occupancy[:]|=mask_for(q,origin,src.shape)
    for args in sorted(raw,key=lambda x:-x[0].area):register(*args)
    # Pack only unsighted surface. Reuse the carved outlines and ink of
    # well-isolated, observed dabs, with deterministic rigid transforms.
    hidden=(src==0)&inside
    free=cv2.distanceTransform((hidden&(occupancy==0)).astype('uint8'),cv2.DIST_L2,5)
    yy,xx=np.where(free>6)
    if len(xx):
        for _ in range(int(len(xx)/40)):
            j=rng.randrange(len(xx))
            x,y=xx[j],yy[j]
            if occupancy[y,x]:continue
            base,col,marks,_=rng.choice(templates)
            scale=rng.uniform(.74,1.09)
            angle=rng.uniform(-math.pi,math.pi)
            co,si=math.cos(angle)*scale,math.sin(angle)*scale
            a,b=base.centroid.coords[0]
            M=[co,-si,si,co,origin[0]+x/S-co*a+si*b,origin[1]-y/S-si*a-co*b]
            q=affinity.affine_transform(base,M)
            pts=np.rint((np.array(q.exterior.coords)-origin)*[S,-S]).astype('int32')
            X,Y,W,H=cv2.boundingRect(pts)
            if X<1 or Y<1 or X+W>=src.shape[1] or Y+H>=src.shape[0]:continue
            sample=np.zeros((H,W),np.uint8)
            cv2.fillPoly(sample,[pts-[X,Y]],1)
            if np.any((~hidden[Y:Y+H,X:X+W]) & (sample>0)):continue
            if np.any(occupancy[Y:Y+H,X:X+W] & sample):continue
            if not bounds.contains(q):continue
            register(q,col,[affinity.affine_transform(t,M) for t in marks],())
    return stones

def main():
    traced={n:extract(n) for n in AREAS}
    templates=[t for st,*_ in traced.values() for t in st
               if .012<t[0].area<.033 and t[2] and t[0].area/t[0].convex_hull.area>.91]
    output=['"""Generated by trace_paving.py. Final world coordinates. Each record is',
            '(outline, colour, stripes, camera IDs, inferred stripe). Empty camera IDs',
            'indicate an estimated placement in an area unseen by the solved views.',
            '"""','AREAS = '+repr(AREAS),'STONES = {']
    summary=['Area,Visible fraction,Traced,Filled,Footprint fraction']
    for name,(z,ring) in AREAS.items():
        raw,src,origin,inside=traced[name]
        stones=complete(name,traced[name],templates)
        preview(name,stones,src,origin,inside)
        visible=np.count_nonzero(src)/inside.sum()
        actual=sum(bool(v) for _,_,_,v in stones)
        fraction=sum(q.area for q,*_ in stones)/Polygon(ring).area
        summary.append(f'{name},{visible:.3f},{actual},{len(stones)-actual},{fraction:.3f}')
        print(summary[-1],flush=True)
        output.append(repr(name)+':[')
        for q,col,inks,v in stones:
            estimated=not v or not any(marks and q.intersects(a) for a,_,marks,_ in raw)
            output.append(repr((path(q),col,[path(t) for t in inks],v,estimated))+',')
        output.append('],')
    output.append('}')
    (ROOT/'paving_data.py').write_text('\n'.join(output)+'\n')
    (AUDIT/'coverage.csv').write_text('\n'.join(summary)+'\n')

if __name__=='__main__':
    main()




