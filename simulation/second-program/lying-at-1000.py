"""Independent section 2.4 reconstruction. Python 3, standard library only."""
from random import Random
from math import sqrt
from statistics import median
from bisect import bisect_right
from functools import lru_cache

def draw(seed, female):
    rng = Random(seed)
    def z():
        while True:
            x = rng.gauss(0,1)
            if abs(x)<=2:
                return x
    people=[]
    for i in range(7200):
        a,b=z(),z()
        cv=.06 if female else .04
        h=(1.539 if female else 1.633)*(1+cv*a)
        w=(.43 if female else .46)*(1+cv*a+sqrt(.09**2-cv**2)*b)
        people.append((h,w,.51*w,(.31 if female else .33)*h))
    return people

def profiles(people, gap, lying):
    @lru_cache(None)
    def file(i,span):
        # Piecewise constant enclosing widths at low and high levels.
        low,high=[],[]
        y=0.
        j=i
        while True:
            h,w,d,k=people[j]
            if lying:
                if y+h>span+1e-9:
                    break
                low.append((y,y+h,d))
                y+=h+gap
            else:
                if y+k>span+1e-9:
                    break
                high.append((y,y+d,w))
                hip=.81*w
                if j==i:
                    low.append((y,y+d,hip))
                else:
                    ph,pw,pd,pk=people[j-1]
                    end=min(y+d,prev+pk)
                    if end>y:
                        low.append((y,end,hip+2*(.07*ph+gap)))
                    if end<y+d:
                        low.append((max(end,y),y+d,hip))
                nd=people[j+1][2]
                step=max(d+max(.03,gap),k-nd+gap)
                if y+step+people[j+1][3]>span+1e-9:
                    low.append((y+d,y+k,hip))
                    j+=1
                    break
                reach=.81*people[j+1][1]+2*(.07*h+gap)
                low.append((y+d,y+step,max(hip,reach)))
                prev=y
                y+=step
            j+=1
        radius=max((v for layer in (low,high) for _,_,v in layer),default=0)/2
        return j,radius,low,high

    def pitch(a,b):
        best=0
        for left,right in zip(a[2:],b[2:]):
            start=0
            for y,end,w in left:
                while start<len(right) and right[start][1]+gap<=y:
                    start+=1
                for j in range(start,len(right)):
                    u,v,t=right[j]
                    if u>=end+gap:
                        break
                    best=max(best,(w+t)/2+gap)
        return best

    def rows(span,width,offset=0):
        prev=None
        i=offset
        while True:
            cur=file(i,span)
            if cur[0]==i:
                break
            center=cur[1] if prev is None else center+pitch(prev,cur)
            edge=center+cur[1]
            if edge>width+1e-9:
                break
            i=cur[0]
            yield edge,i-offset
            prev=cur
    return rows

def table(P,W,L,g,lying):
    rows=profiles(P,g,lying)
    cross=[(0,0)]+list(rows(W,L))
    edges=[a for a,b in cross]
    @lru_cache(None)
    def along(span,offset=0):
        return max((b for a,b in rows(span,W,offset)),default=0)
    def count(length):
        k=bisect_right(edges,length+1e-9)-1
        best=max(cross[k][1],along(round(length,6)))
        # Try transverse prefixes with a short longitudinal end strip.
        for i in range(k,0,-1):
            rest=length-edges[i]-g
            if rest>3.5:
                break
            if rest>0:
                best=max(best,cross[i][1]+along(round(rest,1) if round(rest,1)<=rest else round(round(rest,1)-.1,1),1800))
        return best
    return count

def room(P,W,L,g):
    sit=table(P,W,L,g,False)
    lie=table(P[3600:],W,L,g,True)
    opts=[(0,sit(L))]
    for i in range(1,int(L*4)+1):
        n=lie(i/4)
        if n:
            opts.append((n,n+sit(max(0,L-i/4-g))))
    opts.append((lie(L),lie(L)))
    return opts,sit

def run(seed,g):
    M,F=draw(seed,False),draw(seed+10000,True)
    men,cap=room(M,4.9,45.7,g)
    out=[]
    for W in (2.,3.4):
        women,_=room(F,W,11.1,g)
        pairs=[(a,b,c,d) for a,b in men for c,d in women if b+d>=1000]
        free=max((a+c for a,b,c,d in pairs),default=None)
        nf=round(1000*11.1*W/(45.7*4.9+11.1*W))
        fixed=max((a+c for a,b,c,d in pairs if b>=1000-nf and d>=nf),default=None)
        out.extend([free,fixed])
        if W==2 and not g:
            length=next(i/10 for i in range(300,501) if cap(i/10)+women[0][1]>=1000)
    if not g:
        out.append(length)
    return out

if __name__=='__main__':
    for gap in (0,.02):
        results=[run(1482+i,gap) for i in range(20)]
        print('gap',gap,flush=True)
        for label,v in zip(('2 pooled','2 area','3.4 pooled','3.4 area','length'),zip(*results)):
            ok=[x for x in v if x is not None]
            print(label,(median(ok),min(ok),max(ok)) if ok else None,'infeasible',20-len(ok),list(v),flush=True)
