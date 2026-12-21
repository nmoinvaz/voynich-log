"""T422a: is B's last-glyph echo (T418e) a glance at the word straight above, or the line above's mix of closers, or near-repeats?
Scribe's process: a scribe whose eye rests on the word straight above as the pen finishes a word repeats its closing glyph. Two other
habits give the same T418e excess without any glance: (1) neighbouring lines share a mix of closers (a run of -dy lines, a change of
spelling habit between lines), so the word above matches no better than its neighbours in the same line; (2) the word is a near-copy of
the word above (T371: one-edit echo O/E 1.25), which shares its closer as part of the word. T418e kept pairs with different words and
first glyphs but not one-edit pairs (with different first glyphs, the rest of the word is then the same), and its references (two lines
up, another line) cannot see (1).
Falsifier: with one-edit pairs removed, the last glyph of the word straight above (d = 0) matches no better than the last glyph of the
words two and three places to its left or right in the same upper line (d = +-2, +-3).
Pairs as T418e: adjacent no-gap lines of one paragraph; lower word not first or last in its line; upper word covering the lower word's
last glyph (glyph-unit offsets), and the upper words d places from it, all not first or last in their line. Kept (primary filter F1):
different words, different first glyphs, and not one edit apart. Match: same last glyph. Null as T418e/T357: lower words permuted
within (page, fifth of the line, parity class); the same permutation serves every d; filter reapplied. O/E_d = observed rate over the
null mean. Peak = O/E_0 minus the mean of O/E at d = -3, -2, +2, +3; z_peak = peak over the null SD of the peak (same permutations).
Held-out structure: B's quires split into two halves (alternate quires in folio order); each half's peak with its own null.
Controls (each layout, ZL lines, mid words shuffled within page so no line or column structure is left; 10 runs, 100 permutations):
  negative: no plant; a run reads positive if peak >= .025 and z_peak >= 3; at most 1 of 10;
  glance plant: a lower word is replaced, with probability q, by a word of its page of the same length whose last glyph is that of the
  word above (different first glyph, not one edit apart); q set from the shuffled text so the expected added O/E_0 is .05 (B's lead
  1.055 / 1.045); positive in at least 8 of 10;
  line-mix plant (competing mechanism): the same replacement, but matching the last glyph of a random middle word of the line above;
  q set so the expected added O/E_0 is also .05; positive in at most 1 of 10.
Rule, fixed before running, per layout. Control-failed if a control fails in that layout (A is expected to lack power; then A is not
scored). Supported (a glance at the word above sets its closer) if in ZL and IT2a peak >= .025 and z_peak >= 3, and both quire halves
have peak > 0 in both transcriptions; refuted (the T418e excess is the line's closer mix or near-repeats, not a glance) if z_peak < 2
in both transcriptions; else undecided.
Descriptive: O/E_0 with the T418e filter (one-edit pairs kept) for continuity; O/E at each d; the same-first-glyph stratum (different
words, not one edit apart; T418e left it out, so it is held out): its O/E_0 and peak; and whether a first-glyph match goes with a
last-glyph match (log odds ratio of the 2x2 at d = 0 among different, non-near words, observed minus null mean).
Usage: t422a_close_echo_peak.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from anomaly_map import headers, one_off  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402
from t357_null_audit import ok, same_para  # noqa: E402

DS, REF = (-3, -2, 0, 2, 3), (-3, -2, 2, 3)
NPERM, NPERM_CTL, NRUN, TARGET, SEED = 400, 100, 10, .05, 4221
F0, F1, F2, LAST, FIRST = 1, 2, 4, 8, 16  # bit flags of a (upper, lower) pair


def code(u, w):
    c = 0
    if u != w and u[0] != w[0]: c |= F0
    if u != w and not one_off(u, w): c |= F1 if u[0] != w[0] else F2
    if u[-1] == w[-1]: c |= LAST
    if u[0] == w[0]: c |= FIRST
    return c


def build(L, half=None):
    """Lower tokens (stratum, word, half) and, per token, the upper word at each d (or None)."""
    toks, ups = [], []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not (same_para(L, i - 1, i) and ok(a) and ok(b)): continue
        oa, _ = offsets(a[2]); ob, nb = offsets(b[2])
        for k in range(1, len(b[2]) - 1):
            at = ob[k] + len(b[2][k]) - 1; c = cover(a[2], oa, at)
            row = {d: tuple(a[2][c + d]) if 0 < c + d < len(a[2]) - 1 else None for d in DS}
            if row[0] is None: continue
            toks.append(((b[1], min(4, 5 * at // max(nb, 1)), i % 2), tuple(b[2][k]), half(b[1]) if half else 0)); ups.append(row)
    return toks, ups


def prep(toks, ups):
    st = collections.defaultdict(list)
    for t, (s, _, _) in enumerate(toks): st[s].append(t)
    slot = {}
    for s, idx in st.items():
        for j, t in enumerate(idx): slot[t] = (s, j)
    # codes[t][d] = list over the stratum's tokens j of code(upper of t at d, word of token j)
    codes = []
    for t, row in enumerate(ups):
        s, _ = slot[t]; idx = st[s]
        codes.append({d: [code(u, toks[j][1]) for j in idx] for d, u in row.items() if u is not None})
    return st, slot, codes


def tally(toks, slot, codes, perm):
    """Counts per (half, d): [F1 kept, F1 match, F0 kept, F0 match, F2 kept, F2 match]; joint 2x2 at d=0 for F1|F2 pairs."""
    T = collections.defaultdict(lambda: [0] * 6); J = collections.defaultdict(lambda: [0, 0, 0, 0])
    for t, cd in enumerate(codes):
        s, j = slot[t]; jj = perm[s][j] if perm else j; h = toks[t][2]
        for d, v in cd.items():
            c = v[jj]; row = T[(h, d)]
            if c & F1:
                row[0] += 1; row[1] += bool(c & LAST)
            elif c & F2:
                row[4] += 1; row[5] += bool(c & LAST)
            if c & F0:
                row[2] += 1; row[3] += bool(c & LAST)
            if d == 0 and c & (F1 | F2): J[h][2 * bool(c & FIRST) + bool(c & LAST)] += 1
    return T, J


def merge(T, J, halves):
    out, jo = collections.defaultdict(lambda: [0] * 6), [0, 0, 0, 0]
    for (h, d), v in T.items():
        if h in halves:
            for k in range(6): out[d][k] += v[k]
    for h, v in J.items():
        if h in halves:
            for k in range(4): jo[k] += v[k]
    return out, jo


def rate(v, k): return v[2 * k + 1] / v[2 * k] if v[2 * k] else float("nan")
def lor(j): return math.log((j[3] + .5) * (j[0] + .5) / ((j[2] + .5) * (j[1] + .5)))


def run(toks, ups, r, nperm, halfsets):
    st, slot, codes = prep(toks, ups)
    obs = {hs: merge(*tally(toks, slot, codes, None), hs) for hs in halfsets}
    nulls = {hs: [] for hs in halfsets}
    for _ in range(nperm):
        perm = {}
        for s, idx in st.items():
            p = list(range(len(idx))); r.shuffle(p); perm[s] = p
        T, J = tally(toks, slot, codes, perm)
        for hs in halfsets: nulls[hs].append(merge(T, J, hs))
    out = {}
    for hs in halfsets:
        O, Jo = obs[hs]; N = nulls[hs]; res = {}
        for k, nm in ((0, "F1"), (1, "F0"), (2, "F2")):
            mean = {d: statistics.mean(rate(x[0][d], k) for x in N) for d in DS}
            oe = {d: rate(O[d], k) / mean[d] for d in DS}
            pk = lambda q: q[0] - statistics.mean(q[d] for d in REF)
            npk = [pk({d: rate(x[0][d], k) / mean[d] for d in DS}) for x in N]; n0 = [rate(x[0][0], k) / mean[0] for x in N]
            res[nm] = dict(n=O[0][2 * k], oe=oe, peak=pk(oe), zpk=pk(oe) / (statistics.pstdev(npk) or 1e-9),
                           z0=(oe[0] - 1) / (statistics.pstdev(n0) or 1e-9))
        nl = [lor(x[1]) for x in N]; res["joint"] = (lor(Jo) - statistics.mean(nl), (lor(Jo) - statistics.mean(nl)) / (statistics.pstdev(nl) or 1e-9), Jo)
        out[hs] = res
    return out


def shuffle_mid(L, r):
    pools = collections.defaultdict(list)
    for l in L: pools[l[1]] += l[2][1:-1]
    for v in pools.values(): r.shuffle(v)
    it = {p: iter(v) for p, v in pools.items()}; out = []
    for lg, pg, ws, gaps, s, e in L:
        out.append((lg, pg, ws[:1] + [next(it[pg]) for _ in ws[1:-1]] + ws[-1:] if len(ws) > 2 else ws, gaps, s, e))
    return out


def plant(L, r, q, mode):
    """mode 'glance': copy the closer of the upper word covering the lower word's last glyph; 'mix': of a random middle upper word."""
    pool = collections.defaultdict(list)
    for l in L:
        for w in l[2][1:-1]: pool[(l[1], len(w), w[-1])].append(tuple(w))
    L = [list(l) for l in L]
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not (same_para(L, i - 1, i) and ok(a) and ok(b)) or len(a[2]) < 3: continue
        oa, _ = offsets(a[2]); ob, _ = offsets(b[2]); ws = [tuple(w) for w in b[2]]
        for k in range(1, len(ws) - 1):
            if r.random() >= q: continue
            at = ob[k] + len(ws[k]) - 1; c = cover(a[2], oa, at)
            u = tuple(a[2][c]) if mode == "glance" else tuple(a[2][r.randrange(1, len(a[2]) - 1)])
            if mode == "glance" and not 0 < c < len(a[2]) - 1: continue
            cand = [w for w in pool[(b[1], len(ws[k]), u[-1])] if w != u and w[0] != u[0] and not one_off(u, w)]
            if cand: ws[k] = r.choice(cand)
        L[i][2] = [list(w) for w in ws]
    return [tuple(l) for l in L]


