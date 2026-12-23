"""Second pass of the T590 recount: the reviewed code's conventions, rewritten here, and every
number of T590's report and F662 compared. Usage: t1296_checks.py OUTDIR"""
import csv, json, math, random, re, statistics as st, sys, os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from t1296_recount import load, split_pages, ZL  # noqa: E402

CORE = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types"]
KEYS = CORE + ["MF", "CV", "Rlast"]
FLOOR = dict(edge=.02, R=.02, reset=.15, wordmi=.01, near=.05, oneedit=.03, halves=.03, types=300,
             MF=.03, CV=.03, Rlast=.03)


def structure(sec):
    """The first pass's pages, cut into paragraphs at <%>, <$> lines or @ loci."""
    heads = {p["page"] for p in load() if p["lang"] == sec}
    pages, last = [], None
    for raw in open(ZL, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in heads:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start = "<%>" in t or m[3] == "@"
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws = [tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]", x)) for x in t.split(".")
              if re.fullmatch(r"[a-z]+", x)]
        if not ws:
            continue
        if m[1] != last:
            pages.append([])
            last = m[1]
        if start or not pages[-1]:
            pages[-1].append([])
        pages[-1][-1].append(ws)
    return pages


def text(sec, seed):
    base = os.path.join(ROOT, "results/t590", f"{sec}_seed{seed}")
    it = iter([tuple(w) for w in json.loads(l)] for l in open(base + ".lines.jsonl"))
    out = [[[next(it) for _ in para] for para in page] for page in json.load(open(base + ".layout.json"))]
    assert next(it, None) is None
    return out


def words(T): return [w for pg in T for para in pg for ln in para for w in ln]
def page_words(T): return [[w for para in pg for ln in para for w in ln] for pg in T]
def page_lines(T): return [[ln for para in pg for ln in para] for pg in T]
def mean(xs): return sum(xs) / len(xs)


def mi(pairs):
    n = len(pairs)
    a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in Counter(pairs).items())


