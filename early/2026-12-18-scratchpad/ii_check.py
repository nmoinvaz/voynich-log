import random, statistics, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import mx
import t315_biliteral_all as T
mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
import fabriquer3 as F3
sys.argv = argv
V = F3.B.voynich("ZL", "B"); ss0 = T.pages_bits(V, T.FEATURES["i/ii"][0])
for drop in (0, 4, 8, 16):
    ss = [s[drop:] for s in ss0]; r = random.Random(7); d = T.dstat(ss, 4)
    null = [T.dstat(T.null_draw(ss, r, True), 4) for _ in range(300)]
    hs = [T.ent(__import__("collections").Counter(tuple(s[i:i + 4]) for s in ss for i in range(p, len(s) - 3, 4))) for p in range(4)]
    print(f"drop first {drop:2d} bits per page: z {(d - statistics.mean(null)) / statistics.stdev(null):.2f}; phase entropies " + " ".join(f"{h:.4f}" for h in hs))
