"""T407: is the line a unit of vocabulary? A scribe composing or copying line by line (one entry or step per line) leaves words in the
same line more alike than words equally far apart on either side of a line break. Wrapped prose does not.
Inner words only (first and last word of each line left out). Pairs at reading distance d = 3..6 inside one paragraph: same-line, or
across one line break. Similar = same type or one edit apart. Expected similarity per pair class from a null that shuffles the words
at each position index among the paragraph's lines (keeps position in the line, breaks line membership), 100 draws.
D = log((obs/exp same-line) / (obs/exp across a break)), pooled over d; 95% CI from 500 paragraph bootstraps.
Controls: Latin Bible poured into the Voynich's lines (CI includes 0 or |D| < .05); the same with 15% of inner words replaced by a copy
of another inner word of the same line at least two words away (lower CI > .10).
Rule, fixed before running. Voynich A+B: lines are vocabulary units if D >= .10 with lower CI > 0 in ZL and IT2a; not if the CI
includes 0 in both; else undecided. Control-failed if a control fails. A and B rows are exploratory.
Usage: t407_line_unit.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NNULL, NBOOT, SEED, DS, PLANT = 100, 500, 407, range(3, 7), .15


def near(a, b):
    if a == b: return True
    if abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    s, t = (a, b) if len(a) < len(b) else (b, a)
    return any(t[:i] + t[i + 1:] == s for i in range(len(t)))


def paras(L):
    out, cur = [], []
    for lg, pg, ws, gaps, st, en in L:
        if st and cur: out.append(cur); cur = []
        cur.append([tuple(w) for w in ws])
        if en: out.append(cur); cur = []
    if cur: out.append(cur)
    return [p for p in out if len(p) >= 2]


def counts(p, cache):
    """(same-line similar, same-line pairs, across similar, across pairs) at d in DS; positions run over all words, pairs use inner words."""
    flat = [(li, k, w) for li, ln in enumerate(p) for k, w in enumerate(ln)]; out = [0, 0, 0, 0]
    for i, (li, k, w) in enumerate(flat):
        if k == 0 or k == len(p[li]) - 1: continue
        for d in DS:
            if i + d >= len(flat): break
            lj, kj, v = flat[i + d]
            if kj == 0 or kj == len(p[lj]) - 1 or lj - li > 1: continue
            key = (w, v) if w <= v else (v, w)
            if key not in cache: cache[key] = near(w, v)
            j = 0 if lj == li else 2; out[j] += cache[key]; out[j + 1] += 1
    return out


def shuffled(p, r):
    q = [list(ln) for ln in p]; byk = collections.defaultdict(list)
    for li, ln in enumerate(p):
        for k in range(1, len(ln) - 1): byk[k].append(li)
    for k, lis in byk.items():
        ws = [p[li][k] for li in lis]; r.shuffle(ws)
        for li, w in zip(lis, ws): q[li][k] = w
    return q


def test(L, r):
    P = paras(L); cache = {}; rows = []
    for p in P:
        o = counts(p, cache); e = [0.] * 4
        for _ in range(NNULL):
            c = counts(shuffled(p, r), cache); e = [a + b / NNULL for a, b in zip(e, c)]
        rows.append((o[0], e[0], o[2], e[2]))
    def D(rs):
        os, es, oc, ec = (sum(x[i] for x in rs) for i in range(4))
        return math.log((os / es) / (oc / ec)) if min(os, es, oc, ec) > 0 else float("nan")
    d = D(rows); bs = sorted(D([r.choice(rows) for _ in rows]) for _ in range(NBOOT))
    os, es, oc, ec = (sum(x[i] for x in rows) for i in range(4))
    return len(P), os / es, oc / ec, d, bs[int(.025 * NBOOT)], bs[int(.975 * NBOOT) - 1]


def plant(L, r):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]; new = list(ws)
        for k in range(1, len(ws) - 1):
            far = [j for j in range(1, len(ws) - 1) if abs(j - k) >= 2]
            if far and r.random() < PLANT: new[k] = ws[r.choice(far)]
        out.append((lg, pg, new, gaps, st, en))
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); lat = pour(ZL, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    texts = [("Latin in the Voynich's lines", lat), ("Latin, same-line copies planted", plant(lat, random.Random(SEED)))]
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = ZL if k == "ZL" else lines(repo / f"voynich_20261028/data/{f}.txt")
        texts += [(f"Voynich {k} A+B", L), (f"Voynich {k} A", [l for l in L if l[0] == "A"]), (f"Voynich {k} B", [l for l in L if l[0] == "B"])]
    md = ["## T407: is the line a unit of vocabulary?\n", "Inner words; pairs at reading distance 3-6, same line vs across one break; similar = same "
          f"type or one edit. Expected from shuffling words at each position index among the paragraph's lines ({NNULL} draws).\n",
          "| Text | Paragraphs | Same line obs/exp | Across a break obs/exp | D | 95% CI |", "|---|---:|---:|---:|---:|---|"]
    res = {}
    for name, L in texts:
        n, s, c, d, lo, hi = test(L, r); res[name] = (d, lo, hi); print(name, f"{d:+.3f}", file=sys.stderr, flush=True)
        md.append(f"| {name} | {n} | {s:.3f} | {c:.3f} | {d:+.3f} | {lo:+.3f} to {hi:+.3f} |")
    d0, lo0, hi0 = res["Latin in the Voynich's lines"]; d1, lo1, _ = res["Latin, same-line copies planted"]
    ok = (lo0 <= 0 <= hi0 or abs(d0) < .05) and lo1 > .10
    v = [res["Voynich ZL A+B"], res["Voynich IT A+B"]]
    verdict = ("control-failed" if not ok else "lines are vocabulary units" if all(d >= .10 and lo > 0 for d, lo, _ in v) else
               "not vocabulary units" if all(lo <= 0 <= hi for _, lo, hi in v) else "undecided")
    md += ["", f"Controls: {'pass' if ok else 'FAIL'}. Verdict: {verdict}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
