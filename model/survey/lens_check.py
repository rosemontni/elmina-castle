"""Compare four lens models on photo points left out of the camera fit. Run from the project root with numpy and scipy."""
import re,json,numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
src=open('model/survey/solve.py',encoding='utf8').read();P={}
def p(n,**o):P.setdefault(n,{}).update(o)
exec('\n'.join(l for l in src.split('\n') if l.startswith("p('")))
W,H=1200,903.5
cam=json.load(open('model/survey/cameras_points_only.json'));pts=json.load(open('model/survey/points.json'))
V=list(cam);names=[n for n in P if n in pts and len(P[n])>=2]
O=[(names.index(n),V.index(v),*uv) for n in names for v,uv in P[n].items() if v in V]
pi=np.array([o[0] for o in O]);vi=np.array([o[1] for o in O]);uv=np.array([o[2:] for o in O],float)
R0=np.array([cam[v]['R'] for v in V]);C0=np.array([cam[v]['C'] for v in V]);X0=np.array([pts[n] for n in names]);nv,nn=len(V),len(names)
def rod(r):
    t=np.linalg.norm(r,axis=1)[:,None,None]+1e-12;k=r/t[:,:,0];K=np.zeros((len(r),3,3))
    K[:,0,1]=-k[:,2];K[:,0,2]=k[:,1];K[:,1,0]=k[:,2];K[:,1,2]=-k[:,0];K[:,2,0]=-k[:,1];K[:,2,1]=k[:,0]
    return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
# lens: f k1 k2 cx cy p1 p2
M={'no lens term':[0],'k1 (now used)':[0,1],'k1 k2':[0,1,2],'k1 k2 centre tangential':[0,1,2,3,4,5,6]}
SC=np.array([1,.01,.01,1,1,.001,.001])
def proj(L,cams,X,a,b):
    L=L*SC;R=rod(cams[:,:3])@R0;C=C0+cams[:,3:];q=np.einsum('nij,nj->ni',R[b],X[a]-C[b]);q=q[:,:2]/q[:,2:];r2=(q**2).sum(1,keepdims=True)
    x,y=q[:,:1],q[:,1:];d=q*(1+L[1]*r2+L[2]*r2**2)+np.hstack([2*L[5]*x*y+L[6]*(r2+2*x*x),L[5]*(r2+2*y*y)+2*L[6]*x*y])
    return d*L[0]+[W/2+L[3],H/2+L[4]]
def fit(free,use):
    nf=len(free);a,b,z=pi[use],vi[use],uv[use]
    def un(x):
        L=np.zeros(7);L[0]=860;L[free]=x[:nf];return L,x[nf:nf+6*nv].reshape(nv,6),X0+x[nf+6*nv:].reshape(nn,3)
    def res(x):
        L,c,X=un(x);return np.concatenate([(proj(L,c,X,a,b)-z).ravel(),[(L[0]-833)/8],L[1:]*.02,x[nf:]*.002])
    n0=np.zeros(nf+6*nv+3*nn);n0[0]=860
    S=lil_matrix((2*len(a)+7+6*nv+3*nn,len(n0)),dtype=int);S[:2*len(a)+7,:nf]=1
    for i,(u,v) in enumerate(zip(a,b)):
        S[2*i:2*i+2,nf+6*v:nf+6*v+6]=1;S[2*i:2*i+2,nf+6*nv+3*u:nf+6*nv+3*u+3]=1
    for i in range(6*nv+3*nn):S[2*len(a)+7+i,nf+i]=1
    s=least_squares(res,n0,jac_sparsity=S,loss='huber',f_scale=4,x_scale='jac',max_nfev=60);return un(s.x)
every=np.ones(len(O),bool);cnt=np.bincount(pi,minlength=nn);rng=np.random.default_rng(3)
print(len(O),'observations',nn,'points')
for m,free in M.items():
    L,c,X=fit(free,every);e=np.linalg.norm(proj(L,c,X,pi,vi)-uv,axis=1);print(m,'| fitted: median',e.mean().round(2),np.median(e).round(2),'lens',np.round(L*SC,4))
ho={m:np.full((4,len(O)),np.nan) for m in M}
for rep in range(4):
    # one observation per point per fold, only from points seen in four or more photographs
    fold=np.full(len(O),-1)
    for n in range(nn):
        i=np.where(pi==n)[0]
        if len(i)>=4:fold[rng.permutation(i)]=rng.permutation(12)[:len(i)] if len(i)<=12 else 0
    for k in range(12):
        t=fold==k
        if not t.any():continue
        for m,free in M.items():
            L,c,X=fit(free,~t);ho[m][rep,t]=np.linalg.norm(proj(L,c,X,pi[t],vi[t])-uv[t],axis=1)
base=np.nanmean(ho['no lens term'],0);far=np.linalg.norm(uv-[W/2,H/2],axis=1)>450;fr=vi==V.index('FR')
for m in M:
    e=np.nanmean(ho[m],0);g=~np.isnan(e);b=[np.median((e-base)[rng.choice(np.where(g)[0],g.sum())]) for _ in range(2000)]
    print(f'{m:26s} left out: n {g.sum()} median {np.median(e[g]):.2f} mean {np.mean(np.minimum(e[g],30)):.2f} | outer part n {(g&far).sum()} median {np.median(e[g&far]):.2f} | FR n {(g&fr).sum()} median {np.median(e[g&fr]):.2f} mean {np.mean(e[g&fr]):.2f} | change vs none {np.percentile(b,[2.5,50,97.5]).round(2)}')