def ent(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def pair_excess(pairs):
    ends, base = [a for a, _ in pairs], 0
    for s in range(5):
        y = [b for _, b in pairs]
        random.Random(s).shuffle(y)
        base += mi(list(zip(ends, y)))
    return mi(pairs) - base / 5


def edge_trait(T):
    P = page_words(T)
    def pairs(ps): return [(p[i][-1], p[i + 1][0]) for p in ps for i in range(len(p) - 1)]
    base = 0
    for s in range(5):
        rnd = random.Random(s)
        base += mi(pairs([rnd.sample(p, len(p)) for p in P]))
    return mi(pairs(P)) - base / 5


def reset(T, rnd):
    wi = [(a[-1], b[0]) for pg in T for para in pg for ln in para for a, b in zip(ln, ln[1:])]
    ac = [(x[-1][-1], y[0][0]) for pg in T for para in pg for x, y in zip(para, para[1:]) if x and y]
    n = min(len(wi), len(ac))
    ea = sum(pair_excess(rnd.sample(ac, n)) for _ in range(20)) / 20
    ew = sum(pair_excess(rnd.sample(wi, n)) for _ in range(20)) / 20
    return ea / ew


def word_mi(T, rnd):
    wi = [(a, b) for pg in T for para in pg for ln in para for a, b in zip(ln, ln[1:])]
    n = min(4000, len(wi))
    return sum(pair_excess(rnd.sample(wi, n)) for _ in range(10)) / 10


def one_off(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def rep_share(pages):
    hit = tot = 0
    for pg in pages:
        for ln in pg:
            for i, w in enumerate(ln):
                hit += bool((i and ln[i - 1] == w) or any(one_off(w, x) for x in ln[max(0, i - 3):i]))
                tot += 1
    return hit / tot


def near(T, rnd):
    P = page_lines(T)
    obs, tot = rep_share(P), 0
    for _ in range(20):
        sh = []
        for pg in P:
            flat = [w for ln in pg for w in ln]
            rnd.shuffle(flat)
            it = iter(flat)
            sh.append([[next(it) for _ in ln] for ln in pg])
        tot += rep_share(sh)
    return obs / (tot / 20) - 1


def one_edit(T):
    c = Counter(words(T)[:10000])
    idx = defaultdict(set)
    for u in c:
        idx[u].add(u)
        for i in range(len(u)):
            idx[u[:i] + u[i + 1:]].add(u)
    def has(t):
        near_ = set(idx.get(t, ()))
        for i in range(len(t)):
            near_ |= idx.get(t[:i] + t[i + 1:], set())
        return any(u != t and one_off(t, u) for u in near_)
    ts = [w for w, v in c.items() if v >= 2]
    return sum(map(has, ts)) / len(ts)


def halves_mi(T):
    pr = [(w[:len(w) // 2], w[len(w) // 2:]) for w in words(T) if len(w) >= 4]
    return pair_excess(pr) / min(ent(Counter(a for a, _ in pr)), ent(Counter(b for _, b in pr)))


def js(a, b):
    na, nb, d = sum(a.values()), sum(b.values()), 0
    for k in sorted(set(a) | set(b)):  # sorted so two runs agree
        p, q = a[k] / na, b[k] / nb
        m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2


def spearman(x, y):
    def ranks(v):
        r = [0] * len(v)
        for k, i in enumerate(sorted(range(len(v)), key=v.__getitem__)):
            r[i] = k
        return r
    rx, ry, n = ranks(x), ranks(y), len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return num / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** .5


def drift(T):
    rnd = random.Random(5)
    C = [Counter(rnd.sample(p, 80)) for p in page_words(T) if len(p) >= 80]
    n = len(C)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    d = [js(C[i], C[j]) for i, j in pairs]
    real, rnd, hits = spearman(d, [j - i for i, j in pairs]), random.Random(6), 0
    for _ in range(200):
        perm = list(range(n))
        rnd.shuffle(perm)
        hits += spearman(d, [abs(perm[j] - perm[i]) for i, j in pairs]) >= real
    return [real, (1 + hits) / 201]


def mf_window(ws):
    tot = Counter(s for w in ws for s in w)
    fin = Counter(w[-1] for w in ws)
    return sum(fin[w[-1]] / tot[w[-1]] for w in ws) / len(ws)


def r_last(ws, rnd):
    ws = [w for w in ws if len(w) >= 2]
    c = Counter(w[:-1] for w in ws)
    ws = [w for w in ws if c[w[:-1]] >= 20]
    X, Y = [w[:-1] for w in ws], [w[-1] for w in ws]
    null = st.mean(mi(list(zip(X, rnd.sample(Y, len(Y))))) for _ in range(20))
    return (mi(list(zip(X, Y))) - null) / ent(Counter(Y))


def traits(T):
    rnd, ws, e = random.Random(448), words(T), edge_trait(T)
    r = {"edge": e, "R": e / mi([(x, y) for w in ws for x, y in zip(w, w[1:])])}
    r["reset"] = reset(T, rnd)
    r["wordmi"] = word_mi(T, rnd)
    r["near"] = near(T, rnd)
    r.update(oneedit=one_edit(T), halves=halves_mi(T), drift=drift(T),
             types=len(set(ws[:10000])) * 10000 / min(10000, len(ws)))
    rnd = random.Random(448)
    long = [w for w in ws if len(w) >= 2]
    r["MF"] = st.mean(mf_window(long[i:i + 150]) for i in (rnd.randrange(len(long) - 150) for _ in range(200)))
    n = [len(w) for w in ws]
    r["CV"] = st.pstdev(n) / st.mean(n)
    r["Rlast"] = r_last(ws, rnd)
    return r


def gate(T):
    lines = [ln for pg in T for para in pg for ln in para]
    def excess():
        p = [(a[-1], b[0]) for ln in lines for a, b in zip(ln, ln[1:])]
        rnd, ys = random.Random(0), [y for _, y in p]
        x = [a for a, _ in p]
        return mi(p) - sum(mi(list(zip(x, rnd.sample(ys, len(ys))))) for _ in range(20)) / 20
    def h2(ls):
        s = []
        for ln in ls:
            for w in ln:
                s.extend(w)
                s.append(" ")
        return ent(Counter(zip(s, s[1:]))) - ent(Counter(s[:-1]))
    c = Counter(words(T))
    return {"tokens": sum(map(len, lines)), "edge": excess(), "single": sum(v == 1 for v in c.values()) / len(c),
            "h2c": h2([[tuple("".join(w)) for w in ln] for ln in lines]), "h2g": h2(lines)}


def split_share(T):
    c = Counter(words(T))
    common = {w for w, n in c.items() if n >= 5}
    hap = [w for w, n in c.items() if n == 1]
    return sum(any(w[:i] in common and w[i:] in common for i in range(1, len(w))) for w in hap) / len(hap)


def measure(T):
    return {"t448": traits(T), "gates": gate(T), "split": split_share(T)}


def match(k, v, t):
    if k == "drift":
        def d(x): return x[0] >= .1 and x[1] < .01
        return d(v) == d(t)
    return abs(v - t) <= max(.25 * abs(t), FLOOR[k])


def misses(x, t): return [k for k in KEYS if not match(k, x["t448"][k], t["t448"][k])]


def compute():
    res = {"voynich": {}, "texts": {}}
    pages = load()
    for sec in "AB":
        V = structure(sec)
        halves = split_pages(pages, sec)
        idx = {h: [i for i, _, _ in halves[h]] for h in (1, 2)}
        assert [len(words([p])) for p in V] == [sum(map(len, p["lines"])) for p in pages if p["lang"] == sec]
        cut = lambda T: {"0": T, "1": [T[i] for i in idx[1]], "2": [T[i] for i in idx[2]]}
        res["voynich"][sec] = {k: measure(T) for k, T in cut(V).items()}
        for seed in range(950, 955):
            T = text(sec, seed)
            assert len(T) == len(V)
            parts = cut(T)
            res["texts"][f"{sec}{seed}"] = {"2": measure(parts["2"]), "full_split": split_share(T)}
        t = res["voynich"][sec]["2"]
        for seed in range(950, 955):
            x = res["texts"][f"{sec}{seed}"]
            x["misses"] = misses(x["2"], t)
        res[sec + "_differ"] = {"2v1": misses(res["voynich"][sec]["2"], res["voynich"][sec]["1"]),
                                "1v2": misses(res["voynich"][sec]["1"], res["voynich"][sec]["2"])}
    return res


def compare(res, outdir):
    first = json.load(open(os.path.join(ROOT, "results/t1296/first_pass.json")))
    V, X = res["voynich"], res["texts"]
    rows = []

    def add(name, where, theirs, mine, deciding=True, blind=""):
        rows.append([name, where, theirs, mine, "exact at printed places", "yes" if deciding else "no",
                     "pass" if str(theirs) == str(mine) else "FAIL", blind])

    def med(sec, f): return st.median(f(X[f"{sec}{s}"]["2"]) for s in range(950, 955))
    def tr(k): return lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k]
    def lines(name): return open(os.path.join(ROOT, "results/t590", name)).read().split("\n")

    main = [("Edge excess", lambda x: x["gates"]["edge"], "{:+.3f}", "edge"),
            ("Edge MI", tr("edge"), "{:+.3f}", None), ("R", tr("R"), "{:.3f}", None),
            ("Types per 10k", tr("types"), "{:,.0f}", None),
            ("Singletons", lambda x: x["gates"]["single"], "{:.1%}", "singletons"),
            ("Length CV", tr("CV"), "{:.3f}", "CV"), ("Split share", lambda x: x["split"], "{:.1%}", "split"),
            ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}", None),
            ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}", None),
            ("Near excess", tr("near"), "{:+.1%}", None),
            ("Words", lambda x: x["gates"]["tokens"], "{:,.0f}", "words")]
    trait = [("edge", "{:+.3f}"), ("R", "{:.3f}"), ("reset", "{:.2f}"), ("wordmi", "{:+.3f}"), ("near", "{:+.1%}"),
             ("oneedit", "{:.1%}"), ("halves", "{:+.3f}"), ("drift", "{:+.2f}"), ("types", "{:,.0f}"),
             ("MF", "{:+.3f}"), ("CV", "{:+.3f}"), ("Rlast", "{:+.3f}")]
    md, section, perseed = lines("t590.md"), None, False
    for n, line in enumerate(md, 1):
        where = f"results/t590/t590.md:{n}"
        if line.startswith("### "):
            section = line[4:]
        if line.startswith("Traits missed against half 2"):
            section = "perseed"
        if line.startswith("Verdict: **"):
            a = sum("edge" not in X[f"A{s}"]["misses"] for s in range(950, 955))
            sec_holds = []
            for sec in "AB":
                t = V[sec]["2"]
                ok = [sum("edge" not in X[f"{sec}{s}"]["misses"] for s in range(950, 955)) >= 4,
                      sum("R" not in X[f"{sec}{s}"]["misses"] for s in range(950, 955)) >= 4,
                      abs(med(sec, tr("types")) - t["t448"]["types"]) <= .10 * t["t448"]["types"],
                      abs(med(sec, lambda x: x["gates"]["single"]) - t["gates"]["single"]) <= .10 * t["gates"]["single"],
                      abs(med(sec, lambda x: x["split"]) - t["split"]) <= .25 * t["split"],
                      st.median(len(X[f"{sec}{s}"]["misses"]) for s in range(950, 955)) <= {"A": 2, "B": 1}[sec]]
                sec_holds.append(all(ok))
            add("verdict", where, line.split("**")[1],
                "favored" if all(sec_holds) else "refuted" if 5 - a >= 4 else "undecided")
        if not line.startswith("|") or line.startswith("|---"):
            continue
        c = [s.strip() for s in line.strip("|").split("|")]
        if section and section.startswith("Verdict checks") and c[0] in "AB":
            sec, t = c[0], V[c[0]]["2"]
            seeds = [X[f"{sec}{s}"] for s in range(950, 955)]
            for k, i in (("edge", 4), ("R", 5)):
                add(f"{sec} seeds with {k} in band", where, c[i], f"{sum(k not in x['misses'] for x in seeds)}/5")
            for label, i, f, fm, target in (
                    ("types", 6, tr("types"), "{:,.0f}", t["t448"]["types"]),
                    ("singletons", 7, lambda x: x["gates"]["single"], "{:.1%}", t["gates"]["single"]),
                    ("split", 8, lambda x: x["split"], "{:.1%}", t["split"])):
                m = med(sec, f)
                add(f"{sec} median {label} and error", where, c[i], f"{fm.format(m)} ({m / target - 1:+.1%})")
            add(f"{sec} median misses", where, c[9], f"{st.median(len(x['misses']) for x in seeds):g}")
            fails = []
            if sum("edge" not in x["misses"] for x in seeds) < 4: fails.append("edge")
            if sum("R" not in x["misses"] for x in seeds) < 4: fails.append("R")
            if abs(med(sec, tr("types")) - t["t448"]["types"]) > .10 * t["t448"]["types"]: fails.append("types")
            if abs(med(sec, lambda x: x["gates"]["single"]) - t["gates"]["single"]) > .10 * t["gates"]["single"]: fails.append("singletons")
            if abs(med(sec, lambda x: x["split"]) - t["split"]) > .25 * t["split"]: fails.append("split")
            if st.median(len(x["misses"]) for x in seeds) > {"A": 2, "B": 1}[sec]: fails.append("misses")
            add(f"{sec} held", where, c[11], "fails " + ", ".join(fails) if fails else "all")
        elif section and (section.startswith("Measures on half 2") or section.startswith("The 12 T448")) and c[0] != "Text":
            kind, sec = c[0].split()[0], c[0].split()[1]
            cols = main if section.startswith("Measures") else [(k, tr(k), fm, None) for k, fm in trait]
            for i, (label, f, fm, b) in enumerate(cols, 1):
                m = f(V[sec]["2"]) if kind == "Voynich" else med(sec, f)
                blind = ""
                if b:
                    g = (lambda d: d[b]) if b else None
                    bv = g(first["voynich"][sec]["h2"]) if kind == "Voynich" else st.median(
                        g(first["texts"][f"{sec}{s}"]["h2"]) for s in range(950, 955))
                    blind = fm.format(bv)
                add(f"{c[0]} {label}", where, c[i], fm.format(m), True, blind)
        elif section == "perseed" and c[0] in "AB":
            add(f"{c[0]} misses per seed", where, c[1],
                "; ".join(", ".join(X[f"{c[0]}{s}"]["misses"]) or "none" for s in range(950, 955)))

    label = {"Edge MI excess": "edge", "R (edge / within-word)": "R", "Line reset (across / within)": "reset",
             "Word-pair MI excess": "wordmi", "Near-repeat excess": "near", "Types with a one-edit neighbor": "oneedit",
             "Halves MI / entropy": "halves", "Vocabulary drift (rho, p)": "drift", "Types per 10k tokens": "types",
             "End lock MF": "MF", "Word-length CV (signs)": "CV", "Last-sign share R_last": "Rlast"}

    def fmt(k, v):
        if k == "drift": return f"{v[0]:+.2f}, p {v[1]:.3f}"
        if k in ("MF", "CV", "Rlast"): return f"{v:.3f}"
        if k == "near": return f"{v:+.1%}"
        if k == "oneedit": return f"{v:.1%}"
        if k == "types": return f"{v:,.0f}"
        if k in ("reset", "R"): return f"{v:.2f}"
        return f"{v:+.3f}"

    other = {"Edge excess (gates)": (lambda m: m["gates"]["edge"], "{:+.3f}"),
             "Singletons": (lambda m: m["gates"]["single"], "{:.1%}"), "Split share": (lambda m: m["split"], "{:.1%}"),
             "h2 chars": (lambda m: m["gates"]["h2c"], "{:.3f}"), "h2 glyphs": (lambda m: m["gates"]["h2g"], "{:.3f}"),
             "Words": (lambda m: m["gates"]["tokens"], "{:,}")}
    sec = None
    for n, line in enumerate(lines("controls.md"), 1):
        where = f"results/t590/controls.md:{n}"
        if line.startswith("### Section "):
            sec = line.split()[-1]
        m = re.match(r"Section (\w): (\d+) of 12 traits differ \((.*?)\); the other direction .* gives (\d+)\.", line)
        if m:
            d = res[m[1] + "_differ"]
            add(f"{m[1]} traits differing between halves", where, f"{m[2]} ({m[3]}) / {m[4]}",
                f"{len(d['2v1'])} ({', '.join(d['2v1']) or 'none'}) / {len(d['1v2'])}")
        if not sec or not line.startswith("| ") or line.startswith("| Trait"):
            continue
        c = [s.strip() for s in line.strip("|").split("|")]
        for i, h in enumerate("012", 1):
            x = V[sec][h]
            if c[0] in label:
                mine = fmt(label[c[0]], x["t448"][label[c[0]]])
            else:
                f, fm = other[c[0]]
                mine = fm.format(f(x))
            add(f"Voynich {sec} {['whole', 'half 1', 'half 2'][int(h)]} {c[0]}", where, c[i], mine)
        if c[0] in label:
            k, t = label[c[0]], V[sec]["1"]["t448"]
            band = "drifts or not" if k == "drift" else f"{max(.25 * abs(t[k]), FLOOR[k]):,.0f}" if k == "types" \
                else f"{max(.25 * abs(t[k]), FLOOR[k]):.3f}"
            add(f"{sec} band {c[0]}", where, c[4], band)
            add(f"{sec} differs {c[0]}", where, c[5], "yes" if k in res[sec + "_differ"]["2v1"] else "")

    for n, line in enumerate(lines("plan.md"), 1):
        m = re.match(r"\| ([AB]) \| (\w+) \| ([^|]+)\| ([\d,]+|0) \| ([^|]+)\| ([\d,]+) \|", line)
        if not m:
            continue
        sec, q = m[1], m[2]
        for h, names, count in ((1, m[3], m[4]), (2, m[5], m[6])):
            where = f"results/t590/plan.md:{n}"
            halves = first["split"][sec]["quires"]
            if q == "all":
                add(f"{sec} half {h} pages and words", where, f"{names.strip()} {count}",
                    f"{len(first['split'][sec]['pages'][str(h)])} pages {sum(v[str(h)][1] for v in halves.values()):,}")
            else:
                leaves, w = halves[q][str(h)]
                add(f"{sec} quire {q} half {h} leaves and words", where, f"{names.strip()} {count}",
                    f"{' '.join(f'f{x}' for x in leaves) or '-'} {w:,}")

    # F662 and reading.md, typed from the text
    def seeds(sec): return [X[f"{sec}{s}"] for s in range(950, 955)]
    def pct(v): return f"{v:.1%}"
    def band(sec, k): return f"{sum(k not in x['misses'] for x in seeds(sec))}/5"
    ea = [x["2"]["gates"]["edge"] for x in seeds("A")]
    f = "findings.csv:663 (F662)"
    for name, theirs, mine in (
            ("A half words", "6,352 / 4,842", " / ".join(f"{V['A'][h]['gates']['tokens']:,}" for h in "12")),
            ("B half words", "10,953 / 12,043", " / ".join(f"{V['B'][h]['gates']['tokens']:,}" for h in "12")),
            ("B edge excess, scribe against Voynich", "+0.268 +0.251", f"{med('B', lambda x: x['gates']['edge']):+.3f} {V['B']['2']['gates']['edge']:+.3f}"),
            ("B R, scribe against Voynich", "0.157 0.137", f"{med('B', tr('R')):.3f} {V['B']['2']['t448']['R']:.3f}"),
            ("B edge and R in band", "5/5 5/5", f"{band('B', 'edge')} {band('B', 'R')}"),
            ("B types", "2,586 2,612", f"{med('B', tr('types')):,.0f} {V['B']['2']['t448']['types']:,.0f}"),
            ("B split share", "33.1% 30.3%", f"{pct(med('B', lambda x: x['split']))} {pct(V['B']['2']['split'])}"),
            ("B median misses", "1", f"{st.median(len(x['misses']) for x in seeds('B')):g}"),
            ("A edge excess range and Voynich", "+0.173 +0.191 +0.140", f"{min(ea):+.3f} {max(ea):+.3f} {V['A']['2']['gates']['edge']:+.3f}"),
            ("A edge in band", "1/5", band("A", "edge")),
            ("A split share", "14.7% 25.3%", f"{pct(med('A', lambda x: x['split']))} {pct(V['A']['2']['split'])}"),
            ("A median misses", "4", f"{st.median(len(x['misses']) for x in seeds('A')):g}"),
            ("traits differing, A then B", "wordmi drift", " ".join(",".join(res[s + "_differ"]["2v1"]) for s in "AB"))):
        add(name, f, theirs, mine)
    full = {s: st.median(X[f"{s}{i}"]["full_split"] for i in range(950, 955)) for s in "AB"}
    r = "results/t590/reading.md"
    add("A scribe split share, full layout", f"{r}:11", "31%", f"{full['A']:.0%}", False)
    add("B scribe split share, full layout", f"{r}:13", "48%", f"{full['B']:.0%}", False)
    add("Voynich split share, whole, A and B", f"{r}:12", "33.2% 41.2%", f"{pct(V['A']['0']['split'])} {pct(V['B']['0']['split'])}", False)
    add("A traits differ in the F662 exploratory full-layout split", f, "31% 33.2%", f"{full['A']:.0%} {pct(V['A']['0']['split'])}", False)
    rows[-1][0] = "A full-layout split share, scribe and Voynich"

    with open(os.path.join(outdir, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "where", "T590", "recount", "tolerance", "deciding", "pass", "first_pass"])
        w.writerows(rows)
    bad = [x for x in rows if x[6] == "FAIL"]
    print(len(rows), "rows,", sum(x[5] == "yes" for x in rows), "deciding,", len(bad), "failing")
    for x in bad:
        print("FAIL", x[:4], x[5])


out = sys.argv[1]
res = compute()
json.dump(res, open(os.path.join(out, "second_pass.json"), "w"), indent=1)
compare(res, out)
