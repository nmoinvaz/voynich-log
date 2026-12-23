"""Time one load and one seed of T369's R in B, printing times only."""
import sys
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parent))
start = monotonic()
import t734_joined as new

dl = Path(sys.argv[4])
new.base.mx.setup(sys.argv[1], str(dl))
with TemporaryDirectory() as folder:
    units = new.prev.units(new.prev.paths(dl, Path(folder))[2])
loaded = monotonic()
new.base.G.ee(units["B"], Random(368))
print(f"load {loaded-start:.1f} s, one seed of B {monotonic()-loaded:.1f} s")
