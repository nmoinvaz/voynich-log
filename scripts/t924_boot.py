"""T924 exploratory: Monte Carlo spread of the page-bootstrap upper bound (V4 reading), 6 seeds x 10,000 draws."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t924_recount as R

out = []
for cell in R.CELLS:
    c = R.load(cell, "V4")
    d, obs, exp, npr = c.d()
    diff = [o - e for o, e in zip(obs, exp)]
    P = len(diff)
    his = []
    for seed in range(6):
        rnd = random.Random(f"924:boot:{cell}:{seed}")
        bs = []
        for _ in range(10000):
            sel = [rnd.randrange(P) for _ in range(P)]
            bs.append(sum(diff[i] for i in sel) / (sum(npr[i] for i in sel) * c.s2))
        bs.sort()
        his.append(bs[9749] + 0.75 * (bs[9750] - bs[9749]))
    out.append(f"{cell},{min(his):.4f},{sum(his)/6:.4f},{max(his):.4f}")
    print(out[-1], flush=True)
open(R.OUT + "/boot_spread.csv", "w").write("cell,min,mean,max\n" + "\n".join(out) + "\n")
