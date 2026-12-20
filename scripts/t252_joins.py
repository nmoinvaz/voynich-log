"""T252: are rare Voynich words two common words run together?
Usage: t252_joins.py REPO BIBLES WORK DL"""
import json, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate  # noqa: E402

def joins(ws, ex=6):
    c = Counter(ws); common = {w for w, n in c.items() if n >= 5}; hap = [w for w, n in c.items() if n == 1]
    sp = [w for w in hap if any(w[:i] in common and w[i:] in common for i in range(1, len(w)))]
    return len(hap), len(sp) / len(hap), sorted(sp, key=lambda w: -len(w))[:ex]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"
    V = {L: structure(L) for L in "AB"}; N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv"); ws = plain_words("German", bib, dl); half = len(ws) // 2
    la = [tuple(w) for w in vx.bible("Latin")]; res = {}
    print("## T252: are rare words two common words run together?\n\nHapax types that split into two types each used >= 5 times.\n")
    print("| Text | Hapax types | Split into two common words | Examples |\n|---|---:|---:|---|")
    for L in "AB":
        W = words(V[L]); cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; part = ws[:half] if L == "B" else ws[half:]
        CB = Codebook(V[L], N, part, 0); toks = units(part, CB.code, random.Random(20261218)); sk = skeleton(V[L]); r = edge_ratio(V[L])
        T0, _ = generate(N, CB, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(W)
        M = [w for pg in generate(N, CB, toks, sk, sc, r, cfg["beta"], cfg["gamma"], cfg["sigma"], 7)[0] for p in pg for l in p for w in l]
        for name, t in ((f"Voynich {L}", W), (f"German window hybrid ({L})", M), (f"Latin ({L} size)", la[:len(W)])):
            n, s, ex = joins(t); res[name] = s
            print(f"| {name} | {n:,} | {s:.1%} | {', '.join(''.join(w) for w in ex)} |")
    print()
    for L in "AB":
        d = res[f"Voynich {L}"] - res[f"German window hybrid ({L})"]; print(f"- {L}: Voynich minus model {100 * d:+.1f} points -> {'joins are a Voynich feature' if d >= .10 else 'no'}")
    print()
