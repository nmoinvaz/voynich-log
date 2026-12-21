import sys, re, collections
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t419/scripts")
from t328_gap_junction import lines
for f in ["ZL3b-n.txt","IT2a-n.txt"]:
    L = lines("voynich_20261028/data/"+f)
    c = collections.Counter(); pos = collections.defaultdict(collections.Counter)
    for lg,pg,ws,g,s,e in L:
        for w in ws:
            for i,u in enumerate(w):
                c[(lg,u)] += 1
                p = "only" if len(w)==1 else ("first" if i==0 else ("last" if i==len(w)-1 else "mid"))
                pos[u][p]+=1
    us = sorted({u for _,u in c}, key=lambda u: -(c[("A",u)]+c[("B",u)]))
    print(f, sum(len(ws) for _,_,ws,*r in L))
    for u in us: print(" ", u, c[("A",u)], c[("B",u)], dict(pos[u]))
