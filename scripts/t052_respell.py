"""T052: can up to 3 glyph-string rewrite rules turn A's vocabulary into B's? Greedy search, token-weighted overlap.
Control: two halves of Latin (ceiling) and Latin -> Italian (should stay below). Usage: t052_respell.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def overlap(src, dst):
    # share of src tokens whose form is among dst's types, weighted by min frequency share
    ns, nd = sum(src.values()), sum(dst.values())
    return sum(min(c / ns, dst[w] / nd) for w, c in src.items())

def apply(c, rules):
    out = Counter()
    for w, k in c.items():
        for a, b in rules: w = w.replace(a, b)
        out[w] += k
    return out

def search(src, dst, alphabet, steps=3):
    rules = []; best = overlap(src, dst)
    cand = sorted({a for a in alphabet} | {a + b for a in alphabet for b in alphabet}, key=len)
    cand = [x for x in cand if sum(c for w, c in src.items() if x in w) >= 50]
    targets = sorted({a for a in alphabet} | {a + b for a in alphabet for b in alphabet} | {""})
    for _ in range(steps):
        top = None
        for a in cand:
            for b in targets:
                if a == b: continue
                s = overlap(apply(src, rules + [(a, b)]), dst)
                if top is None or s > top[0]: top = (s, (a, b))
        if top[0] <= best + 0.005: break
        best = top[0]; rules.append(top[1])
    return best, rules

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    A, B = Counter(vx.voynich("A")[:10000]), Counter(vx.voynich("B")[:10000])
    lat = vx.bible("Latin"); ita = vx.bible("Italian")
    L1, L2, I2 = Counter(lat[:10000]), Counter(lat[30000:40000]), Counter(ita[30000:40000])
    print("| Pair | Overlap before | After up to 3 rules | Rules |\n|---|---:|---:|---|")
    for name, s, d, alpha in (("Latin part 1 -> Latin part 2 (ceiling)", L1, L2, None), ("Latin -> Italian (different language)", L1, I2, "abcdefghilmnopqrstuvxyz"),
                              ("Voynich A -> B", A, B, "acdehiklmnopqrsty")):
        before = overlap(s, d)
        if alpha is None: print(f"| {name} | {before:.1%} | | |"); continue
        aft, rules = search(s, d, alpha); print(f"| {name} | {before:.1%} | {aft:.1%} | {', '.join(f'{a}->{b or chr(8709)}' for a, b in rules)} |")
