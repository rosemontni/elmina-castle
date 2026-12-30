"""Independent 5 cm row check. Run from project root. No project imports."""
from collections import Counter
from functools import cache
from random import Random
from statistics import median
import json

gap = .05
rooms = [(19.2,4.6,2), (25.6,4.7,2), (45.7,4.9,2), (45.7,4.9,3.4)]
names = ['small','middle','large','large_scan']
paper = [(351,204,115),(447,264,153),(768,456,267),(827,488,285)]

def pack(pool, length, width):
    # Least depth for each prefix. Try every row break and either row orientation.
    best = [0.] + [float('inf')] * len(pool)
    for i, depth in enumerate(best):
        if depth > width:
            continue
        for rotate in (0,1):
            used = -gap
            thick = 0
            for j in range(i,len(pool)):
                used += gap + pool[j][rotate]
                if used > length:
                    break
                thick = max(thick,pool[j][1-rotate])
                cost = depth + (gap if i else 0) + thick
                if cost > width:
                    break
                if cost < best[j+1]:
                    best[j+1] = cost
    assert best[-1] > width
    return max(i for i,v in enumerate(best) if v <= width)

@cache
def count(L,W,female,k,trial):
    rng = Random(18000 + 100*female + trial)
    pool = []
    for _ in range(1200 if not female else 300):
        height = (1.539 if female else 1.633)*rng.gauss(1,.06 if female else .04)
        breadth = (.43 if female else .46)*rng.gauss(1,.09)
        pool.append([(breadth,height*(.31 if female else .33)),
                     (.51*breadth,height),(breadth,height)][k])
    return max(pack(pool,L,W),pack(pool,W,L))

print('5 cm between rectangles, no wall clearance. Unsorted Gaussian draws, 20 trials.')
print('room posture independent_median [range] paper delta_percent')
for i,(L,W,F) in enumerate(rooms):
    for k,label in enumerate(('sit','side','back')):
        trials = [count(L,W,False,k,t)+count(11.1,F,True,k,t) for t in range(20)]
        ref = paper[i][k]
        print(names[i],label,median(trials),[min(trials),max(trials)],ref,
              round(100*(median(trials)/ref-1),1))

with open('simulation/holding.json') as f:
    h = json.load(f)
with open('simulation/simulation-site.json') as f:
    s = json.load(f)
keys = list(dict.fromkeys(r['rooms'] for r in h['results']))
for i,name in enumerate(names):
    for k,p in enumerate(['sit','lie','lie_back']):
        for rows,key in [(h['results'],keys[i]),(s['by_gap'],name)]:
            vals = [r['median'] for r in rows if r['rooms']==key and
                    r['posture'] in (p,'lie_side' if k==1 else p) and
                    r['gap_m']==gap and r['body_scale']==1]
            assert vals == [paper[i][k]], (name,p,vals)
        assert s['practical'][name][p]==paper[i][k]
print('All 12 published medians match both exports. Reported minimum:',h['smallest_real_gap_m']['0.05'])
scene = s['spread']['small']['500']
actual = Counter(person[-1] for group in scene['people'].values() for person in group)
assert actual == Counter(scene['counts']) == Counter(sit=244,stand=256)
print('Small 500:',dict(actual),'scene limits:',s['scene_limit'])
