"""T066: across-space vs within-word pair preferences (obs/exp), Spearman over cells. Usage: t066_stream.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t063_two_processes import spearman  # noqa: E402

def rho(units_lines):
    ac = Counter(); wi = Counter()
    for ln in units_lines:
        for a, b in zip(ln, ln[1:]): ac[(a[-1], b[0])] += 1
        for w in ln:
            for x, y in zip(w, w[1:]): wi[(x, y)] += 1
    na = sum(ac.values()); ea = Counter(); sa = Counter()
    for (x, y), c in ac.items(): ea[x] += c; sa[y] += c
    nw = sum(wi.values()); fx = Counter(); fy = Counter()
    for (x, y), c in wi.items(): fx[x] += c; fy[y] += c
    xs, ys = [], []
    for (x, y), c in ac.items():
        e = ea[x] * sa[y] / na
        if e < 20 or fx[x] == 0 or fy[y] == 0: continue
        xs.append(c / e); ys.append(wi[(x, y)] / (fx[x] * fy[y] / nw))
    return spearman(xs, ys), len(xs)

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    texts = {f"Voynich {L}": [[vx.glyphs(w) for w in r["words"]] for r in vx.lines() if r["lang"] == L] for L in "AB"}
    t = [vx.glyphs(w) for w in vx.timm()]; texts["Timm generator"] = [t[i:i + 8] for i in range(0, len(t), 8)]
    for n in vx.LANGS5:
        w = [list(x) for x in vx.bible(n)[:30000]]; texts[n] = [w[i:i + 8] for i in range(0, len(w), 8)]
    print("| Text | Cells | Spearman rho (across-space vs within-word preference) |\n|---|---:|---:|"); res = {}
    for n, ln in texts.items():
        r, k = rho(ln); res[n] = r; print(f"| {n} | {k} | {r:+.2f} |")
    lmax = max(res[n] for n in vx.LANGS5)
    for L in "AB": print(f"Voynich {L}: {res[f'Voynich {L}']:+.2f}; exceeds every language ({lmax:+.2f}) by >= 0.2? {res[f'Voynich {L}'] >= lmax + 0.2}")
