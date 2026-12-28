"""Check against a published crowd figure: bodies 49 x 25 cm (SD 4 cm) packed at random, about 7.2 per m2 (arXiv 2508.19865)."""
import numpy as np, math, simulate as s
for seed in range(3):
    rng=np.random.default_rng([1482,99,seed]); L=W=8.0
    w=.49+.04*np.clip(rng.normal(size=3000),-2,2); d=w*25/49
    n=int(.93*L*W/(math.pi/4*np.mean(w*d))); X=np.c_[rng.uniform(0,L,n),rng.uniform(0,W,n),rng.uniform(0,2*math.pi,n)]
    X,k=s.settle(X,w[:n],d[:n],L,W,True,1.0); print(round(len(X)/L/W,2))
