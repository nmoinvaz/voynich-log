import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1026_recount as R
DL = sys.argv[1]
cfg = dict(R.DEFAULT)
lm = R.page_map(DL + '/ivtff/ZL3b-n.txt')
print(len(lm), sorted(set(lm.values())))
for name in ('IT2a', 'ZL3b'):
    sl = R.build(f'{DL}/ivtff/{name}-n.txt', lm, cfg)
    for w in (None, {'A'}, {'B'}):
        n, o, e = R.summarize(sl, w)
        print(name, w, n, o, float(e), round(o / float(e), 3), float(R.exact_tail(sl, w, o)))
