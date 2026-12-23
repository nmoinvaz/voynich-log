"""Time input loading, one planted copy and one mutation-free fixture; print times only."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from random import Random
from time import perf_counter
import sys

repo, bible, dl = sys.argv[1], sys.argv[2], sys.argv[3]
here = Path(__file__).resolve().parent
sys.argv = [sys.argv[0], repo, bible, str(here), dl, "gate"]
sys.path.insert(0, str(here))
import t756_section as s

start = perf_counter()
s.fixture(None)
fixture = perf_counter()
with redirect_stdout(StringIO()):
    records = {name: (frame, sec) for name, _, frame, sec in s.sources(Path(repo), Path(dl))}
load = perf_counter()
times = {}
for name, (frame, sec) in records.items():
    before = perf_counter()
    groups = s.strata(frame, sec)
    pages = {p: j for j, p in enumerate(dict.fromkeys(p for p, _ in frame))}
    slots = {k: {p: (h, n-h) for p, (n, h, m) in vals.items()} for k, vals in groups.items()}
    s.estimate(s.sample(slots, s.pool(groups), 2., Random(1)), pages)
    times[name] = perf_counter() - before
print(f"fixture {fixture-start:.1f} s, load {load-fixture:.1f} s")
for name, t in times.items():
    print(f"one planted copy {name} {t:.2f} s")
print(f"full gate estimate {load-start + 20*sum(times.values()):.0f} s")
