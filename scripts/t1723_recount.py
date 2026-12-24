"""T1723: independent recount of T555's two-way chart. Imports no repository script.
Usage: t1723_recount.py DATA_REPO OUTDIR   (DATA_REPO holds voynich_20261028/data/ZL3b-n.txt)"""
import json, math, random, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CORES = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh", "ch", "sh", "e"}
ROWS, KS, J = 200, [0, .25, .5, .75, 1], {"A": .15, "B": .35}
SEEDS = {"A": range(455, 460), "B": range(5550, 5555)}
OLD = range(455, 460)
TRAITS = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types", "MF", "CV", "Rlast"]
FLOOR = dict(edge=.02, R=.02, reset=.15, wordmi=.01, near=.05, oneedit=.03, halves=.03, types=300, MF=.03, CV=.03, Rlast=.03)


def load(path, sect):
    """Pages of paragraphs of lines of glyph-tuple words."""
    lang, pages, last = {}, [], None
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start = "<%>" in t or m[3] == "@"
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws = [tuple(GLYPH.findall(x)) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if not ws or lang.get(m[1]) != sect: continue
        if m[1] != last: pages.append([]); last = m[1]
        if start or not pages[-1]: pages[-1].append([])
        pages[-1][-1].append(ws)
    return pages


def lines_of(T): return [ln for pg in T for pa in pg for ln in pa]
def words_of(T): return [w for ln in lines_of(T) for w in ln]
def page_words(T): return [[w for pa in pg for ln in pa for w in ln] for pg in T]
def mean_len(ws): return sum(map(len, ws)) / len(ws)


def split3(w):
    i = next((i for i, g in enumerate(w) if g in CORES), None)
    if i is None: return (), (), w
    j = i
    while j < len(w) and w[j] in CORES: j += 1
    return w[:i], w[i:j], w[j:]


def column(c):
    n = sum(c.values()); q = {p: v * ROWS / n for p, v in c.items()}; k = {p: int(x) for p, x in q.items()}
    for p in sorted(q, key=lambda p: (k[p] - q[p], p))[:ROWS - sum(k.values())]: k[p] += 1
    return [p for p in sorted(k) for _ in range(k[p])]


def sheet(words): return [column(Counter(c)) for c in zip(*map(split3, words))]
def head(p): return p[0] if p else ""


def junction(tabs):
    """Chart r4: every ending glyph gets the prefix rows of one head drawn off sheet A."""
    P, C, S = tabs["A"]
    ends = {s[-1] for s in S if s}
    if () in S: ends |= {c[-1] for c in C if c}
    heads = sorted({head(p) for p in P})
    pick = {g: random.Random(f"t486-4864-{g}").choice(heads) for g in sorted(ends)}
    out = {}
    for L in "AB":
        rows = {g: [r for r, p in enumerate(tabs[L][0]) if head(p) == h] for g, h in pick.items()}
        out[L] = {g: r for g, r in rows.items() if r or L == "A"}
    return out


def charts(tabs):
    cores = tabs["A"][1]
    ends = sorted({e for t in tabs.values() for e in t[2] if e})
    heads = sorted({c[0] for c in cores if c})
    after_prefix = {e: cores[random.Random("t510-" + ".".join(e)).randrange(ROWS)] for e in ends}
    two_way = {(e, h): cores[random.Random("t555-" + ".".join(e) + "|" + h).choice(
        [r for r, c in enumerate(cores) if c and c[0] == h])] for e in ends for h in heads}
    return after_prefix, two_way, ends, heads


def on_sheet(tab, chart):
    first = {}
    for r, c in enumerate(tab[1]): first.setdefault(c, r)
    return {k: first[c] for k, c in chart.items() if c in first}


def walk(tab, n, seed, link, pre, bare, k, j, skel=None, scale=None):
    """The scribe's walk: three fingers, junction habit, chart look-up, line wrapping."""
    rnd, side, habit = random.Random(seed), random.Random(f"t467-{seed}"), random.Random(f"t510-{seed}")
    row = [rnd.randrange(ROWS) for _ in tab]
    out, starts, cnt = [], [], Counter()
    widths = iter([(c, w * scale) for sk in skel for c, w in sk]) if skel else None
    left = width = used = 0
    last = None

    def word(): return tab[0][row[0]] + tab[1][row[1]] + tab[2][row[2]]

    def fresh():
        while True:
            row[0] = side.randrange(ROWS)
            if word(): return word()

    while len(out) < n:
        for i in range(3):
            if rnd.random() < .05: continue
            row[i] = rnd.randrange(ROWS)
        new_para = skel is not None and left == 0
        if out and not new_para and side.random() < j and out[-1][-1] in link:
            row[0] = side.choice(link[out[-1][-1]])
        prefixed = bool(tab[0][row[0]]); core = tab[1][row[1]]
        if prefixed: target = pre.get(last)
        else: target = bare.get((last, core[0])) if core else None
        followed = bool(k) and target is not None and not new_para and habit.random() < k
        if followed:
            if not prefixed: cnt["changed"] += tab[1][target][0] != core[0]
            row[1] = target
        w = word()
        if new_para: w = fresh()
        if not w: continue
        if skel is not None:
            if new_para: (left, width), used = next(widths), 0
            over = not new_para and used + len(w) > width
            if over and followed: row[1] = habit.randrange(ROWS); w = word()
            if over: w = fresh()
            if new_para or over: starts.append(len(out)); used = 0; followed = False
            used += len(w); left -= 1
        kind = "pre" if prefixed else "bare"
        cnt["w" + kind] += 1; cnt["f" + kind] += followed; cnt["coreless"] += not prefixed and not core
        out.append(w); last = tab[2][row[2]]
    return out, starts, cnt


def skeleton(V):
    out = []
    for pg in V:
        sk = []
        for pa in pg:
            body = pa[:-1] if len(pa) > 1 else pa
            sk.append((sum(map(len, pa)), sum(sum(map(len, l)) for l in body) / len(body)))
        out.append(sk)
    return out


def lay(ws, skel, starts):
    T, i, starts = [], 0, set(starts)
    for sk in skel:
        pg = []
        for c, _ in sk:
            ls = []
            for x in range(i, i + c):
                if x in starts: ls.append([])
                ls[-1].append(ws[x])
            pg.append(ls); i += c
        T.append(pg)
    return T


# measures
def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in Counter(pairs).items())


