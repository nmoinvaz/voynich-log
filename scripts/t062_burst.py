"""T062: share of mid-frequency repeat occurrences inside the same 8-word window, real vs within-page shuffle.
Usage: t062_burst.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def same_window(pgs, mid, k=8):
    hit = tot = 0
    for p in pgs:
        for s in range(0, len(p), k):
            win = p[s:s + k]; c = Counter(w for w in win if w in mid)
            hit += sum(v - 1 for v in c.values())
        tot += sum(1 for w in p if w in mid)
    return hit / tot

def ratio(pgs):
    f = Counter(w for p in pgs for w in p); mid = {w for w, c in f.items() if 5 <= c <= 99}
    r = same_window(pgs, mid); s = sum(same_window(vx.shuffle_within(pgs, i), mid) for i in range(10)) / 10
    return r, s, r / s

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    texts = {"Voynich A": vx.voynich_pages("A"), "Voynich B": vx.voynich_pages("B"), "Timm generator": vx.pages(vx.timm())}
    for n in vx.LANGS5: texts[n] = vx.pages(vx.bible(n)[:30000])
    print("| Text | Mid-frequency repeats in same 8-word window | After page shuffle | Ratio |\n|---|---:|---:|---:|")
    res = {}
    for n, pgs in texts.items():
        r, s, q = ratio(pgs); res[n] = q; print(f"| {n} | {r:.2%} | {s:.2%} | {q:.2f} |")
    lmax = max(res[n] for n in vx.LANGS5); t = res["Timm generator"]
    for L in "AB":
        q = res[f"Voynich {L}"]
        print(f"Voynich {L}: {q:.2f}; above every language ({lmax:.2f})? {q > lmax}; within 25% of Timm ({t:.2f})? {abs(q - t) <= 0.25 * t}")
