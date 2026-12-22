"""T864: exploratory record of conditional glyph entropy h_n (n = 0..6) against context order. No gate, bar or p.
Same estimator as t864_pilot_h.py (leave-one-out interpolated order-n model, k = 1), run on every text.
Usage: t864_curves.py REPO DL OUTDIR STEP [k/n]     STEP: run | merge"""
import csv, math, sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t859_surprisal as T

NMAX, K = 6, 1.0


def stream(ws, tok, space):
    s = []
    for w in ws: s += tok(w) + ([" "] if space else [])
    return s


def hcurve(s):
    N = len(s); V = len(set(s)); cnt = [Counter() for _ in range(NMAX + 1)]; ctxc = [Counter() for _ in range(NMAX + 1)]
    for i in range(N):
        for n in range(NMAX + 1):
            if i < n: continue
            c = tuple(s[i - n:i]); cnt[n][c, s[i]] += 1; ctxc[n][c] += 1
    h = np.zeros(NMAX + 1); m = 0
    for i in range(NMAX, N):
        p = 1.0 / V
        for n in range(NMAX + 1):
            c = tuple(s[i - n:i]); p = (cnt[n][c, s[i]] - 1 + K * p) / (ctxc[n][c] - 1 + K); h[n] -= math.log2(p)
        m += 1
    return h / m


def items(repo, dl):
    out = []
    for cell, (ws, st) in sorted(T.cells(T.load(repo)).items()): out.append(("voynich", cell, "", ws, T.TOK.findall))
    for lang, size, i, ws, st in T.stretch_list(dl):
        if i in (1, 3): out.append(("bible", f"{lang}-{i}", size, ws, list))
    for k, lines in enumerate(T.timm()): out.append(("timm", f"seed{k:02d}", "", [w for l in lines for w in l], T.TOK.findall))
    out.append(("naibbe", "pliny", "", [w for l in T.naibbe(repo) for w in l], T.TOK.findall))
    return out


def cmd_run(repo, dl, out, arg):
    k, n = map(int, arg.split("/")); rows = []
    for j, (kind, name, size, ws, tok) in enumerate(items(repo, dl)):
        if j % n != k: continue
        for space in (True, False):
            s = stream(ws, tok, space); h = hcurve(s)
            rows.append([f"{j:03d}", kind, name, size, "space" if space else "nospace", len(ws), len(s)] + [f"{x:.4f}" for x in h] + [int(np.argmin(h)), f"{h[2] - h[3]:.4f}"])
    with (out / f"curves_part{k}of{n}.csv").open("w", newline="") as f: csv.writer(f).writerows(rows)


def cmd_merge(out):
    rows = sorted(r for p in sorted(out.glob("curves_part*.csv")) for r in csv.reader(open(p)))
    head = ["idx", "kind", "name", "size", "stream", "words", "glyphs"] + [f"h{n}" for n in range(NMAX + 1)] + ["min_order", "h2_minus_h3"]
    with (out / "curves.csv").open("w", newline="") as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
    groups = {}
    for r in rows: groups.setdefault((r[1], r[3], r[4]), []).append(r)
    summ = [["kind", "size", "stream", "texts", "min_order_counts", "h2_minus_h3_min", "h2_minus_h3_median", "h2_minus_h3_max"] + [f"median_h{n}" for n in range(NMAX + 1)]]
    for (kind, size, st), g in sorted(groups.items()):
        d = np.array([float(r[-1]) for r in g]); H = np.array([[float(x) for x in r[7:14]] for r in g]); mo = Counter(int(r[14]) for r in g)
        summ.append([kind, size, st, len(g), " ".join(f"{o}:{c}" for o, c in sorted(mo.items())), f"{d.min():.3f}", f"{np.median(d):.3f}", f"{d.max():.3f}"] + [f"{x:.3f}" for x in np.median(H, 0)])
    with (out / "summary.csv").open("w", newline="") as f: csv.writer(f).writerows(summ)
    for r in summ: print(",".join(map(str, r)))
    for r in rows:
        if r[1] in ("voynich", "naibbe"): print(",".join(r))


if __name__ == "__main__":
    repo, dl, out, step = sys.argv[1:5]; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    if step == "run": cmd_run(repo, dl, out, sys.argv[5])
    else: cmd_merge(out)
