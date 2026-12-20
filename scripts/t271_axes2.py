"""T271: T270 with dials scaled to equal strength (multi-direction control).
Usage: t271_axes2.py REPO BIBLES WORK DL"""
import json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup  # noqa: E402
from t253_pages import features  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402
from t255_e_habit import over_all  # noqa: E402
from t265_dials import generate as gen_dials  # noqa: E402
from t270_axes import pages_of, signal_cov, shares  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"; L = "B"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    toks = setup(N, V, "German", bib, dl, L); W = words(V)
    T0 = gen_dials(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(W)
    vr = over_all(pages_of(V)); names = [k for k in vr[1] if not k.startswith("word")][:6]; FB = features(W)
    sds = [statistics.pstdev([FB[k](w) for w in W]) for k in names]; dials = [lambda w, f=FB[k], s=s: f(w) / s for k, s in zip(names, sds)]
    print("| Text | PC1 | PC2 | PC3 | Page style |\n|---|---:|---:|---:|---:|")
    for tau in (.5, 1, 2):
        T = gen_dials(N, toks, sk, sc, ratio, Bt, Gm, S, 7, dials=dials, tau=tau, **hab); Wt = words(T); Fd = features(Wt); F = list(Fd.values())
        sd = [statistics.pstdev([f(w) for w in Wt]) or 1 for f in F]; keep = [j for j, s in enumerate(sd) if s > 1e-9]
        sh = shares(signal_cov(pages_of(T), [F[j] for j in keep], [sd[j] for j in keep]))[0]
        print(f"| DIALS scaled, tau {tau} | {sh[0]:.0%} | {sh[1]:.0%} | {sh[2]:.0%} | {over_all(pages_of(T))[0]:.2f} |", flush=True)
