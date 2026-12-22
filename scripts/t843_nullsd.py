import sys; sys.path.insert(0,'/Users/nathan/Source/voynich-log-wt/t843/scripts')
import numpy as np, t843_menzerath as T
P=T.load('.'); rng=np.random.default_rng(5)
for r,p in P.items():
    x,y,s,n,m=T.arr(T.units(p)); keys=[k for k in sorted(set(s.tolist())) if (s==k).sum()>=8]
    sz=[]; 
    for k in keys:
        idx=np.nonzero(s==k)[0]; sz.append(len(idx))
    print(r,dict(zip(keys,sz)))
    D=4000; zs=[]
    for k in keys:
        idx=np.nonzero(s==k)[0]; a=T.avg_rank(x[idx]); b=T.avg_rank(y[idx]); a-=a.mean(); b-=b.mean()
        M=rng.permuted(np.broadcast_to(a,(D,len(idx))).copy(),axis=1); rho=(M@b)/np.sqrt((a*a).sum()*(b*b).sum()); zs.append(rho)
    zs=np.array(zs); sz=np.array(sz,float)
    pooled=None
    eq=zs.mean(0); iv=((sz-3)[:,None]*np.arctanh(np.clip(zs,-.999,.999))).sum(0)/(sz-3).sum()
    ivr=np.tanh(iv)
    print(' equal-weight mean rho sd',eq.std().round(4),' inverse-variance (n-3) sd',ivr.std().round(4),' P(<=-.15)',(ivr<=-.15).mean().round(4),'P(<=-.112)',(ivr<=-.112).mean().round(4))