def rates_q(L):
    """Shuffled-text base rate p0 of a d = 0 F1 match and the mean count m of middle words in an upper line."""
    toks, ups = build(L); kept = match = 0
    for (s, w, h), row in zip(toks, ups):
        c = code(row[0], w)
        if c & F1: kept += 1; match += bool(c & LAST)
    mids = [len(L[i - 1][2]) - 2 for i in range(1, len(L)) if same_para(L, i - 1, i) and ok(L[i - 1]) and ok(L[i])]
    return match / kept, statistics.mean(mids)


def positive(x): return x["F1"]["peak"] >= .025 and x["F1"]["zpk"] >= 3


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    HD = headers(repo); ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = lines(repo / "voynich_20261028/data/IT2a-n.txt")
    md = ["## T422a: B's last-glyph echo: a glance at the word above, the line's closer mix, or near-repeats?\n",
          "Pairs: lower word (not first or last) and the upper word covering its last glyph (d = 0) or d places from it, upper words not first "
          "or last. F1: different words and first glyphs, not one edit apart. Null: lower words permuted within (page, fifth of line, parity "
          "class). Peak = O/E at d = 0 minus the mean O/E at d = -3, -2, +2, +3.\n", "### Controls (ZL lines, middle words shuffled within page)\n",
          "| Layout | Control | q | O/E_0 - 1 (mean) | Peak (mean) | Positive runs | Bar |", "|---|---|---:|---:|---:|---:|---|"]
    ctl = {}
    for lg in "AB":
        LL = [l for l in ZL if l[0] == lg]; sh0 = shuffle_mid(LL, random.Random(SEED)); p0, m = rates_q(sh0)
        qv, qr = TARGET * p0 / (1 - p0), TARGET * m * p0 / (1 - p0); okc = True
        for name, mode, q, bar in (("negative", None, 0, "at most 1"), ("glance plant", "glance", qv, "at least 8"), ("line-mix plant", "mix", qr, "at most 1")):
            pos, add, pk = 0, [], []
            for k in range(NRUN):
                rr = random.Random(SEED + 97 * k + len(name)); X = shuffle_mid(LL, rr)
                if mode: X = plant(X, rr, q, mode)
                res = run(*build(X), rr, NPERM_CTL, [(0,)])[(0,)]; pos += positive(res); pk.append(res["F1"]["peak"])
                add.append(res["F1"]["oe"][0] - 1)
                print(lg, name, k, f"{res['F1']['oe'][0]:.3f} {res['F1']['peak']:+.3f} z {res['F1']['zpk']:.1f}", file=sys.stderr, flush=True)
            good = pos <= 1 if bar == "at most 1" else pos >= 8; okc &= good
            md.append(f"| {lg} | {name} | {q:.4f} | {statistics.mean(add):+.3f} | {statistics.mean(pk):+.3f} | {pos}/10 | {bar} |")
        ctl[lg] = okc
    md += ["", "Controls: " + ", ".join(f"{lg} {'pass' if ctl[lg] else 'FAIL'}" for lg in "AB") + f" (shuffled p0 and m set q; target +{TARGET}).\n",
           "### Voynich\n",
           "| Text | Layout | Pairs | Set | n (F1, d=0) | O/E d=-3 | d=-2 | d=0 | d=+2 | d=+3 | Peak | z peak | O/E_0 T418e filter (z) | Same-first stratum: n, O/E_0, peak (z) | First-last joint: dLOR (z) |",
           "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|"]
    qs = {}
    for lg in "AB":
        first = {}
        for l in ZL:
            if l[0] == lg:
                q = HD.get(l[1], {}).get("Q", "?"); first[q] = min(first.get(q, 999), int(re.match(r"f(\d+)", l[1])[1]))
        qs[lg] = {q: i % 2 + 1 for i, q in enumerate(sorted(first, key=first.get))}
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            LL = [l for l in L if l[0] == lg]; half = lambda pg, lg=lg: qs[lg].get(HD.get(pg, {}).get("Q", "?"), 1)
            out = run(*build(LL, half), r, NPERM, [(1, 2), (1,), (2,)])
            for hs, lab in (((1, 2), "all"), ((1,), "quire half 1"), ((2,), "quire half 2")):
                x = out[hs]; f1, f0, f2, j = x["F1"], x["F0"], x["F2"], x["joint"]; res[(name, lg, hs)] = f1
                md.append(f"| Voynich {name} | {lg} | {f1['n']} | {lab} | {f1['n']} | " + " | ".join(f"{f1['oe'][d]:.3f}" for d in DS) +
                          f" | {f1['peak']:+.3f} | {f1['zpk']:.1f} | {f0['oe'][0]:.3f} ({f0['z0']:.1f}) | {f2['n']}, {f2['oe'][0]:.3f}, {f2['peak']:+.3f} ({f2['zpk']:.1f}) | "
                          f"{j[0]:+.3f} ({j[1]:.1f}) |")
                print(md[-1], file=sys.stderr, flush=True)
    md += ["", "Quire halves: " + "; ".join(f"{lg}: " + ", ".join(f"{q}={h}" for q, h in qs[lg].items()) for lg in "AB") + ".\n"]
    for lg in "AB":
        a, b = res[("ZL", lg, (1, 2))], res[("IT2a", lg, (1, 2))]
        hv = all(res[(n, lg, (h,))]["peak"] > 0 for n in ("ZL", "IT2a") for h in (1, 2))
        sup = all(x["peak"] >= .025 and x["zpk"] >= 3 for x in (a, b)) and hv; ref = all(x["zpk"] < 2 for x in (a, b))
        v = ("control-failed (not scored)" if not ctl[lg] else "supported (a glance at the word above sets its closer)" if sup else
             "refuted (no echo beyond the upper line's closer mix and near-repeats)" if ref else "undecided")
        md.append(f"- {lg}: peak ZL {a['peak']:+.3f} (z {a['zpk']:.1f}), IT2a {b['peak']:+.3f} (z {b['zpk']:.1f}); quire halves all > 0: {hv}: {v}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
