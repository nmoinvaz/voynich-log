"""T973: time one generation and one sep() of T335, layout A. No result values are printed.
Usage: t973_time.py REPO BIBLES WORK DL LAYOUT"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
t0 = time.time()
import t335_left_to_right as D  # noqa: E402

D.mx.setup(sys.argv[1], sys.argv[4])
repo, bib, dl, Lg = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5]
V = D.structure(Lg); sk = D.skeleton(V); ratio = D.edge_ratio(V); M = D.C.margin_ratio(V); TB = D.Tables(V)
N = D.Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
allf = D.collections.Counter(w[0] for pg in V for para in pg for ln in para for w in ln)
Pg = {g: v / sum(allf.values()) for g, v in allf.items()}
tv, dv = D.traits(V), D.dist(V); toks = D.L250.setup(N, V, "German", bib, dl, Lg)
by_g, spell, dec = D.glyph_tables(TB, toks); t1 = time.time()
T, _ = D.generate(TB, by_g, spell, Pg, toks, sk, ratio, M, 1, 1, 3, 7); t2 = time.time()
D.L250.score(T, tv, dv); pa = D.C.as_paras(T); D.C.profile(pa, 3); D.sep(pa, 7); t3 = time.time()
print(f"setup {t1 - t0:.1f}s, one generation {t2 - t1:.1f}s, one scoring with sep {t3 - t2:.1f}s")
