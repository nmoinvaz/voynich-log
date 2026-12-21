"""T424a: does castling leave a trace in where vowel-like glyphs sit, and how much castling does the Voynich allow?
Scribe's process: he writes a plaintext word, then for some tokens (by whim, or to disguise them) rewrites it with the consonants
pushed out to the two ends and the vowels gathered in the middle, each class keeping its order; then he may write each letter as one
glyph. A one-glyph-per-letter key changes nothing measured here: Sukhotin's split and every feature are blind to symbol names.
Moves (vowels = a e i o u y after stripping accents):
  half: the first ceil(nc/2) consonants in front, the rest behind (dominus -> dm.oiu.ns; ad -> da; omnia -> m.oia.n).
  edge: leading consonants stay in front, trailing ones behind, each interior consonant goes to the nearer end, ties to the front
        (dominus -> dm.oiu.ns; ad -> ad; omnia -> mn.oia).
A share p of tokens is castled, chosen at random per token. Classes are then re-derived by Sukhotin on each text, as an analyst would.
Measures (T391's, shuffle baselines taken as exact expectations): A* = in-word class crossings over their expectation with each
word's symbols shuffled; B1* = share of words of 4+ symbols with at most one vowel-like run, over its shuffle expectation; and,
descriptive, T391's vowel-like share first / interior / last, 3-runs and template entropy.
Panel: 16 Bible languages (T391's ten plus Portuguese, Romanian, Dutch, English, Croatian, Swedish) and Pliny NH 20-27, first 40,000
words. Held out: Slovak, Slovene, Danish, Norwegian, Lithuanian, Icelandic, Albanian, Basque-NT. Voynich: ZL and IT2a, A and B.
Rule, fixed before running. Natural range R(m) = [min, max] over the 17 panel texts at p = 0.
  Negative control: >= 7 of 8 held-out languages fall inside R on both A* and B1*.
  Positive control: at p = 1, under each move, >= 90% of panel texts fall outside R on the castling side of A* or B1*.
  Control-failed if either fails. Detection threshold p*(m, move): smallest grid p at which >= 90% of panel texts fall outside R(m)
  on the castling side (reported).
  Voynich: for each text L, move and measure m in {A*, B1*}, c_L(m) = the p at which L's castled curve reaches the Voynich's value
  (linear between grid points; 0 if the Voynich lies beyond plain L away from castling; 1 if not reached by p = 1). Allowed rate
  P(cell, move) = max over L of min(c_L(A*), c_L(B1*)). Verdict: "majority castling refuted" if P < .5 in all four cells under both
  moves; "castling not bounded" if P >= .5 in any cell; the allowed rate is stated in either case.
Usage: t424a_castle_placement.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t391_vowel_placement import sukhotin  # noqa: E402

PANEL = ["Latin", "Italian", "German", "French", "Spanish", "Czech", "Polish", "Hungarian", "Finnish", "Turkish",
         "Portuguese", "Romanian", "Dutch", "English", "Croatian", "Swedish"]
HELD = ["Slovak", "Slovene", "Danish", "Norwegian", "Lithuanian", "Icelandic", "Albanian", "Basque-NT"]
FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
GRID = [0, .05, .1, .15, .2, .25, .3, .4, .5, .6, .75, 1]
TRUEV, NW, SEED = set("aeiouy"), 40000, 424
FEATS = ["A*", "B1*", "V first", "V interior", "V last", "3-runs", "template H"]
SIDE = {"A*": -1, "B1*": 1}  # direction castling moves each primary measure


def strip(w):
    return tuple(c for c in unicodedata.normalize("NFD", w.lower()) if "a" <= c <= "z")


def bible(bib, lang):
    return [x for x in (strip(w) for w in bible_u(bib, lang)) if x]


def castle(w, move, V=TRUEV):
    cs = [(i, s) for i, s in enumerate(w) if s not in V]; vs = tuple(s for s in w if s in V)
    if move == "half":
        k = (len(cs) + 1) // 2; return tuple(s for _, s in cs[:k]) + vs + tuple(s for _, s in cs[k:])
    n = len(w); vi = [i for i, s in enumerate(w) if s in V]
    if not vi: return tuple(w)
    fr = [i < vi[0] or (i < vi[-1] and i <= n - 1 - i) for i, _ in cs]
    front = [s for (_, s), x in zip(cs, fr) if x]; back = [s for (_, s), x in zip(cs, fr) if not x]
    return tuple(front) + vs + tuple(back)


def plant(words, p, move, rnd):
    return [castle(w, move) if rnd.random() < p else w for w in words]


def vruns(c):
    return sum(1 for k, x in enumerate(c) if x and (k == 0 or not c[k - 1]))


def features(words, V):
    cross = exp = 0.; b1 = b1e = 0.; nb = 0; f = i = l = ni = n3 = 0; runs = 0; tp = collections.Counter()
    for w in words:
        c = [s in V for s in w]; n = len(c); k = sum(c)
        if n > 1: cross += sum(a != b for a, b in zip(c, c[1:])); exp += 2 * k * (n - k) / n
        if n >= 4:
            nb += 1; b1 += vruns(c) <= 1; b1e += 1 if k == 0 else (n - k + 1) / math.comb(n, k)
        if n >= 3: f += c[0]; l += c[-1]; i += sum(c[1:-1]); ni += n - 2; n3 += 1
        runs += any(c[j] == c[j + 1] == c[j + 2] for j in range(n - 2)); tp["".join("V" if x else "C" for x in c)] += 1
    t = sum(tp.values()); H = -sum(v / t * math.log2(v / t) for v in tp.values())
    return dict(zip(FEATS, [cross / exp, b1 / b1e, f / n3, i / ni, l / n3, runs / len(words), H]))


def agree(words, V):
    n = sum(map(len, words)); return sum((s in V) == (s in TRUEV) for w in words for s in w) / n


def crossing(curve, v, m):
    """p at which the castled curve reaches the Voynich value v for measure m (curve: list of values on GRID)."""
    s = SIDE[m]
    if s * (v - curve[0]) <= 0: return 0.
    for k in range(1, len(GRID)):
        if s * (curve[k] - v) >= 0:
            a, b = curve[k - 1], curve[k]; return GRID[k - 1] + (GRID[k] - GRID[k - 1]) * ((v - a) / (b - a) if b != a else 0)
    return 1.


if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    assert castle(tuple("dominus"), "half") == tuple("dmoiuns") and castle(tuple("ad"), "half") == tuple("da")
    assert castle(tuple("omnia"), "half") == tuple("moian") and castle(tuple("omnia"), "edge") == tuple("mnoia")
    assert castle(tuple("ad"), "edge") == tuple("ad") and castle(tuple("sanctus"), "edge") == tuple("sncauts")
    texts = {lg: bible(bib, lg)[:NW] for lg in PANEL}
    texts["Pliny NH 20-27"] = [tuple(w) for w in pliny(dl, range(20, 28))][:NW]
    held = {lg: bible(bib, lg)[:NW] for lg in HELD}
    curves, suk = {}, {}
    for name, ws in texts.items():
        for move in ("half", "edge"):
            rows = []
            for p in GRID:
                cw = plant(ws, p, move, random.Random(f"{SEED}{name}{move}{p}")); V = sukhotin(cw)
                rows.append(features(cw, V)); suk[(name, move, p)] = (agree(cw, V), "".join(sorted(V)))
            curves[(name, move)] = rows
        print(name, file=sys.stderr, flush=True)
    base = {name: curves[(name, "half")][0] for name in texts}
    R = {m: (min(b[m] for b in base.values()), max(b[m] for b in base.values())) for m in FEATS}
    hf = {lg: features(ws, sukhotin(ws)) for lg, ws in held.items()}
    inside = {lg: all(R[m][0] <= f[m] <= R[m][1] for m in SIDE) for lg, f in hf.items()}
    neg_ok = sum(inside.values()) >= 7

    def outside(m, val): return val > R[m][1] if SIDE.get(m, 1) > 0 else val < R[m][0]
    pos = {move: sum(any(outside(m, curves[(n, move)][-1][m]) for m in SIDE) for n in texts) / len(texts) for move in ("half", "edge")}
    pos_ok = all(v >= .9 for v in pos.values()); ok = neg_ok and pos_ok
    md = ["## T424a: castling and vowel placement\n",
          f"Panel: {len(texts)} texts, {NW:,} words each. Natural range R at p = 0 (Sukhotin re-derived on each text):\n",
          "| Measure | Min | Max |", "|---|---:|---:|"] + [f"| {m} | {R[m][0]:.3f} | {R[m][1]:.3f} |" for m in FEATS]
    md += ["\n### Negative control: held-out languages at p = 0\n", "| Language | A* | B1* | Inside R on both |", "|---|---:|---:|---|"]
    md += [f"| {lg} | {f['A*']:.3f} | {f['B1*']:.3f} | {'yes' if inside[lg] else 'no'} |" for lg, f in hf.items()]
    md.append(f"\nNegative control ({sum(inside.values())}/8 inside, bar 7): {'pass' if neg_ok else 'FAIL'}. Positive control (share of "
              f"panel texts outside R at p = 1 on A* or B1*, bar .90): half {pos['half']:.2f}, edge {pos['edge']:.2f}: "
              f"{'pass' if pos_ok else 'FAIL'}.\n")
    md += ["### Castled curves (median over the panel) and detection thresholds\n",
           "| Move | p | " + " | ".join(FEATS) + " | Sukhotin agreement with true vowels (median) |", "|---|---:|" + "---:|" * (len(FEATS) + 1)]
    for move in ("half", "edge"):
        for k, p in enumerate(GRID):
            med = {m: sorted(curves[(n, move)][k][m] for n in texts)[len(texts) // 2] for m in FEATS}
            ag = sorted(suk[(n, move, p)][0] for n in texts)[len(texts) // 2]
            md.append(f"| {move} | {p:.2f} | " + " | ".join(f"{med[m]:.3f}" for m in FEATS) + f" | {ag:.0%} |")
    md += ["\n| Move | Measure | Detection threshold p* (>= 90% of panel outside R) |", "|---|---|---:|"]
    for move in ("half", "edge"):
        for m in SIDE:
            th = next((p for k, p in enumerate(GRID) if sum(outside(m, curves[(n, move)][k][m]) for n in texts) / len(texts) >= .9), None)
            md.append(f"| {move} | {m} | {th if th is not None else 'not reached'} |")
    md += ["\n### Sukhotin's split under full castling (p = 1)\n", "| Text | Plain | half, p=1 | agreement | edge, p=1 | agreement |",
           "|---|---|---|---:|---|---:|"]
    for n in texts:
        md.append(f"| {n} | {suk[(n, 'half', 0)][1]} | {suk[(n, 'half', 1)][1]} | {suk[(n, 'half', 1)][0]:.0%} | "
                  f"{suk[(n, 'edge', 1)][1]} | {suk[(n, 'edge', 1)][0]:.0%} |")
    vy = {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB": vy[f"{k} {lg}"] = [tuple(w) for l in L if l[0] == lg for w in l[2]]
    md += ["\n### Voynich\n", "| Cell | Vowel-like | " + " | ".join(FEATS) + " |", "|---|---|" + "---:|" * len(FEATS)]
    vf = {}
    for c, ws in vy.items():
        V = sukhotin(ws); vf[c] = features(ws, V)
        md.append(f"| {c} | {' '.join(sorted(V))} | " + " | ".join(f"{vf[c][m]:.3f}" for m in FEATS) + " |")
    md += ["\n### Castling rate each text needs to reach the Voynich (A*, B1*), and the allowed rate\n",
           "| Cell | Move | Allowed rate P | Text giving P | Latin c(A*), c(B1*) | Italian c(A*), c(B1*) | Pliny c(A*), c(B1*) |",
           "|---|---|---:|---|---|---|---|"]
    P = {}
    for c in vy:
        for move in ("half", "edge"):
            cl = {n: {m: crossing([r[m] for r in curves[(n, move)]], vf[c][m], m) for m in SIDE} for n in texts}
            best = max(cl, key=lambda n: min(cl[n].values())); P[(c, move)] = min(cl[best].values())
            md.append(f"| {c} | {move} | {P[(c, move)]:.2f} | {best} | " + " | ".join(
                f"{cl[n]['A*']:.2f}, {cl[n]['B1*']:.2f}" for n in ("Latin", "Italian", "Pliny NH 20-27")) + " |")
    md += ["\n### Per-text crossing points, ZL A, half move (exploratory detail)\n", "| Text | c(A*) | c(B1*) |", "|---|---:|---:|"]
    for n in texts:
        md.append(f"| {n} | " + " | ".join(f"{crossing([r[m] for r in curves[(n, 'half')]], vf['ZL A'][m], m):.2f}" for m in SIDE) + " |")
    if not ok: verdict = "control-failed"
    elif all(v < .5 for v in P.values()): verdict = "majority castling refuted"
    else: verdict = "castling not bounded"
    md.append(f"\nAllowed castling rate, highest over cells and moves: {max(P.values()):.2f}.\n\nVerdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
