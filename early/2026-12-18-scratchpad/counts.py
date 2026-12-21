import sys; sys.path.insert(0,'/Users/nathan/Source/voynich-log-t421/scripts')
import collections
import mx
from t328_gap_junction import lines
for f in ['voynich_20261028/data/ZL3b-n.txt','voynich_20261028/data/IT2a-n.txt']:
    L=lines(f)
    for lg in 'AB':
        c=collections.Counter(); fin=collections.Counter(); lastw=collections.Counter(); gw=collections.Counter()
        for l in L:
            if l[0]!=lg: continue
            ws=l[2]
            for k,w in enumerate(ws):
                for u in set(w): c[u]+=1
                fin[w[-1]]+=1
                if k==len(ws)-1: lastw[w[-1]]+=1
                if 'g' in w: gw[''.join(w)]+=1
        print(f[-12:],lg,'g',c['g'],'fin g',fin['g'],'last g',lastw['g'],'fin m',fin['m'],'last m',lastw['m'],'b',c['b'],'fin b',fin['b'], 'lines',sum(1 for l in L if l[0]==lg))
        print('  ', gw.most_common(25))
