"""T054: share of tokens whose nearest earlier edit-1 relative is within 10 words, real vs page shuffle.
Usage: t054_selfcite.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def ed1(a, b):
    if a == b or abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b): a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]: i += 1
    return a[i:] == b[i + 1:]

def share(pgs, back=10):
    hit = tot = 0
    for p in pgs:
        for i, w in enumerate(p):
            tot += 1
            if any(ed1(p[j], w) for j in range(max(0, i - back), i)): hit += 1
    return hit / tot

def row(name, pgs):
    real = share(pgs); sh = sum(share(vx.shuffle_within(pgs, s)) for s in range(5)) / 5
    return name, real, sh, real - sh

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    rows = [row("Voynich A (pages)", vx.voynich_pages("A")), row("Voynich B (pages)", vx.voynich_pages("B")),
            row("Timm generator", vx.pages(vx.timm()))]
    rows += [row(n, vx.pages(vx.bible(n)[:30000])) for n in vx.LANGS5]
    print("| Text | Relative within 10 words | Same after page shuffle | Excess |\n|---|---:|---:|---:|")
    for n, r, s, e in rows: print(f"| {n} | {r:.1%} | {s:.1%} | {e:+.1%} |")
    ex = {n: e for n, _, _, e in rows}
    t = ex["Timm generator"]; lmax = max(ex[n] for n in vx.LANGS5)
    for L in "AB":
        e = ex[f"Voynich {L} (pages)"]
        print(f"Voynich {L}: excess {e:+.1%}; >= half Timm ({t / 2:+.1%})? {e >= t / 2}; above every language ({lmax:+.1%})? {e > lmax}")
