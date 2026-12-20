"""T266: run-together habit (omit the space between two words) on the T250 model; fit on run-together share, check packing and traits.
Usage: t266_join_habit.py REPO BIBLES WORK DL LAYOUT"""
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len, traits  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t229_period import dist  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup, score, generate  # noqa: E402
from t248_packing import packing, ok  # noqa: E402
from t252_joins import joins  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402

OMEGAS = (0, .01, .02, .04, .06, .08, .12, .16)

def join(T, omega, seed):
    rnd = random.Random(seed); out = []
    for pg in T:
        npg = []
        for para in pg:
            npara = []
            for ln in para:
                nl, k = [], 0
                while k < len(ln):
                    if k + 1 < len(ln) and rnd.random() < omega: nl.append(ln[k] + ln[k + 1]); k += 2
                    else: nl.append(ln[k]); k += 1
                npara.append(nl)
            npg.append(npara)
        out.append(npg)
    return out

def flat(T): return [w for pg in T for p in pg for l in p for w in l]

def share(T): return joins(flat(T))[1]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    tv, dv = traits(V), dist(V); toks = setup(N, V, "German", bib, dl, L); ctl = setup(N, V, "English", bib, dl, L)
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len(flat(T0)) / mean_len(words(V))
    vj = joins(words(V))[1]; vp = packing(words(V))
    out = [f"### Layout {L}: Voynich run-together share {vj:.1%}; packing by start / by ending / types used twice {vp[0]:.1%} / {vp[1]:.1%} / {vp[2]:.1%}\n"]
    base5 = generate(N, toks, sk, sc, ratio, Bt, Gm, S, 5, **hab)[0]; tgt = share(join(generate(N, ctl, sk, sc, ratio, Bt, Gm, S, 99, **hab)[0], .04, 99))
    grid = {o: share(join(base5, o, 5)) for o in OMEGAS}; rec = min(OMEGAS, key=lambda o: abs(grid[o] - tgt)); fit = min(OMEGAS, key=lambda o: abs(grid[o] - vj))
    out.append(f"- Control: English target omega .04 (share {tgt:.1%}) recovered as {rec} -> {'PASS' if abs(OMEGAS.index(rec) - OMEGAS.index(.04)) <= 1 else 'FAIL'}")
    out.append(f"- Grid (run-together share): {'; '.join(f'{o}: {grid[o]:.1%}' for o in OMEGAS)} -> fit omega {fit}\n")
    print("\n".join(out), file=sys.stderr, flush=True)
    out.append("| Model | Misses per seed (of 18) | Mean | Run-together share | Packing by start per seed | Start matches | By ending | Types used twice | Most often missed |\n|---|---|---:|---:|---|---:|---:|---:|---|")
    for name, o in (("T250 model", 0), (f"Run-together habit, omega {fit}", fit)):
        per, js, pk, often = [], [], [], Counter()
        for seed in range(7, 12):
            T = join(generate(N, toks, sk, sc, ratio, Bt, Gm, S, seed, **hab)[0], o, seed); _, m = score(T, tv, dv)
            per.append(len(m)); js.append(share(T)); pk.append(packing(flat(T))); often.update(m)
        out.append(f"| {name} | {', '.join(map(str, per))} | {statistics.mean(per):.1f} | {statistics.mean(js):.1%} | {', '.join(f'{p[0]:.1%}' for p in pk)} | "
                   f"{sum(ok(p[0], vp[0]) for p in pk)}/5 | {statistics.mean(p[1] for p in pk):.1%} | {statistics.mean(p[2] for p in pk):.1%} | {', '.join(f'{k} ({v}/5)' for k, v in often.most_common(5)) or '-'} |")
        print(out[-1], file=sys.stderr, flush=True)
    print("\n".join(out) + "\n")
