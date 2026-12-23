"""Time the load and a few shuffle draws of the T377 script. Prints times only, no statistics."""
import random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.time()
import t377_paragraph_end_forms as T  # noqa: E402
L = T.lines(Path(sys.argv[1]).expanduser() / "voynich_20261028/data/ZL3b-n.txt")
tk = T.tokens(L); G = sorted({g for _, g, _ in tk}); r = random.Random(0); t1 = time.time(); c1 = time.process_time()
for _ in range(10):
    S = T.F.shuffled([t for t in tk if t[2] in ("in", "para")], r); c, n = T.F.model(S); T.F.excess(S, "para", c, n, G)
print(f"load {t1 - t0:.1f} s; 10 draws wall {time.time() - t1:.2f} s, cpu {time.process_time() - c1:.2f} s")
