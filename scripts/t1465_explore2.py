import sys, collections
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from t1465_parse import *
path = sys.argv[1]
opt = dict(keep_braces=False, D_space=False)
pages, order = load(path, opt)
lines = paragraph_lines(pages, order, opt)
def bad(w): return any(g=='?' or g.startswith('@') for g in w)
res=[]
for lineflt in ('none','noq','norare','noqrare'):
  for gapflt in ('none','adj'):
    for minw in (3,4,5,6,7,8):
      for first in ('drop','keep'):
        for dsp in (False,True):
          o=dict(opt,minw=minw,D_space=dsp)
          L=lines
          if lineflt!='none':
              def lb(ln):
                  for w in ln['words']:
                      if lineflt in('noq','noqrare') and '?' in w: return True
                      if lineflt in('norare','noqrare') and any(g.startswith('@') for g in w): return True
                  return False
              L=[l for l in lines if not lb(l)]
          # gap filter: need word-level
          g=build_gaps(L,o)
          nf=[x for x in g if not x['final'] and (first=='keep' or x['pos']!='first')]
          c=collections.Counter(x['lang'] for x in nf)
          res.append((abs(c['A']-4834)+abs(c['B']-14631),lineflt,minw,first,dsp,len(nf),c['A'],c['B']))
res.sort()
for r in res[:12]: print(r)
