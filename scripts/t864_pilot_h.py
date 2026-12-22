import sys, math
from collections import Counter
sys.path.insert(0,"/Users/nathan/Source/voynich-log-wt/t859/scripts")
import numpy as np, t859_surprisal as T
NMAX=6; K=1.0
def stream(ws, tok):
    s=[]
    for w in ws: s+=tok(w)+[" "]
    return s
def hcurve(s):
    N=len(s); V=len(set(s)); cnt=[Counter() for _ in range(NMAX+1)]; ctxc=[Counter() for _ in range(NMAX+1)]
    for i in range(N):
        for n in range(NMAX+1):
            if i<n: continue
            c=tuple(s[i-n:i]); cnt[n][c,s[i]]+=1; ctxc[n][c]+=1
    h=np.zeros(NMAX+1); m=0
    for i in range(NMAX,N):
        p=1.0/V
        for n in range(NMAX+1):
            c=tuple(s[i-n:i]); p=(cnt[n][c,s[i]]-1+K*p)/(ctxc[n][c]-1+K); h[n]-=math.log2(p)
        m+=1
    return h/m
def stat(h): return (h[2]-h[5])/(h[1]-h[2]) if False else h
rows=[]
P=T.load("/Users/nathan/Source/voynich-research")
for cell,(ws,st) in T.cells(P).items():
    if cell.endswith("A"):
        print(cell, np.round(hcurve(stream(ws,T.TOK.findall)),3))
res=[]
for lang,size,i,ws,st in T.stretch_list("/Users/nathan/Source/voynich-log/dl"):
    if size=="A" and i in (1,3): res.append((lang,hcurve(stream(ws,list))))
H=np.array([r[1] for r in res]); print("bible A median",np.round(np.median(H,0),3)); 
d=H[:,1:]-H[:,:-1]; print("drops median",np.round(np.median(d,0),3))
for l,h in res[::4]: print(l,np.round(h,2))
am=np.argmin(H,1); print("argmin counts",Counter(am.tolist()), "min order<=2:",int((am<=2).sum()),"of",len(am))
print("h2-h3 min over bible", np.round(np.sort(H[:,2]-H[:,3])[:5],3), "Voynich h2-h3 -.10")
