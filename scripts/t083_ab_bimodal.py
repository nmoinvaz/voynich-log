"""T083: per-page B-score and a 2-Gaussian EM fit; Ashman's D. Usage: t083_ab_bimodal.py REPO BIBLES WORK DL"""
import math, statistics as stt, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def em(x, it=500):
    x = sorted(x); m1, m2 = stt.mean(x[:len(x) // 2]), stt.mean(x[len(x) // 2:]); s1 = s2 = stt.pstdev(x); w = 0.5
    for _ in range(it):
        p = lambda v, m, s: math.exp(-(v - m) ** 2 / (2 * s * s)) / s
        r = [w * p(v, m1, s1) / (w * p(v, m1, s1) + (1 - w) * p(v, m2, s2) + 1e-300) for v in x]
        n1 = sum(r); n2 = len(x) - n1; w = n1 / len(x)
        m1 = sum(a * v for a, v in zip(r, x)) / n1; m2 = sum((1 - a) * v for a, v in zip(r, x)) / n2
        s1 = max(1e-3, math.sqrt(sum(a * (v - m1) ** 2 for a, v in zip(r, x)) / n1)); s2 = max(1e-3, math.sqrt(sum((1 - a) * (v - m2) ** 2 for a, v in zip(r, x)) / n2))
    return m1, s1, m2, s2, w

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); pg = defaultdict(list); lang = {}
    for r in vx.lines(): pg[r["page"]] += r["words"]; lang[r["page"]] = r["lang"]
    sc = {}
    for p, w in pg.items():
        if len(w) < 50: continue
        edy = sum(x.endswith("dy") for x in w) / len(w)
        cho = sum(x.startswith(("ch", "sh")) and ("or" in x or "ol" in x) for x in w) / len(w)
        sc[p] = edy - cho
    x = list(sc.values()); m1, s1, m2, s2, w = em(x)
    D = math.sqrt(2) * abs(m1 - m2) / math.sqrt(s1 ** 2 + s2 ** 2)
    print(f"pages {len(x)}; components: mean {m1:+.3f} sd {s1:.3f} weight {w:.2f} | mean {m2:+.3f} sd {s2:.3f} weight {1 - w:.2f}; Ashman's D {D:.2f} (bimodal if > 2)")
    bins = defaultdict(lambda: [0, 0, 0])
    for p, v in sc.items(): b = math.floor(v / 0.05) * 0.05; bins[b][{"A": 0, "B": 1}.get(lang[p], 2)] += 1
    print("| B-score bin | Currier A pages | Currier B pages | Unassigned |\n|---|---:|---:|---:|")
    for b in sorted(bins): print(f"| {b:+.2f} to {b + 0.05:+.2f} | {bins[b][0]} | {bins[b][1]} | {bins[b][2]} |")
