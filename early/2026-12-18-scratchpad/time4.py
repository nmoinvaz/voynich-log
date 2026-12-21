import sys, random, time
sys.path.insert(0,'/Users/nathan/Source/voynich-log-t386/scripts')
import t386_planet_cycle as T
from t386_common import load
L, sec = load(sys.argv[1], 'ZL3b-n.txt'); L=[l for l,s in zip(L,sec) if s in T.SECS]
rows, cand = T.prep(L, 'whole'); print(len(L), len(cand))
r=random.Random(1); t=time.time(); n=T.counts(T.permuted(rows,r)); t1=time.time(); S=T.best_cycle(n); print('count',round(t1-t,2),'cycle',round(time.time()-t1,2), 'null S', round(S[0],1))
