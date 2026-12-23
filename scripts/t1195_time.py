"""Times one small piece of each T859 step on the committed module; prints seconds only.
Usage: t1195_time.py REPO DL"""
import sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t859_surprisal as t

repo, dl = Path(sys.argv[1]), Path(sys.argv[2])


def clock(label, f):
    a = time.perf_counter(); r = f(); print(f"{label}: {time.perf_counter() - a:.2f} s", flush=True); return r


P = clock("load manuscript", lambda: t.load(repo))
w, s = t.cells(P)["IT2a-B"]; c = t.Cell(w, s, t.glyphs); rng = t.nrng("t1195:time")
clock("10 tests of 10,000 permutations, IT2a-B", lambda: [t.test(c, rng.permutation(c.y), rng) for _ in range(10)])
clock("bootstrap of 1,000 draws, IT2a-B", lambda: c.bootstrap(t.nrng("t1195:boot"), t.GBOOT))
clock("one calibration, IT2a-B", lambda: t.calibrate(c, c.y, 1, .2, "t1195"))
L = clock("read the Bible stretches", lambda: t.stretch_list(dl))
for size in ("A", "B"):
    ws, st = next((a, b) for lang, sz, i, a, b in L if sz == size)
    d = clock(f"one {size} cell", lambda: t.Cell(ws, st, len))
    clock(f"11 tests, one {size} stretch", lambda: [t.test(d, rng.permutation(d.y), rng) for _ in range(11)])
    clock(f"one calibration, {size} stretch", lambda: t.calibrate(d, d.y, -1, -.2, "t1195"))
