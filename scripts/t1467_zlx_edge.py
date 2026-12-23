"""T1467 exploratory: the T421d2 control for ZL `x` at many draws, several seeds.
Usage: python3 -I -B scripts/t1467_zlx_edge.py DL OUT [DRAWS]
Loads scripts/t1467_recount.py by path. The control passes when the share of other units under the slip bar is >= 0.9.
"""
import importlib.util
import os
import random
import sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("t1467_recount", os.path.join(here, "t1467_recount.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.set_priority()
dl, out = sys.argv[1], sys.argv[2]
nd = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
cell = m.cells_for(dl, ("ZL",))["ZL"]
G = m.glyph_tokens(cell, "x")
lines = ["draws per seed %d; ZL x n=%d" % (nd, len(G)), "seed | named | slip 5th pct (bar) | share of other units under the bar | pass"]
shares = []
for s in range(4):
    d = m.run_d2(cell, "x", G, random.Random("t1467:zlx:%d" % s), nd, 50)
    shares.append(d["under"])
    lines.append("%d | %.4f | %.3f | %.4f | %s" % (s, d["named"], d["slip_p5"], d["under"], "pass" if d["ok"] else "FAIL"))
lines.append("mean share %.4f (threshold 0.9)" % (sum(shares) / len(shares)))
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "zlx_edge.txt"), "w", newline="\n") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
