"""T056: edge MI excess within lines vs across line breaks. Usage: t056_edge_lines.py REPO BIBLES WORK DL"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t045_separators import mi  # noqa: E402

def edge(w, unit): return unit(w)[-1]
def start(w, unit): return unit(w)[0]

def split_pairs(paras, unit):
    within, across = [], []
    for lines in paras:
        for ln in lines: within += [(edge(a, unit), start(b, unit)) for a, b in zip(ln, ln[1:])]
        across += [(edge(a[-1], unit), start(b[0], unit)) for a, b in zip(lines, lines[1:])]
    return within, across

def excess(pairs, seed_pool):
    # baseline: the same pairs with their start glyphs shuffled among themselves (keeps both marginals)
    ends = [a for a, _ in pairs]; base = []
    for s in range(5):
        rnd = random.Random(s); starts = [b for _, b in pairs]; rnd.shuffle(starts)
        base.append(mi(list(zip(ends, starts[:len(ends)]))))
    return mi(pairs) - sum(base) / 5

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    out = {}
    for L in "AB":
        paras, cur, last = [], [], None
        for r in vx.lines():
            if r["lang"] != L: continue
            if r["page"] != last and cur: paras.append(cur); cur = []
            cur.append(r["words"]); last = r["page"]
        paras.append(cur)
        out[f"Voynich {L}"] = (paras, vx.glyphs)
    for n in ("Latin", "Vietnamese", "Italian"):
        w = vx.bible(n)[:30000]; ln = [w[i:i + 8] for i in range(0, len(w), 8)]
        out[f"{n}, 8-word lines"] = ([ln[i:i + 30] for i in range(0, len(ln), 30)], list)
    print("| Text | Within-line pairs | Excess within | Across-line pairs | Excess across | Across / within |\n|---|---:|---:|---:|---:|---:|")
    for n, (paras, unit) in out.items():
        wi, ac = split_pairs(paras, unit)
        # across-line MI from few pairs is biased up; compare against a within-line subsample of equal size
        rnd = random.Random(1); sub = rnd.sample(wi, len(ac))
        ew, ea = excess(sub, wi), excess(ac, wi)
        print(f"| {n} | {len(wi):,} (sample {len(sub):,}) | {ew:+.3f} | {len(ac):,} | {ea:+.3f} | {ea / ew:.0%} |")
