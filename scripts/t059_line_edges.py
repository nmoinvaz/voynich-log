"""T059: line-initial and line-final word types vs their mid-line rate. Usage: t059_line_edges.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def report(name, lines):
    first = Counter(l[0] for l in lines if len(l) >= 3); last = Counter(l[-1] for l in lines if len(l) >= 3)
    mid = Counter(w for l in lines if len(l) >= 3 for w in l[1:-1]); nf, nl, nm = sum(first.values()), sum(last.values()), sum(mid.values())
    out = []
    for kind, c, n in (("initial", first, nf), ("final", last, nl)):
        top = c.most_common(20); rare = [w for w, k in top if (mid[w] / nm) < 0.2 * (k / n)]
        out.append((kind, len(rare), ", ".join(f"{w} {k}" for w, k in top[:6]), ", ".join(rare[:8])))
    for kind, r, t, rs in out: print(f"| {name} | {kind} | {r}/20 | {t} | {rs} |")

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    print("| Text | Line edge | Top-20 edge types rare mid-line (<0.2x) | Top edge types | Edge-only examples |\n|---|---|---:|---|---|")
    for L in "AB": report(f"Voynich {L}", [r["words"] for r in vx.lines() if r["lang"] == L])
    t = vx.timm(); report("Timm (8-word cuts)", [t[i:i + 8] for i in range(0, len(t), 8)])
    for n in ("Latin", "Vietnamese"):
        w = vx.bible(n)[:30000]; report(f"{n} (8-word cuts)", [w[i:i + 8] for i in range(0, len(w), 8)])
