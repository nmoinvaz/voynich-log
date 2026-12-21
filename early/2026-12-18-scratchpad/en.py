import sys; sys.path.insert(0,'/Users/nathan/Source/voynich-log-t421/scripts')
import collections, mx
from t328_gap_junction import lines
from t419a_rare_glyphs import align
LZ=lines('voynich_20261028/data/ZL3b-n.txt'); LI=lines('voynich_20261028/data/IT2a-n.txt')
for nm,L in (('ZL',LZ),('IT',LI)):
    c=collections.Counter(''.join(w) for l in L for w in l[2] if len(w)>=2 and w[-2]=='e' and w[-1] in ('n','b'))
    print(nm, sum(c.values()), c.most_common(20))
al=align(LI,LZ); per=collections.defaultdict(int); out=collections.Counter()
for lg,pg,ws,g,st,en in LI:
    j=per[pg]; per[pg]+=1
    for k,w in enumerate(ws):
        if len(w)>=2 and w[-2]=='e' and w[-1]=='n':
            wb=al.get((pg,j,k)); out['unaligned' if wb is None else ''.join(wb)]+=1
print('IT en -> ZL at same spot', out)
