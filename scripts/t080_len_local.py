"""T080: lag-1 word-length correlation minus within-line shuffles, with and without near-relative pairs.
Usage: t080_len_local.py REPO BIBLES WORK DL"""
import random, statistics as stt, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def ed(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]

def corr(lines, skip_near, n=lambda w: len(vx.glyphs(w))):
    x, y = [], []
    for l in lines:
        for a, b in zip(l, l[1:]):
            if skip_near and ed(a, b) <= 2: continue
            x.append(n(a)); y.append(n(b))
    return stt.correlation(x, y)

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    texts = {f"Voynich {L}": [r["words"] for r in vx.lines() if r["lang"] == L] for L in "AB"}
    t = vx.timm(); texts["Timm generator"] = [t[i:i + 8] for i in range(0, len(t), 8)]
    for n in ("Latin", "Vietnamese"):
        w = vx.bible(n)[:30000]; texts[n] = [w[i:i + 8] for i in range(0, len(w), 8)]
    print("| Text | Pairs | Raw | Excess over within-line shuffle | Excess, near pairs (edit <= 2) removed |\n|---|---|---:|---:|---:|")
    for n, ls in texts.items():
        row = []; f = (lambda w: len(vx.glyphs(w))) if n.startswith(("Voynich", "Timm")) else len
        for skip in (False, True):
            r = corr(ls, skip, f); s = stt.mean(corr([random.Random(i * 31 + j).sample(l, len(l)) for j, l in enumerate(ls)], skip, f) for i in range(20))
            row += [r, r - s]
        print(f"| {n} | | {row[0]:+.3f} | {row[1]:+.3f} | {row[3]:+.3f} |")
