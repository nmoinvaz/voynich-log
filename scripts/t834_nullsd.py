import sys; sys.path.insert(0,'/Users/nathan/Source/voynich-log-wt/t834/scripts')
import numpy as np, t834_menzerath as T
P=T.load('.')
for r,p in P.items():
    x,y,s,n,m=T.arr(T.units(p)); xr,yr,ln,_=T.prep(x,y,s)
    nl=T.null_corr(xr,yr,ln,np.random.default_rng(1),20000)
    print(r,len(xr),'null sd',nl.std(),'P(<=-.15)',(nl<=-.15).mean(),'P(>=.15)',(nl>=.15).mean(),'q05',np.quantile(nl,[.05,.95]))
