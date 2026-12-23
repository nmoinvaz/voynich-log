"""T1692: independent recount of T1678 (twin lean per paragraph with the page lean held).

Usage: t1692_recount.py <phase> <DL> <OUT> [file]
  phase cells  : loader, twins, strata, cells, observed (exact); writes OUT/cells_<file>.json
  phase null   : 10,000 label deals; writes OUT/null_<file>.json
  phase plant  : 1,000 forecast + 20 control planted copies, 20 unplanted redeals; OUT/plant_<file>.json
Standard library only.
"""
import json, math, random, re, sys
from fractions import Fraction
from pathlib import Path

FILES = {"IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
PAIRS = ("ch/sh", "o/qo", "t/k")
HEAD = re.compile(r"^<([^.>\s]+)>\s*<!(.*)>")
LOCUS = re.compile(r"^<([^.>\s]+)\.(\d+),([@+*=~&/!]?)([A-Z]\w*)>\s*(.*)$")
UNIT = re.compile(r"@\d{3};|.")
GL = ("cth", "ckh", "cph", "cfh", "ch", "sh")
NULL_DEALS, FORECAST, CONTROL, ARM = 10000, 1000, 20, 20
SHIFT = 0.6


def glyphs(w):
    out, i = [], 0
    while i < len(w):
        for g in GL:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            m = re.match(r"@\d{3};", w[i:])
            u = m[0] if m else w[i]
            out.append(u); i += len(u)
    return out


def load(path, table):
    """pages: list of dict(page, lang, lines=[(num, para, words)], paras=count) in file order; anomalies."""
    pages, cur, anomalies, lang = [], None, [], {}
    text = Path(path).read_text(encoding="utf-8").split("\n")
    for raw in text:
        h = HEAD.match(raw)
        if h:
            mm = re.search(r"\$L=(\w+)", h[2])
            lang[h[1]] = mm[1] if mm else "?"
            continue
        m = LOCUS.match(raw)
        if not m or not m[4].startswith("P"):
            continue
        page, num, loc, typ, t = m[1], int(m[2]), m[3], m[4], m[5]
        if cur is None or cur["page"] != page:
            if cur is not None and cur["open"]:
                anomalies.append(f"unterminated paragraph at end of {cur['page']}")
            cur = dict(page=page, lang=lang.get(page, "?"), lines=[], paras=0, open=False)
            pages.append(cur)
        if "<%>" in t:
            if cur["open"]:
                anomalies.append(f"<%> inside open paragraph {page}.{num}")
            cur["open"] = True; cur["paras"] += 1
        counted = loc in "@+" and loc != ""
        if counted and not cur["open"]:
            anomalies.append(f"counted line outside paragraph {page}.{num}")
        words = split_words(t, table) if counted else None
        if counted and words is not None and len(words) >= 4:
            cur["lines"].append((num, cur["paras"] - 1, words))
        if "<$>" in t:
            if not cur["open"]:
                anomalies.append(f"<$> outside paragraph {page}.{num}")
            cur["open"] = False
    if cur is not None and cur["open"]:
        anomalies.append(f"unterminated paragraph at end of {cur['page']}")
    return pages, anomalies


def split_words(t, table):
    t = t.replace("<%>", "").replace("<$>", "")
    t = t.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = re.sub(r"[{}']", "", t)
    words = []
    for w in re.split(r"[.,]", re.sub(r"\s+", "", t)):
        if not w:
            continue
        if "?" in w or "!" in w:
            continue
        if table is not None:
            r = "".join(table.get(u, "?") for u in UNIT.findall(w))
            if "?" in r:
                continue
            w = r
        words.append(w)
    return words


def midline(pages):
    for p in pages:
        for num, para, words in p["lines"]:
            n = len(words)
            for i in range(1, n - 1):
                yield p, para, words[i], 5 * i // (n - 1)


def build_twins(gc_pages):
    cnt = {}
    for _p, _para, w, _f in midline(gc_pages):
        cnt[w] = cnt.get(w, 0) + 1
    big = {w for w, c in cnt.items() if c >= 30}
    twins = {k: [] for k in PAIRS}
    for a in sorted(big):
        g = glyphs(a)
        if a.startswith("ch"):
            b = "sh" + a[2:]
            if b in big: twins["ch/sh"].append((a, b))
        if a.startswith("o"):
            b = "q" + a
            if b in big: twins["o/qo"].append((a, b))
        seen = set()
        for j, x in enumerate(g):
            if x in ("t", "cth"):
                b = "".join(g[:j]) + ("k" if x == "t" else "ckh") + "".join(g[j + 1:])
                if b in big and b not in seen:
                    seen.add(b); twins["t/k"].append((a, b))
    return twins, cnt


def side_map(twins):
    """pair -> word -> list of (twin id, label A=1)."""
    sm = {}
    for k in PAIRS:
        d = {}
        for ti, (a, b) in enumerate(twins[k]):
            d.setdefault(a, []).append((ti, 1))
            d.setdefault(b, []).append((ti, 0))
        sm[k] = d
    return sm


def cells_for(pages, sm):
    """Return tokens-level aggregates: strata and (para,pair) groups."""
    strata = {}   # key -> [N, K]
    cellstr = {}  # (page_i, para, pair) -> {stratum key: [n, O]}
    tokens, memberships, doubles = 0, 0, 0
    for pi, p in enumerate(pages):
        for num, para, words in p["lines"]:
            n = len(words)
            for i in range(1, n - 1):
                w = words[i]; f = 5 * i // (n - 1)
                np_ = 0
                for k in PAIRS:
                    for ti, lab in sm[k].get(w, ()):
                        key = (pi, p["lang"], k, ti, f)
                        s = strata.setdefault(key, [0, 0]); s[0] += 1; s[1] += lab
                        c = cellstr.setdefault((pi, para, k), {}).setdefault(key, [0, 0])
                        c[0] += 1; c[1] += lab
                        np_ += 1; memberships += 1
                if np_:
                    tokens += 1
                    if np_ > 1: doubles += 1
    return strata, cellstr, tokens, memberships, doubles


def score_cells(pages, strata, cellstr):
    cells = []
    for (pi, para, k) in sorted(cellstr):
        E, V, O, ntok = Fraction(0), Fraction(0), 0, 0
        for key, (n, o) in cellstr[(pi, para, k)].items():
            N, K = strata[key]
            E += Fraction(n * K, N); O += o; ntok += n
            if N > 1:
                V += Fraction(n * (N - n) * K * (N - K), N * N * (N - 1))
        cells.append(dict(pi=pi, para=para, pair=k, E=E, V=V, O=O, n=ntok,
                          lang=pages[pi]["lang"]))
    return cells


def groups_of(cells, ent):
    g = {"all": [], "ch/sh": [], "o/qo": [], "t/k": [], "A": [], "B": [], "?": [], "first": [], "later": []}
    for ci, c in enumerate(ent):
        g["all"].append(ci); g[c["pair"]].append(ci); g[c["lang"]].append(ci)
        g["first" if c["para"] == 0 else "later"].append(ci)
    return {k: v for k, v in g.items() if v}


def phase_cells(dl, out):
    table = json.loads((Path(dl).parent / "results/t442/t442b_tables.json").read_text())["GC"]
    gc, an_gc = load(Path(dl) / "ivtff" / FILES["GC2a"], table)
    twins, cnt = build_twins(gc)
    sm = side_map(twins)
    # same-pair overlaps: word in two twins of one pair
    overlap = {k: sorted(w for w, v in sm[k].items() if len(v) > 1) for k in PAIRS}
    for fname in ("IT2a", "GC2a"):
        pages = gc if fname == "GC2a" else load(Path(dl) / "ivtff" / FILES[fname], None)[0]
        an = an_gc if fname == "GC2a" else load(Path(dl) / "ivtff" / FILES[fname], None)[1]
        strata, cellstr, tokens, memberships, doubles = cells_for(pages, sm)
        cells = score_cells(pages, strata, cellstr)
        ent = [c for c in cells if c["V"] >= Fraction(1, 2)]
        ent2 = [c for c in cells if c["V"] >= 2]
        z2 = [(c["O"] - c["E"]) ** 2 / c["V"] for c in ent]
        obs = sum(z2) / len(z2) if ent else Fraction(0)
        gr = groups_of(cells, ent)
        gobs = {k: float(sum(z2[i] for i in v) / len(v)) for k, v in gr.items()}
        nlines = sum(len(p["lines"]) for p in pages)
        nwords = sum(len(w) for p in pages for _a, _b, w in p["lines"])
        mid = sum(1 for _ in midline(pages))
        raw = Path(dl, "ivtff", FILES[fname]).read_text(encoding="utf-8")
        res = dict(
            file=fname, pages=len(pages), paragraphs=sum(p["paras"] for p in pages),
            pages_ge2_paras=sum(1 for p in pages if p["paras"] >= 2),
            lines=nlines, words=nwords, midline_tokens=mid,
            twin_tokens=tokens, twin_tokens_two_pairs=doubles, memberships=memberships,
            strata=len(strata), strata_V_pos=sum(1 for s in strata.values() if 0 < s[1] < s[0]),
            cells_all=len(cells), cells=len(ent),
            cell_pages=len({c["pi"] for c in ent}), cell_paras=len({(c["pi"], c["para"]) for c in ent}),
            cell_memberships=sum(c["n"] for c in ent),
            v2=dict(cells=len(ent2), pages=len({c["pi"] for c in ent2}), paras=len({(c["pi"], c["para"]) for c in ent2}),
                    memberships=sum(c["n"] for c in ent2)),
            observed=float(obs),
            group_cells={k: len(v) for k, v in gr.items()}, group_obs=gobs,
            twin_counts={k: len(twins[k]) for k in PAIRS}, twin_pairs=twins,
            overlaps=overlap,
            odd_chars={ch: raw.count(ch) for ch in "{}[]'"},
            anomalies=an[:20], n_anomalies=len(an),
            cell_list=[dict(page=pages[c["pi"]]["page"], para=c["para"], pair=c["pair"], lang=c["lang"], n=c["n"],
                            O=c["O"], E=f"{c['E'].numerator}/{c['E'].denominator}",
                            V=f"{c['V'].numerator}/{c['V'].denominator}",
                            z=round(float((c["O"] - c["E"]) / math.sqrt(float(c["V"]))), 6)) for c in ent],
        )
        Path(out).mkdir(parents=True, exist_ok=True)
        Path(out, f"cells_{fname}.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
        print(fname, {k: v for k, v in res.items() if k not in ("cell_list", "twin_pairs", "overlaps")})


def prepare(dl, fname):
    """Load again and build the sampling structures (deterministic order)."""
    table = json.loads((Path(dl).parent / "results/t442/t442b_tables.json").read_text())["GC"]
    gc, _ = load(Path(dl) / "ivtff" / FILES["GC2a"], table)
    twins, _ = build_twins(gc)
    sm = side_map(twins)
    pages = gc if fname == "GC2a" else load(Path(dl) / "ivtff" / FILES[fname], None)[0]
    strata, cellstr, *_ = cells_for(pages, sm)
    cells = score_cells(pages, strata, cellstr)
    ent = [c for c in cells if c["V"] >= Fraction(1, 2)]
    idx = {(c["pi"], c["para"], c["pair"]): i for i, c in enumerate(ent)}
    # per stratum: list of (para, n_all, cell index or -1)
    per = {}
    for (pi, para, k), d in cellstr.items():
        for key, (n, o) in d.items():
            per.setdefault(key, []).append((para, n, idx.get((pi, para, k), -1)))
    plan = []
    base = [0] * len(ent)
    for key in sorted(per):
        N, K = strata[key]
        ents = sorted(per[key])
        if all(e[2] < 0 for e in ents):
            continue
        if K == 0:
            continue
        if K == N:
            for para, n, ci in ents:
                if ci >= 0: base[ci] += n
            continue
        plan.append((key[0], N, K, ents))
    Ev = [float(c["E"]) for c in ent]
    invV = [1.0 / float(c["V"]) for c in ent]
    paras = sorted({(pi, para) for (pi, para, _k) in cellstr})
    return ent, plan, base, Ev, invV, paras, groups_of(cells, ent)


def stats_from(O, Ev, invV, gr):
    z = [(O[i] - Ev[i]) ** 2 * invV[i] for i in range(len(O))]
    return [sum(z[i] for i in v) / len(v) for v in gr.values()], z


def phase_null(dl, out, fname):
    ent, plan, base, Ev, invV, paras, gr = prepare(dl, fname)
    rng = random.Random(16920)
    sample = rng.sample
    res = []
    lab = [([1] * K + [0] * (N - K)) for (_pi, N, K, _e) in plan]
    seg = []
    for (_pi, N, K, ents) in plan:
        seg.append([(ci, n) for (_pa, n, ci) in ents if ci >= 0])
    msum = [sum(n for _c, n in s) for s in seg]
    for _ in range(NULL_DEALS):
        O = base[:]
        for j in range(len(plan)):
            d = sample(lab[j], msum[j])
            pos = 0
            for ci, n in seg[j]:
                O[ci] += sum(d[pos:pos + n]); pos += n
        res.append(stats_from(O, Ev, invV, gr)[0])
    Path(out, f"null_{fname}.json").write_text(json.dumps(dict(file=fname, groups=list(gr), stats=res)) + "\n")
    print(fname, "null done", len(res), "strata dealt", len(plan))


def lg(n):
    return math.lgamma(n + 1)


def draw_a(rng, nplus, nminus, K, w):
    lo, hi = max(0, K - nminus), min(K, nplus)
    if lo == hi:
        return lo
    lws = [lg(nplus) - lg(a) - lg(nplus - a) + lg(nminus) - lg(K - a) - lg(nminus - K + a) + w * a
           for a in range(lo, hi + 1)]
    m = max(lws)
    ws = [math.exp(x - m) for x in lws]
    u = rng.random() * sum(ws)
    acc = 0.0
    for i, x in enumerate(ws):
        acc += x
        if u < acc:
            return lo + i
    return hi


def planted_copy(rng, plan, base, paras, ncell):
    sign = {p: (1 if rng.random() < 0.5 else -1) for p in paras}
    O = base[:]
    w = 2 * SHIFT
    for (pi, N, K, ents) in plan:
        grp = {1: [], -1: []}
        for (para, n, ci) in ents:
            grp[sign[(pi, para)]].append((n, ci))
        nplus = sum(n for n, _c in grp[1]); nminus = N - nplus
        a = draw_a(rng, nplus, nminus, K, w)
        for s, A, M in ((1, a, nplus), (-1, K - a, nminus)):
            es = [(n, ci) for n, ci in grp[s] if ci >= 0]
            if not es:
                continue
            m = sum(n for n, _c in es)
            d = rng.sample([1] * A + [0] * (M - A), m)
            pos = 0
            for n, ci in es:
                O[ci] += sum(d[pos:pos + n]); pos += n
    return O


def phase_plant(dl, out, fname):
    ent, plan, base, Ev, invV, paras, gr = prepare(dl, fname)
    res = {}
    for name, seed, ncopy in (("forecast", 16921, FORECAST), ("control", 16922, CONTROL)):
        rng = random.Random(seed)
        res[name] = [stats_from(planted_copy(rng, plan, base, paras, len(ent)), Ev, invV, gr)[0][0]
                     for _ in range(ncopy)]
    rng = random.Random(16923)
    lab = [([1] * K + [0] * (N - K)) for (_pi, N, K, _e) in plan]
    seg = [[(ci, n) for (_pa, n, ci) in ents if ci >= 0] for (_pi, _N, _K, ents) in plan]
    msum = [sum(n for _c, n in s) for s in seg]
    arm = []
    for _ in range(ARM):
        O = base[:]
        for j in range(len(plan)):
            d = rng.sample(lab[j], msum[j]); pos = 0
            for ci, n in seg[j]:
                O[ci] += sum(d[pos:pos + n]); pos += n
        arm.append(stats_from(O, Ev, invV, gr)[0][0])
    res["arm"] = arm
    res["file"] = fname
    Path(out, f"plant_{fname}.json").write_text(json.dumps(res) + "\n")
    print(fname, "plant done")


if __name__ == "__main__":
    ph, dl, out = sys.argv[1:4]
    if ph == "cells":
        phase_cells(dl, out)
    elif ph == "null":
        phase_null(dl, out, sys.argv[4])
    elif ph == "plant":
        phase_plant(dl, out, sys.argv[4])
