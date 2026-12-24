"""T1740 recount of T434c under the reviewed code's conventions (see results/t1740/unstated.csv)."""
import collections, itertools, math, random, re, statistics, sys
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
RES = Path.home() / "Source/voynich-research"
NAIBBE = RES / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
TIMM = RES / "voynich_phase6/data/timm_generated_text.txt"  # dl/timm_gen copy plus a final newline
SEEDS, BOOT = 20, 1000
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def first(w):
    return GLYPH.match(w)[0]


def load(name):
    meta, lines, labels = {}, [], []
    for raw in (DL / "ivtff" / name).read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if head:
            meta[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)([PL]\w?)>\s*(.*)", raw)
        if not m:
            continue
        page, loc, kind, text = m.groups()
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        start = "<%>" in text or loc == "@"
        text = text.replace("<->", ".GAP." if kind[0] == "P" else ".")
        text = re.sub(r"<[^>]*>", "", text)  # also drops <~> without splitting
        text = re.sub(r"\{([^}]*)\}", r"\1", text).replace(",", ".")
        if kind[0] == "L":
            labels += [w for w in text.split(".") if re.fullmatch("[a-z]+", w)]
            continue
        toks, gaps, g = [], [], False
        for x in text.split("."):
            if x == "GAP":
                g = True
            elif x:
                toks.append(x)
                gaps.append(g and len(toks) > 1)
                g = False
        ws = [w for w in toks if re.fullmatch("[a-z]+", w)]
        if ws:
            lines.append((page, meta.get(page, {}).get("L"), kind, start, len(ws) == len(toks), ws, gaps))
    return lines, labels


def tokens(lines):
    out = []
    for page, lang, kind, start, clean, ws, gaps in lines:
        if not clean or kind not in ("P0", "P1"):
            continue
        for i, w in enumerate(ws):
            if i == 0:
                k = None if start else "LS"
            elif i == len(ws) - 1:
                k = None
            else:
                k = "PG" if gaps[i] else "MID"
            if k:
                out.append((page, lang, k, w))
    return out


def folds(toks):
    return {p: i % 2 for i, p in enumerate(dict.fromkeys(t[0] for t in toks))}


