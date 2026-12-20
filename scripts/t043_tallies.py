"""T043: do i- and e-run lengths step +1 between neighbors (counting)? Usage: t043_tallies.py REPO BIBLES WORK DL"""
import math, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chant_match as cm  # noqa: E402

def runs(w):
    s = "".join("I" if g == "i" else "E" if g == "e" else f"<{g}>" for g in w)
    skel = re.sub(r"I+", "I", re.sub(r"E+", "E", s))
    lens = [len(m) for m in re.findall(r"I+|E+", s)]
    return skel, lens

def steps(lines):
    c = Counter()
    for ws in lines:
        for a, b in zip(ws, ws[1:]):
            (sa, la), (sb, lb) = runs(a), runs(b)
            if sa == sb and la != lb and sum(x != y for x, y in zip(la, lb)) == 1:
                d = next(y - x for x, y in zip(la, lb) if x != y); c[d] += 1
    return c

def binom_ge(k, n):
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n

if __name__ == "__main__":
    lang = {}
    for raw in open(Path(sys.argv[1]) / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]
    allv = cm.voynich_lines(Path(sys.argv[1]) / "voynich_20261028/data/ZL3b-n.txt")
    print("| Text | Pairs differing in one run | +1 | -1 | +2 | -2 | p(+1 > -1) | Shuffled pairs (mean) | Shuffled +1 share |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for L in ("A", "B"):
        lines = [ws for loc, ws in allv if lang.get(loc.split(".")[0]) == L]
        c = steps(lines); n = c[1] + c[-1]
        sh = [steps([random.Random(s * 7 + i).sample(ws, len(ws)) for i, ws in enumerate(lines)]) for s in range(100)]
        mpairs = sum(sum(x.values()) for x in sh) / 100
        share = sum(x[1] for x in sh) / max(1, sum(x[1] + x[-1] for x in sh))
        print(f"| Voynich {L} | {sum(c.values())} | {c[1]} | {c[-1]} | {c[2]} | {c[-2]} | {binom_ge(c[1], n):.3f} | {mpairs:.0f} | {share:.0%} |")
