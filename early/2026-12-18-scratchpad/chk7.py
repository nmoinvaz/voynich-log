import sys, random, time
sys.path.insert(0,'/Users/nathan/Source/voynich-log-t386/scripts')
import t386_two_keys as T
from t386_common import pliny_words
pl=pliny_words('/Users/nathan/Source/voynich-log/dl'); print(len(pl))
r=random.Random(1); half=len(pl)//2
P1,P2=T.ctr(pl[:1600]),T.ctr(pl[half:half+1600])
letters=sorted({g for w in P2 for g in w}); K=T.rekey(P2,r,letters)
S=T.Search(P1,K); t=time.time(); b,m=S.climb(dict(S.rank),False); print('climb',round(time.time()-t,1),'s', b, S.score(m), 'ceiling', T.Search(P1,P2).score({}), 'id', S.score({}))
