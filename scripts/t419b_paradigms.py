"""T419b: paradigms. Does the body fix the closing unit, and do bodies fall into classes that share their closers, like declensions?
Scribe's process tested: (inflection) the scribe writes a stem, then an ending from the stem's paradigm, so the body fixes a good
share of the ending and bodies fall into a few classes sharing ending sets (Latin -us/-i/-um vs -a/-ae/-am); (spelled list) each
body has its own closers, no shared classes; (free column) the closer is picked apart from the body, from a column of the table or
by the neighbors (T412d), so the body fixes little of it.
Units: Voynich word = body + closer, closer = trailing [ao]?i*[nrlmsg] or y (STRUCTURE item 10), else none. Natural words (Latin,
Italian, German Bible, t392 norm, poured into the same Voynich lines with t356.pour): ending = the last vowel group (a e i o u y)
and what follows it. Only bodies with >= 20 tokens in the cell.
Measures per cell (ZL and IT2a, Currier A and B lines; the natural texts poured into the same lines):
 - Body share R = (I(closer; body) - mean null) / H(closer); null = closers shuffled among the page's tokens (50x).
 - Class capture Q3 = excess I(class; closer) / excess I(body; closer), classes from a 3-class KL k-means of the bodies' closer
   counts (20 restarts, best kept); the null re-clusters each shuffled copy (10x, 5 restarts), so fitting noise is charged.
 - Descriptive: Q2, Q4, Q5; paradigm breadth (expected distinct closers in 20 tokens of a body, over the same after a within-page
   shuffle); what else sets the closer given the body, in excess bits with z: next word's first glyph and previous word's last
   glyph (closers shuffled within body x page, 40x), page (shuffled within body across pages, 40x). Timm and Naibbe in 300-word
   pseudo-pages of 10-word lines.
Controls (Latin poured into each cell's lines): free plant (endings shuffled within page) must give R <= .05; half plant (half the
tokens' endings shuffled within page) gives R_half; class plant (bodies dealt into 3 groups, the ending types split into 3 sets of
equal token mass, each token's ending redrawn from its group's set at the set's own frequencies) must give Q3 >= .8; no-class plant
(each body's endings redrawn from the Latin ending distribution under its own random relabeling of ending types) gives Q3_none.
Controls pass if free R <= .05, class Q3 >= .8, and Q3_none < the lowest natural Q3 in the cell.
Rule, fixed before running, per cell: body reading "fixed by the body" if R >= the lowest natural R; "free of the body" if
R <= R_half; else "partly set by the body". Class reading (only if R > R_half): "declension-like classes" if Q3 >= the lowest
natural Q3; "no shared classes" if Q3 <= Q3_none; else "between". Verdict per layout: the same readings in ZL and IT2a, else
undecided. Control-failed cells are not scored.
Usage: t419b_paradigms.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t392_cv_language import norm  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CLOSE = re.compile(r"([ao]?i*[nrlmsg]|y)$")
VOW = set("aeiouy")
MINB, SEED = 20, 4192


def split_voy(w):
    s = "".join(w); m = CLOSE.search(s)
    return (s[:m.start()], m[1]) if m else (s, "-")


def split_nat(w):
    i = len(w)
    while i and w[i - 1] not in VOW: i -= 1
    if not i: return ("".join(w), "-")
    while i and w[i - 1] in VOW: i -= 1
    return ("".join(w[:i]), "".join(w[i:]))


def tokens(L, split):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        for k, w in enumerate(ws):
            b, c = split(w)
            out.append((pg, b, c, ws[k + 1][0] if k + 1 < len(ws) else "|", ws[k - 1][-1] if k else "|"))
    n = collections.Counter(t[1] for t in out)
    return [t for t in out if n[t[1]] >= MINB]


def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values() if v)


def mi(xs, ys):
    n = len(xs); cx, cy, cxy = collections.Counter(xs), collections.Counter(ys), collections.Counter(zip(xs, ys))
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in cxy.items())


def cmi(Y, X, S):
    by = collections.defaultdict(list)
    for y, x, s in zip(Y, X, S): by[s].append((y, x))
    n = len(Y); return sum(len(v) / n * mi([a for a, _ in v], [b for _, b in v]) for v in by.values() if len(v) > 1)


def shuffle_in(vals, strata, r):
    by = collections.defaultdict(list)
    for i, s in enumerate(strata): by[s].append(i)
    out = vals[:]
    for idx in by.values():
        v = [vals[i] for i in idx]; r.shuffle(v)
        for i, x in zip(idx, v): out[i] = x
    return out


def kmeans(B, C, k, r, restarts):
    """Best I(class; closer) over KL k-means restarts; returns (I, assignment)."""
    rows = collections.defaultdict(collections.Counter)
    for b, c in zip(B, C): rows[b][c] += 1
    bodies = list(rows); cl = sorted(set(C)); best = (-1, None)
    for _ in range(restarts):
        a = {b: r.randrange(k) for b in bodies}
        for _it in range(50):
            q = [collections.Counter() for _ in range(k)]
            for b in bodies: q[a[b]].update(rows[b])
            lq = []
            for j in range(k):
                n = sum(q[j].values()) + .01 * len(cl); lq.append({c: math.log((q[j][c] + .01) / n) for c in cl})
            na = {b: max(range(k), key=lambda j: sum(v * lq[j][c] for c, v in rows[b].items())) for b in bodies}
            if na == a: break
            a = na
        I = mi([a[b] for b in B], C)
        if I > best[0]: best = (I, a)
    return best


def measures(T, r, full=True):
    P = [t[0] for t in T]; B = [t[1] for t in T]; C = [t[2] for t in T]; h = H(collections.Counter(C))
    o = mi(C, B); nul = [mi(shuffle_in(C, P, r), B) for _ in range(50)]; ex = o - statistics.mean(nul); R = ex / h
    out = dict(n=len(T), bodies=len(set(B)), closers=len(set(C)), H=h, R=R, ex=ex)
    for k in ((2, 3, 4, 5) if full else (3,)):
        Ik = kmeans(B, C, k, r, 20)[0]; nk = [kmeans(B, shuffle_in(C, P, r), k, r, 5)[0] for _ in range(10)]
        out[f"Q{k}"] = (Ik - statistics.mean(nk)) / ex if ex > 0 else float("nan")
    if full:
        out["breadth"] = breadth(B, C) / breadth(B, shuffle_in(C, P, r))
        for name, j, strata in (("next first", 3, list(zip(B, P))), ("prev last", 4, list(zip(B, P))), ("page", 0, B)):
            X = [t[j] for t in T]; ob = cmi(C, X, B); nl = [cmi(shuffle_in(C, strata, r), X, B) for _ in range(40)]
            out[name] = (ob - statistics.mean(nl), (ob - statistics.mean(nl)) / (statistics.pstdev(nl) or 1e-9))
    return out


def breadth(B, C, m=20):
    rows = collections.defaultdict(collections.Counter)
    for b, c in zip(B, C): rows[b][c] += 1
    vals = []
    for cnt in rows.values():
        n = sum(cnt.values())
        if n < m: continue
        lc = lambda a, b: math.lgamma(a + 1) - math.lgamma(b + 1) - math.lgamma(a - b + 1) if a >= b else -math.inf
        vals.append(sum(1 - math.exp(lc(n - v, m) - lc(n, m)) for v in cnt.values()))
    return statistics.mean(vals)


def plant_free(T, r, share):
    P = [t[0] for t in T]; C = [t[2] for t in T]; S = shuffle_in(C, P, r)
    return [t[:2] + ((S[i] if r.random() < share else t[2]),) + t[3:] for i, t in enumerate(T)]


def plant_class(T, r):
    bodies = sorted({t[1] for t in T}); r.shuffle(bodies); grp = {b: i % 3 for i, b in enumerate(bodies)}
    cc = collections.Counter(t[2] for t in T); sets, mass = [[], [], []], [0, 0, 0]
    for c, v in cc.most_common():
        j = mass.index(min(mass)); sets[j].append(c); mass[j] += v
    pools = [[c for c in s for _ in range(cc[c])] for s in sets]
    return [t[:2] + (r.choice(pools[grp[t[1]]]),) + t[3:] for t in T]


def plant_none(T, r):
    cc = collections.Counter(t[2] for t in T); types = sorted(cc); pool = [c for c in types for _ in range(cc[c])]; perm = {}
    for b in {t[1] for t in T}:
        p = types[:]; r.shuffle(p); perm[b] = dict(zip(types, p))
    return [t[:2] + (perm[t[1]][r.choice(pool)],) + t[3:] for t in T]


def pseudo(words):
    return [("B", f"p{i // 300}", words[i:i + 10], [False] * 10, False, False) for i in range(0, len(words), 10)]


def fmt(m):
    return (f"{m['n']} | {m['bodies']} | {m['closers']} | {m['H']:.2f} | {m['R']:.3f} | {m['Q3']:.2f} | {m['Q2']:.2f} / {m['Q4']:.2f} / {m['Q5']:.2f} | {m['breadth']:.2f} | "
            + " | ".join(f"{m[x][0]:+.3f} ({m[x][1]:.1f})" for x in ("next first", "prev last", "page")))


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    LS = {k: lines(repo / f) for k, f in FILES.items()}
    nat_words = {lang: [w for w in (norm(x) for x in bible_u(bib, lang)) if w] for lang in ("Latin", "Italian", "German")}
    head = ("| Text | Tokens | Bodies | Closers | H (bits) | R | Q3 | Q2 / Q4 / Q5 | Breadth (obs / shuffled) | Next first glyph, given body (bits, z) | "
            "Previous last glyph, given body | Page, given body |")
    md = ["## T419b: paradigms: does the body fix the closer, and do bodies share closer classes?\n",
          f"Bodies with >= {MINB} tokens. R = excess I(closer; body) / H(closer), within-page null. Q_k = excess I(k classes; closer) / excess I(body; closer). Natural texts poured into the same lines.\n",
          head, "|---|---:|---:|---:|---:|---:|---:|---|---:|---|---|---|"]
    ctl, res, crow = {}, {}, []
    for lg in "AB":
        LZ = [l for l in LS["ZL"] if l[0] == lg]; nat = {}
        for lang, W in nat_words.items():
            T = tokens(pour(LZ, W), split_nat); m = measures(T, r); nat[lang] = m
            md.append(f"| {lang} in ZL {lg} lines | " + fmt(m) + " |"); print(lg, lang, file=sys.stderr, flush=True)
        TL = tokens(pour(LZ, nat_words["Latin"]), split_nat)
        free = measures(plant_free(TL, r, 1.), r, False)["R"]; half = measures(plant_free(TL, r, .5), r, False)["R"]
        cls = measures(plant_class(TL, r), r, False)["Q3"]; none = max(measures(plant_none(TL, r), r, False)["Q3"] for _ in range(3))
        nR, nQ = min(m["R"] for m in nat.values()), min(m["Q3"] for m in nat.values())
        ok = free <= .05 and cls >= .8 and none < nQ; ctl[lg] = ok
        crow.append(f"| {lg} | {free:.3f} | {half:.3f} | {cls:.2f} | {none:.2f} | {nR:.3f} | {nQ:.2f} | {'pass' if ok else 'FAIL'} |")
        for k in FILES:
            L = [l for l in LS[k] if l[0] == lg]; m = measures(tokens(L, split_voy), r)
            rb = "fixed by the body" if m["R"] >= nR else "free of the body" if m["R"] <= half else "partly set by the body"
            rc = ("declension-like classes" if m["Q3"] >= nQ else "no shared classes" if m["Q3"] <= none else "between") if m["R"] > half else "n/a"
            res[(k, lg)] = (rb, rc); md.append(f"| Voynich {k} {lg} | " + fmt(m) + " |"); print(lg, k, file=sys.stderr, flush=True)
    timm = [tuple(G.findall(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]
    naib = [tuple(G.findall(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()]
    for name, W in (("Timm generator (descriptive)", timm), ("Naibbe cipher (descriptive)", naib)):
        md.append(f"| {name} | " + fmt(measures(tokens(pseudo(W), split_voy), r)) + " |")
    md += ["", "### Controls (Latin in each layout's ZL lines)", "", "| Layout | Free plant R | Half plant R | Class plant Q3 | No-class plant Q3 (max of 3) | Lowest natural R | Lowest natural Q3 | Pass |",
           "|---|---:|---:|---:|---:|---:|---:|---|"] + crow
    out = []
    for lg in "AB":
        if not ctl[lg]: out.append(f"{lg}: control-failed"); continue
        a, b = res[("ZL", lg)], res[("IT", lg)]
        out.append(f"{lg}: " + (f"{a[0]}; {a[1]}" if a == b else f"undecided (ZL {a[0]}, {a[1]}; IT2a {b[0]}, {b[1]})"))
    md.append("\nVerdict: " + "; ".join(out) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
