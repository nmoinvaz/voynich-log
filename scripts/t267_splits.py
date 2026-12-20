"""T267: run-together share with a minimum part length (artifact check for T252).
Usage: t267_splits.py REPO BIBLES WORK DL"""
import json, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup, generate  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402

def share(ws, k):
    c = Counter(ws); common = {w for w, n in c.items() if n >= 5}; hap = [w for w, n in c.items() if n == 1]
    return sum(any(w[:i] in common and w[i:] in common for i in range(k, len(w) - k + 1)) for w in hap) / len(hap)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv"); la = [tuple(w) for w in vx.bible("Latin")]
    print("## T267: run-together share by minimum part length\n\n| Layout | Text | Parts >= 1 | >= 2 | >= 3 | >= 4 |\n|---|---|---:|---:|---:|---:|"); res = {}
    for L in "AB":
        V = structure(L); W = words(V); sk = skeleton(V); r = edge_ratio(V); cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]
        toks = setup(N, V, "German", bib, dl, L); T0, _ = generate(N, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(W)
        M = [w for pg in generate(N, toks, sk, sc, r, cfg["beta"], cfg["gamma"], cfg["sigma"], 7, **HABITS[L])[0] for p in pg for l in p for w in l]
        for name, t in (("Voynich", W), ("T250 model", M), ("Latin", la[:len(W)])):
            res[(L, name)] = [share(t, k) for k in (1, 2, 3, 4)]; print(f"| {L} | {name} | " + " | ".join(f"{x:.1%}" for x in res[(L, name)]) + " |", flush=True)
    print()
    for L in "AB":
        d = res[(L, "Voynich")][2] - res[(L, "T250 model")][2]
        print(f"- {L}: Voynich minus model at >= 3 glyphs {100 * d:+.1f} points -> {'genuine' if d >= .10 else 'artifact' if d < .05 else 'undecided'}")
