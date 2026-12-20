"""T060: edge MI excess by word position within the line. Usage: t060_edge_pos.py REPO BIBLES WORK DL"""
import random, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t072_uncertain import excess  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    print("| Group | Pair position | Pairs | Edge MI excess (1,000-pair samples, mean of 5) |\n|---|---|---:|---:|")
    for L in "AB":
        by = defaultdict(list)
        for r in vx.lines():
            if r["lang"] != L: continue
            ws = r["words"]; n = len(ws)
            for i in range(n - 1):
                k = "first pair" if i == 0 else "last pair" if i == n - 2 else f"pair {i + 1}" if i < 5 else "pair 6+"
                by[k].append((vx.glyphs(ws[i])[-1], vx.glyphs(ws[i + 1])[0]))
        vals = {}
        for k in ("first pair", "pair 2", "pair 3", "pair 4", "pair 5", "pair 6+", "last pair"):
            p = by[k]; s = [excess(random.Random(j).sample(p, min(1000, len(p)))) for j in range(5)]
            vals[k] = sum(s) / 5; print(f"| Voynich {L} | {k} | {len(p):,} | {vals[k]:+.3f} |")
        m = sum(vals.values()) / len(vals); dev = max(abs(v - m) / m for v in vals.values())
        print(f"| Voynich {L} | max deviation from mean | | {dev:.0%} (habit-like if <= 30%) |")
