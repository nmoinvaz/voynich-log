"""T082: token-mass overlap Herbal A vs Herbal B (topic held), vs A half/half and Latin book pairs. Usage: t082_herbal_ab.py REPO BIBLES WORK DL"""
import itertools, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx, t051_uniformity as un  # noqa: E401,E402
from t052_respell import overlap  # noqa: E402

N = 2500
if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); ha, hb = [], []
    for r in vx.lines():
        n = int(re.match(r"f(\d+)", r["page"])[1])
        if n <= 25 and r["lang"] == "A": ha += r["words"]
        if 26 <= n <= 57 and r["lang"] == "B": hb += r["words"]
    print(f"Herbal A {len(ha):,} tokens, Herbal B {len(hb):,}")
    print("| Pair (2,500 tokens each) | Overlap |\n|---|---:|")
    print(f"| Herbal A first vs second part (same system) | {overlap(Counter(ha[:N]), Counter(ha[-N:])):.1%} |")
    ab = overlap(Counter(ha[:N]), Counter(hb[:N])); print(f"| Herbal A vs Herbal B | {ab:.1%} |")
    un.N = N; bk = un.books("Latin"); pairs = [overlap(Counter(bk[a]), Counter(bk[b])) for a, b in itertools.combinations(bk, 2)]
    print(f"| Latin book pairs ({len(pairs)}) | min {min(pairs):.1%}, median {sorted(pairs)[len(pairs) // 2]:.1%}, max {max(pairs):.1%} |")
    print(f"verdict: A/B {ab:.1%} below every Latin book pair ({min(pairs):.1%})? {ab < min(pairs)}")
