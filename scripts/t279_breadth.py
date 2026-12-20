"""T279: how broad is page variation? Per-feature page overdispersion across texts.
Usage: t279_breadth.py REPO BIBLES WORK DL"""
import json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, skeleton, words, mean_len  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t250_layout import setup, generate  # noqa: E402
from t253_pages import cut  # noqa: E402
from t254_page_offset import HABITS, flat_pages  # noqa: E402
from t255_e_habit import over_all  # noqa: E402

GROUPS = (("glyph", "glyph "), ("start", "starts with ", "start "), ("end", "ends with ", "ending "), ("word", "word "))

def sizes(T): return [len(p) for p in flat_pages(T)]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results"
    VA, VB = structure("A"), structure("B"); sA, sB = sizes(VA), sizes(VB)
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]; pl = [w.lower() for w in pliny(dl, set(range(20, 28)))]; lb = [w.lower() for w in vx.bible("Latin")]
    N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv"); sk = skeleton(VB); ratio = edge_ratio(VB)
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"]["B"]; toks = setup(N, VB, "German", bib, dl, "B")
    T0, _ = generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1); sc = mean_len([w for pg in T0 for p in pg for l in p for w in l]) / mean_len(words(VB))
    TM = generate(N, toks, sk, sc, ratio, cfg["beta"], cfg["gamma"], cfg["sigma"], 7, **HABITS["B"])[0]
    texts = (("Voynich A", flat_pages(VA)), ("Voynich B", flat_pages(VB)), ("Timm, A page sizes", cut(tm, sA)), ("Timm, B page sizes", cut(tm, sB)),
             ("Pliny 20-27, B page sizes", cut(pl, sB)), ("Latin Bible, B page sizes", cut(lb, sB)), ("T250 model (B)", flat_pages(TM)))
    print("## T279: how broad is page variation (per-feature overdispersion)\n")
    print("| Text | Features | Median | Q1 / Q3 | Share > 2 | Share > 4 | Median glyph / start / end / word | Top 5 |\n|---|---:|---:|---|---:|---:|---|---|")
    for name, pages in texts:
        pages = [p for p in pages if len(p) >= 30]; med, rank, o = over_all(pages); v = sorted(o.values()); q = statistics.quantiles(v, n=4)
        gm = []
        for g, *pre in GROUPS:
            xs = [o[k] for k in o if any(k.startswith(p) for p in pre)]; gm.append(f"{statistics.median(xs):.1f}" if xs else "-")
        print(f"| {name} | {len(v)} | {med:.2f} | {q[0]:.2f} / {q[2]:.2f} | {sum(x > 2 for x in v) / len(v):.0%} | {sum(x > 4 for x in v) / len(v):.0%} | {' / '.join(gm)} | "
              + ", ".join(f"{k} {o[k]:.1f}" for k in rank[:5]) + " |", flush=True)
