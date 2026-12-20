"""T077: positional variant by matched surplus/deficit across rests. Usage: t077_surplus.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t063_two_processes import spearman  # noqa: E402

def score(lines, a, b, unit, side="start"):
    pos, mid = Counter(), Counter()
    for l in lines:
        if len(l) < 3: continue
        w = unit(l[0] if side == "start" else l[-1])
        key = (w[0], "".join(w[1:])) if side == "start" else (w[-1], "".join(w[:-1]))
        pos[key] += 1
        for x in l[1:-1]:
            u = unit(x); mid[(u[0], "".join(u[1:])) if side == "start" else (u[-1], "".join(u[:-1]))] += 1
    np_, nm = sum(pos.values()), sum(mid.values())
    rests = [k for (g, k) in set(mid) if g == a and mid[(a, k)] + pos[(a, k)] >= 10 and mid[(b, k)] + pos[(b, k)] >= 10]
    lr = lambda g, k: math.log(((pos[(g, k)] + 0.5) / np_) / ((mid[(g, k)] + 0.5) / nm))
    xa = [lr(a, k) for k in rests]; xb = [lr(b, k) for k in rests]
    return len(rests), (spearman(xa, xb) if len(rests) >= 5 else float("nan"))

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); rnd = random.Random(4)
    lat = vx.bible("Latin")[:30000]; lines = [lat[i:i + 8] for i in range(0, len(lat), 8)]
    half = [[("s" + l[0][1:]) if l[0].startswith("d") and rnd.random() < 0.5 else l[0]] + l[1:] for l in lines]
    print("| Text | Shared rests | Spearman (s surplus vs d surplus at line start) |\n|---|---:|---:|")
    for name, ls in (("Latin, 50% of line-initial d- written s- (positive control)", half), ("Latin, plain (negative control)", lines)):
        n, r = score(ls, "s", "d", list); print(f"| {name} | {n} | {r:+.2f} |")
    for L in "AB":
        n, r = score([x["words"] for x in vx.lines() if x["lang"] == L], "s", "d", vx.glyphs); print(f"| Voynich {L} | {n} | {r:+.2f} |")