def ent(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())


def pair_excess(pairs):
    a = [x for x, _ in pairs]; base = 0
    for s in range(5):
        b = [y for _, y in pairs]; random.Random(s).shuffle(b); base += mi(list(zip(a, b)))
    return mi(pairs) - base / 5


def gate_edge(ls):
    p = [(a[-1], b[0]) for ln in ls for a, b in zip(ln, ln[1:])]
    rnd = random.Random(0); xs = [x for x, _ in p]; ys = [y for _, y in p]
    return mi(p) - sum(mi(list(zip(xs, rnd.sample(ys, len(ys))))) for _ in range(20)) / 20


def reset(T, rnd):
    wi = [(a[-1], b[0]) for ln in lines_of(T) for a, b in zip(ln, ln[1:])]
    ac = [(x[-1][-1], y[0][0]) for pg in T for pa in pg for x, y in zip(pa, pa[1:]) if x and y]
    n = min(len(wi), len(ac))
    ea = sum(pair_excess(rnd.sample(ac, n)) for _ in range(20)) / 20
    ew = sum(pair_excess(rnd.sample(wi, n)) for _ in range(20)) / 20
    return ea / ew


def one_off(a, b):
    if a == b or abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return any(l[:i] + l[i + 1:] == s for i in range(len(l)))


def rep_share(pages):
    hit = tot = 0
    for pg in pages:
        for ln in pg:
            for i, w in enumerate(ln):
                hit += any(w == x for x in ln[max(0, i - 1):i]) or any(one_off(w, x) for x in ln[max(0, i - 3):i])
                tot += 1
    return hit / tot


def near(T, rnd):
    P = [[ln for pa in pg for ln in pa] for pg in T]
    observed = rep_share(P); total = 0
    for _ in range(20):
        S = []
        for pg in P:
            flat = [w for ln in pg for w in ln]; rnd.shuffle(flat); it = iter(flat)
            S.append([[next(it) for _ in ln] for ln in pg])
        total += rep_share(S)
    return observed / (total / 20) - 1


def one_edit_share(ws):
    c = Counter(ws[:10000]); idx = defaultdict(set)
    for u in c:
        idx[u].add(u)
        for i in range(len(u)): idx[u[:i] + u[i + 1:]].add(u)

    def has(t):
        cand = set(idx.get(t, ()))
        for i in range(len(t)): cand |= idx.get(t[:i] + t[i + 1:], set())
        return any(u != t and one_off(t, u) for u in cand)

    rep = [w for w, v in c.items() if v >= 2]
    return sum(map(has, rep)) / len(rep)


def js(a, b):
    na, nb = sum(a.values()), sum(b.values()); d = 0
    for key in set(a) | set(b):
        p, q = a[key] / na, b[key] / nb; m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2


def ranks(x):
    r = [0] * len(x)
    for k, i in enumerate(sorted(range(len(x)), key=x.__getitem__)): r[i] = k
    return r


