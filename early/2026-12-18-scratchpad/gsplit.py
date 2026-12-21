import sys; sys.path.insert(0,'/Users/nathan/Source/voynich-log-t421/scripts')
import collections, mx
from t328_gap_junction import lines
from t419a_rare_glyphs import align
import t421a_g_as_m as A
LZ=lines('voynich_20261028/data/ZL3b-n.txt'); LI=lines('voynich_20261028/data/IT2a-n.txt')
al=align(LZ,LI); c=collections.Counter(); ex=collections.defaultdict(list)
for t in A.finals(LZ):
    if t['final']!='g': continue
    wb=al.get((t['pg'],t['j'],t['k']))
    key='unaligned' if wb is None else wb[-1] if wb[-1] in 'mg' else 'other'
    c[(t['lg'],key)]+=1; ex[(t['lg'],key)].append(''.join(t['w'])+('>'+''.join(wb) if wb else ''))
print(c)
for k,v in sorted(ex.items()): print(k, v[:14])