def table(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    inv = sorted(set(ca) | set(cb))
    na, nb = len(a) + .5 * len(inv), len(b) + .5 * len(inv)
    return {g: math.log((ca[g] + .5) / na) - math.log((cb[g] + .5) / nb) for g in inv}


def fold_tables(toks, fold, ref=None):
    out = {}
    for f in (0, 1):
        tr = [t for t in toks if fold[t[0]] != f]
        a = [first(t[3]) for t in tr if t[2] == "LS"] if ref is None else [first(w) for w in ref]
        out[f] = table(a, [first(t[3]) for t in tr if t[2] == "MID"])
    return out


def scored(toks, tabs, fold):
    return [tabs[fold.get(t[0], 0)].get(first(t[3]), 0.0) for t in toks]


def mean(x):
    return sum(x) / len(x)


def page_rows(toks, s):
    """(page, lang, PG count, d_PG, d_LS or None) for pages with PG and MID tokens."""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    lang = {}
    for t, v in zip(toks, s):
        by[t[0]][t[2]].append(v)
        lang[t[0]] = t[1]
    rows = []
    for p in sorted(by):
        d = by[p]
        if d["PG"] and d["MID"]:
            m = mean(d["MID"])
            rows.append((lang[p], len(d["PG"]), mean(d["PG"]) - m, mean(d["LS"]) - m if d["LS"] else None))
    return rows


def dstat(rows, k):
    use = [r for r in rows if r[k] is not None]
    return sum(r[1] * r[k] for r in use) / sum(r[1] for r in use)


def boot(rows, rng):
    ds, rs = [], []
    n = len(rows)
    for _ in range(BOOT):
        pick = [rows[rng.randrange(n)] for _ in range(n)]
        a, b = dstat(pick, 2), dstat(pick, 3)
        ds.append(a)
        if b:
            rs.append(a / b)
    ds.sort()
    rs.sort()
    lo = lambda v: v[int(.025 * len(v))]
    hi = lambda v: v[int(.975 * len(v)) - 1]
    return lo(ds), hi(ds), lo(rs), hi(rs)


def emit(name, value, se=None):
    if isinstance(value, float):
        value = f"{value:.6f}"
    print(f"{name},{value},{'' if se is None else f'{se:.6f}'}")


NAMES = ["D_PG", "D_LS", "R", "D_PG_lo", "D_PG_hi", "R_lo", "R_hi"]


def report(tag, make, drawn=False):
    runs = []
    for seed in range(SEEDS):
        rows = make(random.Random(seed))
        a, b = dstat(rows, 2), dstat(rows, 3)
        runs.append((a, b, a / b, *boot(rows, random.Random(1000 + seed))))
        if seed == 0:
            emit(f"{tag} pages", len(rows))
            emit(f"{tag} PG_tokens", sum(r[1] for r in rows))
    for k, name in enumerate(NAMES):
        se = statistics.stdev(x[k] for x in runs) if drawn or k >= 3 else None
        emit(f"{tag} {name}", runs[0][k], se)


def stream_lines(path):
    return [[w for w in l.split() if w.isalpha()] for l in path.read_text().splitlines() if not l.startswith("#")]


def own_shift(lines, per):
    toks = []
    for i, ws in enumerate(lines):
        for j, w in enumerate(ws):
            k = "LS" if j == 0 else None if j == len(ws) - 1 else "MID"
            if k:
                toks.append((i // per, None, k, w))
    fold = folds(toks)
    s = scored(toks, fold_tables(toks, fold), fold)
    m = lambda k: mean([v for t, v in zip(toks, s) if t[2] == k])
    return m("LS") - m("MID")


def plant(toks, rng, positive):
    ls, mid = collections.defaultdict(list), collections.defaultdict(list)
    for t in toks:
        if t[2] == "LS":
            ls[t[1]].append(t)
        elif t[2] == "MID":
            mid[t[0]].append(t)
    out = []
    for t in toks:
        if t[2] == "PG":
            t = (t[0], t[1], "PG", rng.choice(mid[t[0]])[3])
            if positive and rng.random() < .5:
                c = [x for x in (rng.choice(ls[t[1]]) for _ in range(20)) if x[0] != t[0]]
                if c:
                    t = (t[0], t[1], "PG", c[0][3])
        out.append(t)
    return out


def run(ed, name):
    lines, labels = load(name)
    toks = tokens(lines)
    fold = folds(toks)
    tabs = fold_tables(toks, fold)
    s = scored(toks, tabs, fold)
    cnt = collections.Counter(t[2] for t in toks)
    for k in ("LS", "PG", "MID"):
        emit(f"{ed} {k}_tokens", cnt[k])
    emit(f"{ed} label_words", len(labels))

    def planted(positive):
        def make(rng):
            tk = plant(toks, rng, positive)
            f = folds(tk)
            return page_rows(tk, scored(tk, fold_tables(tk, f), f))
        return make

    report(f"{ed} positive", planted(True), True)
    report(f"{ed} negative", planted(False), True)
    for gen, path, per in (("naibbe", NAIBBE, 10), ("timm", TIMM, 29)):
        gl = stream_lines(path)
        it = itertools.cycle([w for l in gl for w in l])
        poured = [(p, g, k, st, c, [next(it) for _ in ws], gp) for p, g, k, st, c, ws, gp in lines]
        tk = tokens(poured)
        rows = page_rows(tk, scored(tk, tabs, fold))
        report(f"{ed} {gen}", lambda rng, rows=rows: rows)
        emit(f"{ed} {gen} own_D_LS", own_shift([l for l in gl if l], per))

    rows = page_rows(toks, s)
    for sub in ("all", "A", "B"):
        sel = [r for r in rows if sub == "all" or r[0] == sub]
        report(f"{ed} voynich_{sub}", lambda rng, sel=sel: sel)

    # labels against MID of the other half
    ltabs = fold_tables(toks, fold, labels)
    sl = scored(toks, ltabs, fold)
    lrows = page_rows(toks, sl)
    full = table([first(w) for w in labels], [first(t[3]) for t in toks if t[2] == "MID"])
    own = mean([full.get(first(w), 0) for w in labels]) - mean([v for t, v in zip(toks, sl) if t[2] == "MID"])
    emit(f"{ed} label post_stem_shift", dstat(lrows, 2))
    emit(f"{ed} label line_start_shift", dstat(lrows, 3))
    emit(f"{ed} label own_shift", own)
    emit(f"{ed} label R_lab", dstat(lrows, 2) / own)

    # given the rest of the word: unweighted token means, pages with a kept PG token
    rest = lambda w: w[len(first(w)):]
    mid = collections.defaultdict(list)
    for t, v in zip(toks, s):
        if t[2] == "MID":
            mid[rest(t[3])].append(v)
    expect = {r: mean(v) for r, v in mid.items()}
    gpages = {t[0] for t in toks if t[2] == "PG"}
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for t, v in zip(toks, s):
        if t[2] in ("PG", "LS") and t[0] in gpages and rest(t[3]) in expect:
            by[t[0]][t[2]].append(v - expect[rest(t[3])])
    pages = sorted(p for p in by if by[p]["PG"])
    ratio = lambda ps, k: mean([d for p in ps for d in by[p][k]])
    ends = []
    for seed in range(SEEDS):
        rng = random.Random(seed)
        bs = []
        for _ in range(BOOT):
            ps = [pages[rng.randrange(len(pages))] for _ in pages]
            bs.append(ratio(ps, "PG") / ratio(ps, "LS"))
        bs.sort()
        ends.append((bs[25], bs[974]))
    for k in ("PG", "LS"):
        emit(f"{ed} given_rest {k}_tokens", sum(len(by[p][k]) for p in pages))
        emit(f"{ed} given_rest {k}_shift", ratio(pages, k))
    emit(f"{ed} given_rest R", ratio(pages, "PG") / ratio(pages, "LS"))
    for i, k in enumerate(("R_lo", "R_hi")):
        emit(f"{ed} given_rest {k}", ends[0][i], statistics.stdev(e[i] for e in ends))

    # glyph shares: pooled, page-matched, and tall glyphs
    gl = "o ch q sh d y a l s k t cth p".split()
    pooled = {k: collections.Counter(first(t[3]) for t in toks if t[2] == k) for k in ("LS", "PG", "MID")}
    pooled["labels"] = collections.Counter(map(first, labels))
    for k, c in pooled.items():
        for g in gl:
            emit(f"{ed} share {k} {g}", c[g] / sum(c.values()))
    pc = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for t in toks:
        pc[t[0]][t[2]][first(t[3])] += 1
    gp = sorted(p for p in pc if pc[p]["PG"] and pc[p]["MID"] and pc[p]["LS"])
    emit(f"{ed} weighted pages", len(gp))
    for k in ("LS", "PG", "MID"):
        for g in gl:
            w = [sum(pc[p]["PG"].values()) for p in gp]
            v = sum(n * pc[p][k][g] / sum(pc[p][k].values()) for n, p in zip(w, gp))
            emit(f"{ed} weighted {k} {g}", v / sum(w))
    tall = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}
    for k in ("LS", "PG", "MID"):
        units = [GLYPH.findall(t[3]) for t in toks if t[2] == k]
        emit(f"{ed} tall {k}", sum(bool(tall & set(u[:2])) for u in units) / len(units))
        o = [u[1] for u in units if u[0] == "o" and len(u) > 1]
        for g in ("k", "t", "l"):
            emit(f"{ed} o_second {k} {g}", o.count(g) / len(o))


if __name__ == "__main__":
    print("name,value,se")
    run("ZL", "ZL3b-n.txt")
    run("IT", "IT2a-n.txt")