def drift(T):
    rnd = random.Random(5)
    C = [Counter(rnd.sample(p, 80)) for p in page_words(T) if len(p) >= 80]
    n = len(C); pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    rx = ranks([js(C[i], C[j]) for i, j in pairs]); m = len(pairs); mean = sum(rx) / m
    dx = [a - mean for a in rx]; sx = sum(a * a for a in dx)

    def rho(y):
        ry = ranks(y); my = sum(ry) / m
        return sum(a * (b - my) for a, b in zip(dx, ry)) / (sx * sum((b - my) ** 2 for b in ry)) ** .5

    real = rho([j - i for i, j in pairs]); rnd = random.Random(6); hits = 0
    for _ in range(200):
        perm = list(range(n)); rnd.shuffle(perm); hits += rho([abs(perm[j] - perm[i]) for i, j in pairs]) >= real
    return real, (1 + hits) / 201


def end_lock(ws):
    tot = Counter(s for w in ws for s in w); fin = Counter(w[-1] for w in ws)
    return sum(fin[w[-1]] / tot[w[-1]] for w in ws) / len(ws)


def last_sign(ws, rnd):
    ws = [w for w in ws if len(w) >= 2]; c = Counter(w[:-1] for w in ws)
    ws = [w for w in ws if c[w[:-1]] >= 20]
    if len(ws) < 200: return float("nan")
    X, Y = [w[:-1] for w in ws], [w[-1] for w in ws]
    null = statistics.mean(mi(list(zip(X, rnd.sample(Y, len(Y))))) for _ in range(20))
    return (mi(list(zip(X, Y))) - null) / ent(Counter(Y))


