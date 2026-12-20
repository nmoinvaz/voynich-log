"""T274: decompose B page style by grouping (quire, hand, section, quire x section, runs of 4 pages).
Usage: t274_decompose.py REPO BIBLES WORK DL"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup, generate as gen250  # noqa: E402
from t253_pages import features, disp, permute  # noqa: E402
from t254_page_offset import HABITS  # noqa: E402
from t272_memory import generate as genmem  # noqa: E402

def style(pages, groups, reps=30, seed=1):
    F = features([w for p in pages for w in p]); rnd = random.Random(seed); nl = [permute(pages, groups, rnd) for _ in range(reps)]
    return statistics.median(disp(pages, groups, f) / (sum(disp(q, groups, f) for q in nl) / reps) for f in F.values())

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, L = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), "B"; rd = Path(sys.argv[3]).parent / "results"
    V = structure(L); sk = skeleton(V); ratio = edge_ratio(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; Bt, Gm, S = cfg["beta"], cfg["gamma"], cfg["sigma"]; hab = HABITS[L]
    ids, last = [], None
    for lang, pg, *_ in zl_lines(repo):
        if lang == L and pg != last: ids.append(pg); last = pg
    H = headers(repo); toks = setup(N, V, "German", bib, dl, L)
    T0, _ = gen250(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
    texts = (("Voynich B", V), ("T250 model", gen250(N, toks, sk, sc, ratio, Bt, Gm, S, 7, **hab)[0]),
             ("Spelling memory M 40 kappa 300 (T273)", genmem(N, toks, sk, sc, ratio, Bt, Gm, S, 7, M=40, kappa=300, **hab)[0]))
    print("## T274: where B's page style comes from (median overdispersion with words permuted within each grouping)\n")
    print("| Text | All B pages | Within quire | Within hand | Within section | Within quire x section | Within runs of 4 pages |\n|---|---:|---:|---:|---:|---:|---:|")
    for name, T in texts:
        P = [(i, [w for para in pg for ln in para for w in ln]) for i, pg in enumerate(T)]; P = [(i, p) for i, p in P if len(p) >= 30]
        pages = [p for _, p in P]; h = [H.get(ids[i], {}) for i, _ in P]
        grp = {"all": ["x"] * len(P), "quire": [x.get("Q", "?") for x in h], "hand": [x.get("H", "?") for x in h], "section": [x.get("I", "?") for x in h],
               "qs": [x.get("Q", "?") + x.get("I", "?") for x in h], "run4": [k // 4 for k in range(len(P))]}
        vals = {k: style(pages, g) for k, g in grp.items()}
        print(f"| {name} | {vals['all']:.2f} | {vals['quire']:.2f} | {vals['hand']:.2f} | {vals['section']:.2f} | {vals['qs']:.2f} | {vals['run4']:.2f} |", flush=True)
