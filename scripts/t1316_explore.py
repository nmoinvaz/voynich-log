# Exploratory, written after checks.csv: how far is the one failing value from a long shuffle run?
import math, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1316_recount as rc  # noqa: E402

BATCHES = 200  # batches of 100 draws

opt = dict.fromkeys(rc.NAMES, True)
rng = random.Random("1316-explore")
pars = rc.paragraphs(rc.DATA / rc.FILES["IT"], "B", opt)
totals = [0] * BATCHES
obs = 0
for par in pars:
    for b in range(BATCHES):
        o, draws, _ = rc.stats(par, rng)
        totals[b] += sum(d[0] for d in draws)
    obs += o[0]
ratios = [obs / (t / rc.DRAWS) for t in totals]
full = obs / (sum(totals) / rc.DRAWS / BATCHES)
sd = math.sqrt(rc.cov(ratios, ratios))
print(f"IT B same: observed {obs}, obs/exp over {BATCHES * rc.DRAWS} draws {full:.5f}, "
      f"sd of a 100-draw value {sd:.5f}, range {min(ratios):.5f} to {max(ratios):.5f}")
print(f"reported 1.147 is {(1.147 - full) / sd:+.2f} sd from it, "
      f"{sum(r >= 1.1465 for r in ratios)} of {BATCHES} batches reach 1.1465")
