"""Independent zero-gap reading of paper 1.1 section 2.4. Python 3.10+, standard library."""
from math import sqrt
from random import Random
from statistics import median
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
with (ROOT / "simulation/simulation-site.json").open(encoding="utf8") as f:
    rooms = json.load(f)["rooms"]
cases = {
    "small": rooms["small"], "middle": rooms["middle"],
    "large": rooms["large"], "large_scan": rooms["large_scan"],
    "1987": {"men":[28.5,4.5], "women":[8.1,3.]}, "cell":{"men":[8.,4.]}
}
assert [(r["men"],r["women"]) for r in list(cases.values())[:4]] == [
    ([19.2,4.6],[11.1,2.]),([25.6,4.7],[11.1,2.]),
    ([45.7,4.9],[11.1,2.]),([45.7,4.9],[11.1,3.4])]
JOINT = .02

def draw(rng):
    while True:
        z=rng.gauss(0,1)
        if abs(z)<=2:
            return z

def pool(sex,run):
    female=sex=="women"
    rng=Random(1482+2*run+int(female))
    h0,w0,s,k=(1.539,.43,.06,.31) if female else (1.633,.46,.04,.33)
    for _ in range(2000):
        growth=s*draw(rng)
        h=h0*(1+growth)
        w=w0*(1+growth+sqrt(.09**2-s**2)*draw(rng))
        yield h,w,k*h

def check(rects,L,W):
    # Independent sweep for positive-area intersections on either level.
    active=[]
    for x,X,y,Y in sorted(rects):
        assert -1e-9<=x<X<=L+1e-9 and -1e-9<=y<Y<=W+1e-9
        active=[r for r in active if r[0]>x+1e-9]
        assert all(b<=y+1e-9 or Y<=a+1e-9 for _,a,b in active)
        active.append((X,y,Y))

def pack(people,L,W,ratio,fixed):
    upper,lower=[],[]
    n=0
    edge=0.
    while n<len(people):
        line=[]
        x=half=0.
        for j in range(n,len(people)):
            h,w,d=people[j]
            pitch=.30 if fixed else .30*h/1.633
            if line:
                px,_,pd,pp,*_=line[-1]
                # Rear person's knees must stop before the next transverse joint.
                x=px+max(pp,.51*line[-1][1],pd-pitch+JOINT)
            if x+d>L+1e-10:
                break
            # Splay around the next hips. Last person has no one in front.
            hips=ratio*w/2
            if line:
                line[-1][-1]=hips
                half=max(half,hips+line[-1][-2])
            leg=.07*h
            half=max(half,w/2,hips+leg)
            line.append([x,w,d,pitch,hips,leg,hips])
        if not line or edge+2*half>W+1e-10:
            break
        center=edge+half
        for x,w,d,pitch,hips,leg,inside in line:
            assert .51*w<=d and 0<JOINT<pitch<d
            upper.append((x,x+.51*w,center-w/2,center+w/2))
            b=x+pitch-JOINT
            outer=inside+leg
            lower.extend([(x,b,center-hips,center+hips),
                          (b,x+pitch,center-outer,center+outer),
                          (x+pitch,x+d,center-outer,center-inside),
                          (x+pitch,x+d,center+inside,center+outer)])
        edge+=2*half
        n+=len(line)
    assert n<len(people)
    check(upper,L,W)
    check(lower,L,W)
    return n

def main():
    for ratio,fixed in [(.75,False),(.70,False),(.80,False),(.75,True)]:
        print("hip/shoulder",ratio,"fixed pitch",fixed)
        counts={name:[] for name in cases}
        parts={"men":[],"women2":[],"women3.4":[],"difference":[]}
        for run in range(20):
            bodies={sex:list(pool(sex,run)) for sex in ("men","women")}
            cache={}
            for case,rs in cases.items():
                total=0
                for sex,(L,W) in rs.items():
                    key=(sex,L,W)
                    if key not in cache:
                        cache[key]=max(pack(bodies[sex],a,b,ratio,fixed) for a,b in [(L,W),(W,L)])
                    total+=cache[key]
                counts[case].append(total)
            for label,key,sex in [('men','large','men'),('women2','large','women'),('women3.4','large_scan','women')]:
                parts[label].append(cache[(sex,*rooms[key][sex])])
            delta=counts['large_scan'][-1]-counts['large'][-1]
            assert delta==parts['women3.4'][-1]-parts['women2'][-1]
            parts['difference'].append(delta)
        for name,v in (counts | parts).items():
            print(name, median(v),min(v),max(v),flush=True)

if __name__=="__main__":
    main()
