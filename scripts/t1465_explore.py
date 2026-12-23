import sys, itertools
sys.path.insert(0, sys.argv[0].rsplit('/',1)[0])
from t1465_parse import *
path = sys.argv[1]
import collections
for kb in (False, True):
  for dsp in (False, True):
    for fm in (False, True):
      opt = dict(keep_braces=kb, D_space=dsp, final_by_marker=fm)
      pages, order = load(path, opt)
      lines = paragraph_lines(pages, order, opt)
      for minw in (3, 4, 5):
        o = dict(opt, minw=minw)
        g = build_gaps(lines, o)
        nf = [x for x in g if not x["final"]]
        c = collections.Counter(x["pos"] for x in nf)
        fin = [x for x in g if x["final"]]
        for name, sel in (("all", nf), ("nofirst", [x for x in nf if x["pos"] != "first"])):
            ab = collections.Counter(x["lang"] for x in sel)
            print(kb, dsp, fm, minw, name, len(sel), dict(ab), "final", len(fin), dict(c))
