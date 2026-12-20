"""T303: partner-leaf excess (T301) and nesting slope (T300) for the scribe under three writing orders, seeds 21-25, for the sheet map figure.
Usage: t303_sheet_map.py REPO BIBLES WORK DL"""
import random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t282_sheets import load, sheets, fill, MINW  # noqa: E402
from t292_singulion import analyse  # noqa: E402
from t295_common import Scribe  # noqa: E402
from t300_nest2 import layout, strata, slope, groups_for  # noqa: E402
from t301_partner_d2 import D2  # noqa: E402

SEEDS = (21, 22, 23, 24, 25)
ORDERS = ("nesting order", "binding order", "sheets as units, shuffled")

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    words, info, order, pos = load(repo); langs = {k: info[k].get("L", "?") for k in words}; sh = sheets(words, info, pos, langs)
    lay = layout(words, info, order); st = strata(lay)
    keep = [k for k in order if len(words[k]) >= MINW and langs[k] in "AB"]; sizes = {k: len(words[k]) for k in keep}
    need = {L: sum(sizes[k] for k in keep if langs[k] == L) for L in "AB"}
    def j_of(k): return 2 * lay[k][3] + (k[1] == "v")
    def writing(kind, seed):
        if kind == "binding order": return list(keep)
        if kind == "nesting order": key = lambda k: (pos[k][0], 0, pos[k][1]) if k not in lay else (pos[k][0], lay[k][2], j_of(k))
        else:
            rnd = random.Random(seed); rk = {}
            for q in sorted({v[0] for v in lay.values()}):
                ss = sorted({v[2] for v in lay.values() if v[0] == q}); rnd.shuffle(ss); rk.update({(q, s): i + 1 for i, s in enumerate(ss)})
            key = lambda k: (pos[k][0], 0, pos[k][1]) if k not in lay else (pos[k][0], rk[(lay[k][0], lay[k][2])], j_of(k))
        return sorted(keep, key=key)
    def stats(W):
        rows = analyse(W, langs, pos, sh, D2({L: [W[k] for k in keep if langs[k] == L] for L in "AB"}))
        g, _ = groups_for(W, lay, st); return statistics.mean(r["x"] for r in rows), slope(list(g.values()))
    sc = Scribe(repo)
    print("| Text | Writing order | Seed | Partner-leaf excess (d2 x 1000) | Nesting slope (d2 x 1000 per sheet) |\n|---|---|---:|---:|---:|")
    x, y = stats(words); print(f"| Voynich | unknown | - | {x:+.2f} | {y:+.3f} |", flush=True)
    for seed in SEEDS:
        stream = {}
        for L, off in (("A", 0), ("B", 100)):
            s, n = [], seed + off
            while len(s) < need[L]: s += [tuple(vx.glyphs(w)) for pg in sc.eva(n) for ln in pg for w in ln if w]; n += 1000
            stream[L] = s[:need[L]]
        for kind in ORDERS:
            Wo = writing(kind, seed); W = {}
            for L in "AB": W.update(fill([k for k in Wo if langs[k] == L], sizes, stream[L]))
            x, y = stats(W); print(f"| Scribe | {kind} | {seed} | {x:+.2f} | {y:+.3f} |", flush=True)
