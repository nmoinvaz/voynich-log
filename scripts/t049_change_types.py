"""T049: what changes between one-off neighbors (adjacent) vs one-off pairs 10-50 words apart on the same page.
Usage: t049_change_types.py REPO BIBLES WORK DL"""
import math, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def change(a, b):
    a, b = vx.glyphs(a), vx.glyphs(b)
    if len(a) == len(b):
        d = [i for i in range(len(a)) if a[i] != b[i]]
        if len(d) == 1: i = d[0]; return ("sub", "start" if i == 0 else "end" if i == len(a) - 1 else "mid", tuple(sorted((a[i], b[i]))))
        return None
    if abs(len(a) - len(b)) != 1: return None
    s, l = (a, b) if len(a) < len(b) else (b, a); i = 0
    while i < len(s) and s[i] == l[i]: i += 1
    if s[i:] != l[i + 1:]: return None
    return ("indel", "start" if i == 0 else "end" if i == len(l) - 1 else "mid", l[i])

def chisq(c1, c2, keys):
    n1, n2 = sum(c1[k] for k in keys), sum(c2[k] for k in keys); x = 0
    for k in keys:
        t = c1[k] + c2[k]; e1, e2 = t * n1 / (n1 + n2), t * n2 / (n1 + n2)
        x += (c1[k] - e1) ** 2 / e1 + (c2[k] - e2) ** 2 / e2
    return x, len(keys) - 1

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    for L in "AB":
        adj, far = Counter(), Counter()
        for p in vx.voynich_pages(L):
            for i in range(len(p)):
                for j in range(i + 1, min(len(p), i + 51)):
                    if j - i == 1 or j - i >= 10:
                        c = change(p[i], p[j])
                        if c: (adj if j - i == 1 else far)[c[:2] if c[0] == "indel" else c[:2]] += 1
        keys = [k for k in set(adj) | set(far) if adj[k] + far[k] >= 10]
        x, df = chisq(adj, far, keys); na, nf = sum(adj.values()), sum(far.values())
        print(f"\n**Voynich {L}**: {na} adjacent one-off pairs, {nf} pairs 10-50 apart; chi-square {x:.1f} on {df} df\n")
        print("| Change | Adjacent share | Far share | Ratio |\n|---|---:|---:|---:|")
        for k in sorted(keys, key=lambda k: -adj[k]):
            a, f = adj[k] / na, far[k] / nf; print(f"| {k[0]} at {k[1]} | {a:.1%} | {f:.1%} | {a / f if f else float('inf'):.2f} |")
