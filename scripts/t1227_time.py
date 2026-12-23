"""T1227: time the load and one planted copy of T771's gate on ZL3b B. Prints times only."""
import sys
import time
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
dl = Path.home() / "Source/voynich-log/dl"
sys.argv = ["t771_reuse.py", ".", str(dl / "bible"), str(here), str(dl)]
sys.path.insert(0, str(here))
import t771_reuse as R  # noqa: E402

t = time.time()
rs = R.cell_units(dl, "ZL3b", "B")
c = R.encode(rs, R.make(rs))
print(f"load {time.time() - t:.1f} s")
t = time.time()
lo = R.plant(c, R.exchange(c, np.random.default_rng(0)), .02, np.random.default_rng(1), "off")
R.interval(R.part(c, lo, "off"), R.part(c, lo, "idx"), np.random.default_rng(2))
print(f"one copy {time.time() - t:.2f} s")
