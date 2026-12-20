"""T244 robustness (exploratory): misses over 5 evaluation seeds at each entry's tuned settings.
Usage: t244_seeds.py REPO BIBLES WORK DL RESULTDIR"""
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len, traits  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate, misses  # noqa: E402

ENTRIES = ["English", "German", "French", "English shuffled", "English iid letters", "Pliny", "Pliny shuffled"]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, rd = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])
    V = {L: structure(L) for L in "AB"}; N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    tv = {L: traits(V[L], layout=False) for L in "AB"}; dv = {L: dist(V[L]) for L in "AB"}; ratio = {L: edge_ratio(V[L]) for L in "AB"}
    print("## T244 robustness (exploratory): window hybrid misses over 5 evaluation seeds (tuned settings from T241)\n")
    print("| Text | Misses A+B per seed (7-11) | Mean | Most often missed |\n|---|---|---:|---|")
    for text in ENTRIES:
        cfg = json.loads((rd / f"{text.replace(' ', '_')}__W.json").read_text())["layouts"]; ws = plain_words(text, bib, dl); half = len(ws) // 2; WS = {"B": ws[:half], "A": ws[half:]}
        per, often = [], Counter()
        prep = {}
        for L in "AB":
            CB = Codebook(V[L], N, WS[L], 0); toks = units(WS[L], CB.code, random.Random(20261218)); sk = skeleton(V[L])
            T0, _ = generate(N, CB, toks, sk, 1.0, ratio[L], 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V[L]))
            prep[L] = (CB, toks, sk, sc)
        for seed in range(7, 12):
            tot = 0
            for L in "AB":
                CB, toks, sk, sc = prep[L]; c = cfg[L]; T, _ = generate(N, CB, toks, sk, sc, ratio[L], c["beta"], c["gamma"], c["sigma"], seed)
                m = misses(traits(T, layout=False), dist(T), tv[L], dv[L]); tot += len(m); often.update(f"{k} {L}" for k in m)
            per.append(tot)
        print(f"| {text} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(4))} |", flush=True)
    print()
