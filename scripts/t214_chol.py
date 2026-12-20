"""T214: chol chol chol beside cthaiin at f8v.8 and f47r.7 (X post) vs the base rate of shared neighbors.
Usage: t214_chol.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def runs(lines, x):
    """(line id, left neighbor, right neighbor, run length) for maximal runs of x."""
    out = []
    for k, r in enumerate(lines):
        ws = r["words"]; i = 0
        while i < len(ws):
            if ws[i] != x: i += 1; continue
            j = i
            while j < len(ws) and ws[j] == x: j += 1
            out.append((k, ws[i - 1] if i else None, ws[j] if j < len(ws) else None, j - i, r["page"])); i = j
    return out

def share(a, b):
    sa = {("L", a[1]), ("R", a[2])} - {("L", None), ("R", None)}; sb = {("L", b[1]), ("R", b[2])} - {("L", None), ("R", None)}
    words = {w for _, w in sa} & {w for _, w in sb}
    if not words: return None
    same_side = bool(sa & sb); return "same side" if same_side else "opposite sides"

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); L = [r for r in vx.lines()]
    R = runs(L, "chol"); tri = [r for r in R if r[3] == 3]
    print("## T214: chol chol chol and its neighbors\n\n| Page | Left | Right |\n|---|---|---|")
    for r in tri: print(f"| {r[4]} | {r[1]} | {r[2]} |")
    pairs = [(a, b) for a, b in combinations(R, 2) if a[0] != b[0]]; kinds = Counter(share(a, b) for a, b in pairs)
    n = len(pairs); any_ = n - kinds[None]
    print(f"\n{len(R):,} chol runs; {n:,} pairs on different lines.\n\n| Pairs of chol runs | Share |\n|---|---:|\n| Share any neighbor word | {any_ / n:.1%} |\n| Shared word on opposite sides | {kinds['opposite sides'] / n:.1%} |\n")
    nb = Counter(w for r in R for w in (r[1], r[2]) if w); tot = sum(nb.values())
    print("| Commonest chol neighbors | Count | Share of neighbor slots |\n|---|---:|---:|")
    for w, c in nb.most_common(8): print(f"| {w} | {c} | {c / tot:.1%} |")
    allw = Counter(w for r in L for w in r["words"]); N = sum(allw.values())
    print(f"\ncthaiin: {allw['cthaiin']} tokens ({allw['cthaiin'] / N:.2%} of all words), {nb['cthaiin']} of {tot} chol neighbor slots ({nb['cthaiin'] / tot:.1%}).\n")
    abab = Counter(); trip = Counter()
    for r in L:
        ws = r["words"]
        for i in range(len(ws) - 3):
            if ws[i] == ws[i + 2] and ws[i + 1] == ws[i + 3] and ws[i] != ws[i + 1]: abab[(ws[i], ws[i + 1])] += 1
        for i in range(len(ws) - 2):
            if ws[i] == ws[i + 1] == ws[i + 2] and (i == 0 or ws[i - 1] != ws[i]): trip[ws[i]] += 1
    print(f"ABAB pairs (like shol kaiin shol kaiin): {sum(abab.values())} sites: " + ", ".join(f"{a} {b}" + (f" x{c}" if c > 1 else "") for (a, b), c in abab.most_common()) + "\n")
    print(f"Exact triples X X X: {sum(trip.values())} sites, {len(trip)} words; words at >= 2 sites: " + ", ".join(f"{w} {c}" for w, c in trip.most_common() if c >= 2) + "\n")
    multi = [w for w, c in trip.items() if c >= 2]; sh = 0; tot2 = 0
    for w in multi:
        T = [r for r in runs(L, w) if r[3] >= 3]
        for a, b in combinations(T, 2): tot2 += 1; sh += share(a, b) is not None
    print(f"Among pairs of triple sites of the same word: {sh} of {tot2} share a neighbor.\n")
