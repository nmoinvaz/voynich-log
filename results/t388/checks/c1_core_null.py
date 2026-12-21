"""T388 check 1 (exploratory): does T225's best core survive a within-page partner shuffle?
T225 shuffles the second word of each pair over the whole text (mx.pair_excess). Here the second word is
shuffled only among pairs of the same page. Usage: c1_core_null.py REPO BIBLES WORK DL"""
import math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t388/scripts")
import mx, vx  # noqa: E402
from anomaly_map import one_off  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len  # noqa: E402
from t225_grid import GRID, cut  # noqa: E402
from t221_solver2 import full_bible  # noqa: E402


def page_pairs(T):
    return [[(a, b) for para in pg for ln in para for a, b in zip(ln, ln[1:]) if a != b and not one_off(a, b)] for pg in T]


def excess(pp, f, reps, page):
    P = [[(f(a), f(b)) for a, b in p] for p in pp]; flat = [x for p in P for x in p]; base = 0
    for s in range(reps):
        r = random.Random(s)
        if page:
            sh = []
            for p in P:
                ys = [y for _, y in p]; r.shuffle(ys); sh += [(x, y) for (x, _), y in zip(p, ys)]
        else:
            ys = [y for _, y in flat]; r.shuffle(ys); sh = [(x, y) for (x, _), y in zip(flat, ys)]
        base += mx.mi(sh)
    return mx.mi(flat) - base / reps


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); V = {L: structure(L) for L in "AB"}
    bw = full_bible(Path(sys.argv[2])); la = [tuple(w) for w in bw[:60000]]
    lat = wrap_into(la, skeleton(V["B"]), mean_len(la[:20000]) / mean_len(words(V["B"])))
    print("| Text | Null | " + " | ".join(f"a{a} b{b}" for a, b in GRID) + " | Best |\n|---|---|" + "---:|" * (len(GRID) + 1))
    for name, T in [("Latin poured (B layout)", lat), ("Voynich A", V["A"]), ("Voynich B", V["B"])]:
        pp = page_pairs(T)
        for page in (False, True):
            g = {k: excess(pp, lambda w, k=k: cut(w, *k), 3, page) for k in GRID}; best = max(g, key=g.get)
            print(f"| {name} | {'within page' if page else 'whole text (T225)'} | " + " | ".join(f"{g[k]:+.3f}" for k in GRID) + f" | a{best[0]} b{best[1]} |", flush=True)
