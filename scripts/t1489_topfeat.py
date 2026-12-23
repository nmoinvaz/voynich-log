"""T1489 exploratory: glyph e vs glyph d overdispersion in Voynich A and B, 20 blocks of 20 permutations.
usage: t1489_topfeat.py DL"""
import math
import os
import runpy
import sys

sys.argv = [sys.argv[0], sys.argv[1], "x", "x", "keep"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "t1489_final.py")).read().split("zl = C.zl(")[0]
ns = {"__name__": "t1489_engine", "__file__": os.path.abspath(__file__)}
exec(compile(src, "t1489_final_engine", "exec"), ns)
C = ns["C"]; Text = ns["Text"]
zl = C.zl(os.path.join(sys.argv[1], "ivtff", "ZL3b-n.txt"), "keep")
for L in "AB":
    t = Text([p[3] for p in zl if p[1] == L and len(p[3]) >= 30])
    obs, blocks = t.od_blocks([list(range(len(t.ids)))], "topfeat" + L, 20, 20)
    names = [f[0] for f in t.feats]
    for nm in ("glyph e", "glyph d"):
        f = names.index(nm)
        v = [obs[f] / b[f] for b in blocks]
        m = sum(v) / 20
        sd = math.sqrt(sum((x - m) ** 2 for x in v) / 19)
        print("Voynich %s\t%s\tOD(mean over blocks) %.2f\tblock sd %.2f\tse(400 perms) %.2f" % (L, nm, m, sd, sd / math.sqrt(20)))
