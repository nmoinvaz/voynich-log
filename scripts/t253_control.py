"""T253 control (exploratory): same overdispersion measure on Pliny, Timm and the model at Voynich page sizes.
Usage: t253_control.py REPO BIBLES WORK DL"""
import json, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t177_183 import voy_pages  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t241_contest import plain_words, Codebook, units, generate  # noqa: E402
from t253_pages import features, disp, permute, cut  # noqa: E402

def over(pages, reps=20):
    F = features([w for p in pages for w in p]); g = ["x"] * len(pages); rnd = random.Random(1); nl = [permute(pages, g, rnd) for _ in range(reps)]
    o = {k: disp(pages, g, f) / (sum(disp(q, g, f) for q in nl) / reps) for k, f in F.items()}
    top = max(o, key=o.get); return statistics.median(o.values()), top, o[top]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"
    fk = lambda p: (int(re.match(r"f(\d+)", p)[1]), p); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    ws = plain_words("German", bib, dl); half = len(ws) // 2; pl = [tuple(w) for w in pliny(dl, set(range(20, 28)))]; tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    print("| Text | Pages | Median overdispersion | Most variable feature |\n|---|---:|---:|---|")
    for L in "AB":
        by = voy_pages(L); vp = [by[p] for p in sorted(by, key=fk) if len(by[p]) >= 30]; sizes = [len(p) for p in vp]; V = structure(L)
        cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][L]; part = ws[:half] if L == "B" else ws[half:]
        CB = Codebook(V, N, part, 0); toks = units(part, CB.code, random.Random(20261218)); sk = skeleton(V); r = edge_ratio(V)
        T0, _ = generate(N, CB, toks, sk, 1.0, r, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(V))
        mp = [[w for p in pg for l in p for w in l] for pg in generate(N, CB, toks, sk, sc, r, cfg["beta"], cfg["gamma"], cfg["sigma"], 7)[0]]
        for name, pg in ((f"Voynich {L}", vp), (f"Pliny herbal ({L} page sizes)", cut(pl, sizes)), (f"Timm ({L} page sizes)", cut(tm, sizes)),
                         (f"German window hybrid ({L} layout)", mp)):
            pg = [p for p in pg if len(p) >= 30]; m, t, v = over(pg)
            print(f"| {name} | {len(pg)} | {m:.1f} | {t} ({v:.1f}) |", flush=True)