def measures(T):
    rnd = random.Random(448); ws = words_of(T); P = page_words(T)
    pp = lambda ps: [(p[i][-1], p[i + 1][0]) for p in ps for i in range(len(p) - 1)]
    shuf = 0
    for s in range(5):
        r2 = random.Random(s); shuf += mi(pp([r2.sample(p, len(p)) for p in P]))
    r = {"edge": mi(pp(P)) - shuf / 5}
    r["R"] = r["edge"] / mi([(x, y) for w in ws for x, y in zip(w, w[1:])])
    r["reset"] = reset(T, rnd)
    wi = [(a, b) for ln in lines_of(T) for a, b in zip(ln, ln[1:])]
    r["wordmi"] = sum(pair_excess(rnd.sample(wi, min(4000, len(wi)))) for _ in range(10)) / 10
    r["near"] = near(T, rnd)
    r["oneedit"] = one_edit_share(ws)
    halves = [(w[:len(w) // 2], w[len(w) // 2:]) for w in ws if len(w) >= 4]
    r["halves"] = pair_excess(halves) / min(ent(Counter(a for a, _ in halves)), ent(Counter(b for _, b in halves)))
    r["drift"] = drift(T)
    r["types"] = len(set(ws[:10000])) * 10000 / min(10000, len(ws))
    rnd = random.Random(448); long = [w for w in ws if len(w) >= 2]
    r["MF"] = statistics.mean(end_lock(long[i:i + 150]) for i in (rnd.randrange(len(long) - 150) for _ in range(200)))
    n = [len(w) for w in ws]; r["CV"] = statistics.pstdev(n) / statistics.mean(n)
    r["Rlast"] = last_sign(ws, rnd)
    return r


def matches(key, v, t):
    if key == "drift":
        f = lambda x: x[0] >= .1 and x[1] < .01
        return f(v) == f(t)
    return abs(v - t) <= max(.25 * abs(t), FLOOR[key])


def gate(T):
    ls = lines_of(T); ws = words_of(T); c = Counter(ws)

    def h2(seq_of):
        s = []
        for ln in ls:
            for w in ln: s.extend(seq_of(w)); s.append(" ")
        return ent(Counter(zip(s, s[1:]))) - ent(Counter(s[:-1]))

    return dict(tokens=len(ws), edge=gate_edge(ls), single=sum(v == 1 for v in c.values()) / len(c),
                h2c=h2(lambda w: tuple("".join(w))), h2g=h2(lambda w: w), reset=reset(T, random.Random(1)))


def legal(tab, ws):
    P, C, S = map(set, tab)
    return all(any(w[:i] in P and w[i:j] in C and w[j:] in S for i in range(len(w) + 1) for j in range(i, len(w) + 1))
               for w in set(ws))


def dumps(T): return "".join(json.dumps([list(w) for w in ln]) + "\n" for ln in lines_of(T))


def main():
    data, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    zl = data / "voynich_20261028/data/ZL3b-n.txt"
    V = {L: load(zl, L) for L in "AB"}
    tabs = {L: sheet(words_of(V[L])) for L in "AB"}
    links = junction(tabs); after_prefix, two_way, ends, heads = charts(tabs)
    pre = {L: on_sheet(tabs[L], after_prefix) for L in "AB"}
    two = {L: on_sheet(tabs[L], two_way) for L in "AB"}

    def text(L, k, seed, bare=True, null=None):
        sk = skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg)
        args = (links[L], pre[L], {} if not bare else (null or two)[L], k, J[L])
        pilot = walk(tabs[L], n, seed, *args)[0]
        scale = mean_len(pilot[:20000]) / mean_len(words_of(V[L]))
        ws, starts, cnt = walk(tabs[L], n, seed, *args, sk, scale)
        return lay(ws, sk, starts), ws, cnt

    show = lambda c: "".join(c) or "(none)"
    mine_chart = {show(e) + "|" + h: show(c) for (e, h), c in two_way.items()}
    same_chart = mine_chart == json.load(open(ROOT / "results/t555/chart.json"))

    def path(folder, stem, seed, first):
        return ROOT / "results" / folder / (stem + ("" if seed == first else f"_seed{seed}") + ".lines.jsonl")

    ctl = {"chart.json equal": [int(same_chart), 1]}
    texts, changed, followed_probe = {}, 0, 0
    for L in "AB":
        same = ok = 0
        for s in OLD:
            T, ws, _ = text(L, 0, s); ok += legal(tabs[L], ws)
            same += dumps(T).encode() == path("t501", f"indep_s05_{L}", s, 455).read_bytes()
        ctl[f"k0 {L} same as T501"] = [same, 5]; ctl[f"k0 {L} legal"] = [ok, 5]
        same = ok = 0
        for s in OLD:
            T, ws, _ = text(L, 1, s, bare=False); ok += legal(tabs[L], ws)
            same += dumps(T).encode() == path("t510", f"k100_{L}", s, 455).read_bytes()
        ctl[f"link-off k1 {L} same as T510"] = [same, 5]; ctl[f"link-off k1 {L} legal"] = [ok, 5]
        _, _, cnt = text(L, 1, 455); changed += cnt["changed"]; followed_probe += cnt["fbare"]
        same = 0
        for s in SEEDS[L]:
            texts[L, 1, s] = text(L, 1, s)
            same += dumps(texts[L, 1, s][0]).encode() == path("t555", f"k100_{L}", s, SEEDS[L][0]).read_bytes()
        ctl[f"k1 {L} same as T555"] = [same, 5]
    ctl["first glyph changed"] = [changed, 0]
    ctl["followed prefix-less words"] = [followed_probe, 9939]
    for name, (got, want) in ctl.items(): print("control", name, got, want, flush=True)
    passed = all(g == w for g, w in ctl.values())
    res = {"controls": ctl, "controls_pass": passed, "chart": dict(entries=len(two_way), endings=len(ends), heads=heads,
           on_A=sum(c in set(tabs["A"][1]) for c in two_way.values()), on_B=sum(c in set(tabs["B"][1]) for c in two_way.values()))}
    if not passed:
        (out / "mine.json").write_text(json.dumps(res, indent=1)); sys.exit(1)

    res["voynich"] = {L: dict(measures(V[L]), gate_edge=gate_edge(lines_of(V[L])), gate=gate(V[L])) for L in "AB"}

    def score(L, k, seed, **kw):
        T, ws, cnt = texts.get((L, k, seed)) if not kw and (L, k, seed) in texts else text(L, k, seed, **kw)
        r = measures(T); total = cnt["wpre"] + cnt["wbare"]
        return dict(r=r, miss=[t for t in TRAITS if not matches(t, r[t], res["voynich"][L][t])], edge=gate_edge(lines_of(T)),
                    gate=gate(T), legal=legal(tabs[L], ws), share_pre=cnt["wpre"] / total, share_bare=cnt["wbare"] / total,
                    fol_pre=cnt["fpre"] / cnt["wpre"], fol_bare=cnt["fbare"] / cnt["wbare"],
                    coreless=cnt["coreless"] / cnt["wbare"], changed=cnt["changed"])

    res["grid"] = {}
    for L in "AB":
        for k in KS:
            res["grid"][f"{L} {k:g}"] = [score(L, k, s) for s in SEEDS[L]]
            print("grid", L, k, [len(x["miss"]) for x in res["grid"][f"{L} {k:g}"]], flush=True)

    heads_pick = {h: tabs["A"][1][random.Random("t555-null|" + h).choice(
        [r for r, c in enumerate(tabs["A"][1]) if c and c[0] == h])] for h in heads}
    null = {L: on_sheet(tabs[L], {(e, h): heads_pick[h] for e in ends for h in heads}) for L in "AB"}
    res["null"] = {f"{L} {k:g}": [score(L, k, s, null=null) for s in SEEDS[L]] for L in "AB" for k in (.75, 1)}
    (out / "mine.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
