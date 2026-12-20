"""T206-T208: which glyph pairs set first lines apart; page-turn overlap as exact words or one-glyph variants; second-word one-offs as names.
Usage: t206_208.py REPO BIBLES WORK DL"""
import functools, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t156_161 import voy_paras, js  # noqa: E402
from t184_192 import paras_with_page  # noqa: E402
from t201_205 import pf, pairs, latin_books  # noqa: E402

REPS = 1000


def contrib(a, b):
    """Per-pair share of JS(a, b)."""
    na, nb = sum(a.values()), sum(b.values()); out = {}
    for k in set(a) | set(b):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        out[k] = ((p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)) / 2
    return out


def dist(ws, ref):
    bl, out = defaultdict(Counter), Counter()
    for w in ws: bl[len(w)].update(pairs(w))
    for l, n in Counter(len(w) for w in ref).items():
        t = sum(bl[l].values())
        for k, v in bl[l].items(): out[k] += n * (l + 1) * v / t
    return out


def t206():
    """Top-5 share of the first-line JS against random-line nulls; edge-pair share."""
    md = ["## T206: which glyph pairs set first lines apart?\n", "Paragraphs of 3+ lines, p/f words removed, later lines reweighted to the first lines' word lengths "
          f"(as T204). Top-5 share: share of the JS carried by the 5 largest pair terms. Null: a random later line as the first, {REPS} draws.\n",
          "| Language | JS | Top-5 share | Null top-5 median / 95th | Edge-pair share | Null edge median | Verdict |", "|---|---:|---:|---|---:|---:|---|"]
    tops = []; res = {}
    for L in "AB":
        P = [[[w for w in ln if not pf(w)] for ln in p] for p in voy_paras(L) if len(p) >= 3]; rnd = random.Random(206)

        def score(pick):
            F = [w for p, k in zip(P, pick) for w in p[k]]; R = [w for p, k in zip(P, pick) for i, ln in enumerate(p) if i not in (0, k) for w in ln]
            c = contrib(Counter(x for w in F for x in pairs(w)), dist(R, F)); tot = sum(c.values()); s = sorted(c.items(), key=lambda kv: -kv[1])
            return tot, sum(v for _, v in s[:5]) / tot, sum(v for k, v in c.items() if "^" in k or "$" in k) / tot, s, Counter(x for w in F for x in pairs(w)), dist(R, F)
        tot, top5, edge, s, Fc, Rc = score([0] * len(P)); null = [score([rnd.randrange(1, len(p)) for p in P]) for _ in range(REPS)]
        n5 = sorted(x[1] for x in null); ne = statistics.median(x[2] for x in null); med, p95 = n5[REPS // 2], n5[int(.95 * REPS)]
        v = "concentrated" if top5 >= p95 and top5 >= .5 else "spread" if top5 <= med else "undecided"; res[L] = v
        md.append(f"| {L} | {tot:.4f} | {top5:.2f} | {med:.2f} / {p95:.2f} | {edge:.2f} | {ne:.2f} | {v} |")
        nf, nr = sum(Fc.values()), sum(Rc.values())
        tops.append(f"- {L} top 10 pairs (share of JS; first-line rate vs later): " + ", ".join(
            f"`{''.join(k)}` {v / tot:.0%} ({Fc[k] / nf:.3f} vs {Rc[k] / nr:.3f})" for k, v in s[:10]))
    md += [""] + tops + ["", "- Rule, fixed before the run: concentrated if the top-5 share is >= 0.5 and at or above the null's 95th percentile; spread if at or "
                         "below the null median; else undecided. Edge-pair share is reported, not scored.",
                         f"- Verdict: A {res['A']}, B {res['B']}\n"]
    return "\n".join(md)


@functools.lru_cache(maxsize=None)
def one_edit(a, b):
    if a == b or abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(s == l[:i] + l[i + 1:] for i in range(len(l)))


def overlap(a, b):
    """Exact shared types, and types of b one edit from a type of a without an exact match."""
    ta, tb = set(a), set(b); ex = len(ta & tb); bl = defaultdict(set)
    for w in ta: bl[len(w)].add(w)
    var = sum(1 for w in tb - ta if any(one_edit(w, x) for d in (-1, 0, 1) for x in bl[len(w) + d]))
    return ex, var


def turns(pages, order, strat, rnd):
    pos = {p: i for i, p in enumerate(order)}; first = {p: v[0] for p, v in pages.items() if v}; last = {p: v[-1] for p, v in pages.items() if v}
    by = defaultdict(list)
    for p in pages: by[strat(p)].append(p)
    T = []
    for a, b in zip(order, order[1:]):
        if a in last and b in first and sum(1 for x in by[strat(a)] for y in by[strat(b)] if x != y and abs(pos[x] - pos[y]) > 1) >= 3: T.append((a, b))
    real = [overlap(last[a], first[b]) for a, b in T]; null = []
    for _ in range(200):
        s = [0, 0]
        for a, b in T:
            while True:
                x, y = rnd.choice(by[strat(a)]), rnd.choice(by[strat(b)])
                if x != y and abs(pos[x] - pos[y]) > 1: break
            e, v = overlap(last[x], first[y]); s[0] += e; s[1] += v
        null.append(s)
    re_, rv = sum(x[0] for x in real), sum(x[1] for x in real)
    z = lambda o, ns: (o - statistics.mean(ns)) / (statistics.pstdev(ns) or 1e-9)
    ne, nv = [x[0] for x in null], [x[1] for x in null]
    return len(T), re_, statistics.mean(ne), z(re_, ne), rv, statistics.mean(nv), z(rv, nv)


def t207(H, bib):
    rnd = random.Random(207); cases = []
    lp, lo = latin_books(bib); cases.append(("Latin Bible pages (topical control)", {p: [list(c.elements()) for c in v] for p, v in lp.items()}, lo, lambda p: p[0], "topical"))
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]; tp = {i: [tm[i * 200 + j * 40:i * 200 + (j + 1) * 40] for j in range(5)] for i in range(len(tm) // 200)}
    cases.append(("Timm generator pages (copying control)", tp, sorted(tp), lambda p: 0, "copying"))
    for L in "AB":
        pg = defaultdict(list)
        for p, para in paras_with_page(L):
            ws = [w for ln in para for w in ln]
            if len(ws) >= 20: pg[p].append(ws)
        cases.append((f"Voynich {L}", dict(pg), list(H), lambda p: (H[p].get("I"), H[p].get("H")), None))
    md = ["## T207: page-turn overlap, exact words or one-glyph variants?\n",
          "Last paragraph of a page vs the first of the next (both >= 20 words) against non-adjacent pairs of the same stratum (200 draws; Voynich: "
          "same section and hand). Exact: shared types. Variant: types of the second one edit from a type of the first, with no exact match. "
          "Excess = observed / null mean - 1.\n",
          "| Text | Turns | Exact obs / null | Exact excess | z | Variant obs / null | Variant excess | z | Reading |", "|---|---:|---|---:|---:|---|---:|---:|---|"]
    reads = {}
    for name, pages, order, strat, want in cases:
        n, e, me, ze, v, mv, zv = turns(pages, order, strat, rnd); xe, xv = e / me - 1, v / mv - 1
        rd = ("copying" if zv >= 3 and xv >= xe else "topical" if ze >= 3 and xv < xe / 2 else "unclear"); reads[name] = (rd, want)
        md.append(f"| {name} | {n} | {e} / {me:.1f} | {xe:+.2f} | {ze:.1f} | {v} / {mv:.1f} | {xv:+.2f} | {zv:.1f} | {rd} |")
    ok = all(r == w for r, w in reads.values() if w)
    md += ["", "- Rule, fixed before the run: copying if the variant excess has z >= 3 and is at least the exact excess; topical if the exact excess has "
           "z >= 3 and the variant excess is under half of it; else unclear. Controls must read as labeled, else control-failed.",
           f"- Controls: {'pass' if ok else 'FAIL'}. Verdict: " + ("control-failed" if not ok else
           ", ".join(f"{k.split()[-1]} {reads[k][0]}" for k in reads if k.startswith("Voynich"))) + "\n"]
    return "\n".join(md)


def t208():
    P = voy_paras("B"); cc = Counter(w for p in P for ln in p for w in ln)
    sec = [p[0][1] for p in P if len(p[0]) > 2 and not pf(p[0][1]) and cc[p[0][1]] == 1]
    rest = [w for p in P for w in p[0][2:-1] if not pf(w) and cc[w] == 1]
    end = lambda w: w[-2:]

    def rate(ws):
        c = Counter(end(w) for w in ws); n = len(ws); return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
    rnd = random.Random(208); bl = defaultdict(list)
    for w in sec: bl[len(w)].append(w)
    rl = defaultdict(list)
    for w in rest: rl[len(w)].append(w)

    def matched(r):
        return [r.choice(rl[len(w)]) for w in sec if rl[len(w)]]
    real = rate(sec); null = [rate(matched(rnd)) for _ in range(REPS)]; p = (1 + sum(v >= real for v in null)) / (REPS + 1); m = statistics.mean(null)
    planted = list(sec)
    for i in rnd.sample(range(len(planted)), len(planted) * 3 // 10): planted[i] = planted[i][:-2] + ("e", "dy") if len(planted[i]) > 2 else planted[i]
    pr = rate(planted); pp = (1 + sum(v >= pr for v in null)) / (REPS + 1)
    v = "control-failed" if pp >= .01 else "supported" if real >= 1.2 * m and p < .01 else "refuted" if p >= .05 else "undecided"
    return "\n".join(["## T208: are B second-word one-offs name-like (shared endings)?\n",
                      f"Voynich B paragraph second words (first line, position 2) seen once in B, no p/f: {len(sec)}. Reference: one-offs at first-line "
                      f"positions 3+ (not last), drawn to the same lengths, {REPS} draws. Statistic: chance that two words share their last two glyphs.\n",
                      "| Set | n | Same-ending rate | Reference mean | p |", "|---|---:|---:|---:|---:|",
                      f"| Second-word one-offs | {len(sec)} | {real:.4f} | {m:.4f} | {p:.3f} |",
                      f"| Planted: 30% given the ending -edy | {len(sec)} | {pr:.4f} | {m:.4f} | {pp:.3f} |", "",
                      "- Rule, fixed before the run: control passes if the planted set reaches p < 0.01; supported if the rate is >= 1.2x the reference "
                      "mean with p < 0.01; refuted if p >= 0.05; else undecided.", f"- Verdict: {v}\n"])


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib = Path(sys.argv[1]), Path(sys.argv[2]); H = headers(repo)
    which = sys.argv[5] if len(sys.argv) > 5 else "206,207,208"
    if "206" in which: print(t206())
    if "207" in which: print(t207(H, bib))
    if "208" in which: print(t208())
