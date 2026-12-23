"""Observed null with targets drawn stratum by stratum, the order T1294's code uses."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1509_count as c

out = []
for name, base, _, strata, tokens in c.setup(Path(sys.argv[1])):
    targets = [(p, pool) for conj, pool in strata.values() for p in conj if pool]
    d, upper, lower = c.test(c.contrasts(targets, tokens), base + 100)
    out.append([name, d, upper, lower])
c.write(Path(sys.argv[2]), "edition D upper_draws lower_draws".split(), out)
