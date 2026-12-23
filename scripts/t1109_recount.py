"""T1109: independent recount of T774 (gallows-head paragraph break test). Standard library only.

usage: t1109_recount.py IVTFF_DIR OUT_DIR [--conv key=value ...]
"""
import sys, os, re, json, math, random

CONV = {
    "bracket": "first",      # [a:b] -> first | second
    "unreadable": "first",   # first: first glyph is ? ; any: word contains ?
    "para_locus": "P",       # loci whose type letter is this
    "gallows": "pfktG",      # G = cth ckh cph cfh
    "langs": "any",          # any | AB (pages whose header has $L=A or $L=B)
    "rare": "no",            # yes: a head word opening on a rare-glyph code counts as a gallows
    "tags": "bang",          # bang: remove <!...> only | all: remove every <...> tag
    "pct": "interp",         # interval ends: interp (linear percentile) | rank (sorted[int(.025n)], sorted[int(.975n)-1])
    "ext": "unreadable",     # unreadable | other (@NNN; outside comments)
}
RARE = {132, 133, 156, 159, 176, 177, 180, 181, 183, 199, 216}
PAIRS = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
PAIRSET = set(PAIRS)
GAL = {"p", "t", "k", "f", "cth", "ckh", "cph", "cfh"}
BENCH = ("cth", "ckh", "cph", "cfh")

LOC = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.([0-9]+[a-z]?)(?:;[A-Za-z0-9]+)?,([@+*=&-])([A-Za-z])([A-Za-z0-9]?)>\s*(.*)$")
LOC2 = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.([^,>]+),([^>]*)>\s*(.*)$")
HDR = re.compile(r"^<(f[0-9]+[rv][0-9]*)>\s+<!(.*)>")


def clean_words(text, conv):
    t = text
    t = re.sub(r"<%>|<\$>", " ", t)
    t = t.replace("<->", "").replace("<~>", "")
    t = re.sub(r"<[^>]*>" if conv["tags"] == "all" else r"<![^>]*>", "", t)
    if conv["ext"] == "unreadable":
        t = re.sub(r"@[0-9]+;", "?", t)
    if conv["bracket"] == "first":
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    else:
        t = re.sub(r"\[[^:\]]*:([^\]]*)\]", r"\1", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    t = t.replace("'", "")
    t = re.sub(r"[\[\]{}<>]", "", t)
    return [w for w in re.split(r"[.,\s]+", t) if w != ""]


def first_glyph(word, conv):
    if conv["unreadable"] == "any" and "?" in word:
        return "?"
    m = re.match(r"c?@([0-9]+);", word)
    if m:
        return "G" if (conv["rare"] == "yes" and int(m.group(1)) in RARE) else "@"
    for b in BENCH:
        if word.startswith(b):
            return b
    if word.startswith("ch"):
        return "ch"
    if word.startswith("sh"):
        return "sh"
    return word[0]


def is_gallows(g):
    return g in GAL or g == "G"


def read(path, conv):
    """returns pages: list of dict(name, lang, lines=[dict(text,mark_start,mark_end,words)])"""
    pages = []
    cur = None
    keep = conv["langs"]
    with open(path, encoding="latin-1") as f:
        for ln in f:
            ln = ln.rstrip("\n")
            if not ln or ln.startswith("#"):
                continue
            m = HDR.match(ln)
            if m:
                lang = re.search(r"\$L=(\S)", m.group(2))
                cur = {"name": m.group(1), "lang": lang.group(1) if lang else "?", "lines": []}
                pages.append(cur)
                continue
            m = re.match(r"^<(f[0-9]+[rv][0-9]*)>", ln)
            if m and cur is None:
                cur = {"name": m.group(1), "lang": "?", "lines": []}
                pages.append(cur)
                continue
            m = LOC2.match(ln)
            if not m or cur is None:
                continue
            pg, num, loc, text = m.groups()
            loc = loc.split(",")[-1]
            if len(loc) < 2 or loc[1] != conv["para_locus"]:
                continue
            cur["lines"].append({
                "id": "%s.%s" % (pg, num),
                "start": "<%>" in text,
                "end": "<$>" in text,
                "words": clean_words(text, conv),
            })
    if keep == "AB":
        pages = [p for p in pages if p["lang"] in ("A", "B")]
    return pages


def paragraphs(page):
    paras = []
    cur = None
    prev_end = True
    for L in page["lines"]:
        if cur is None or L["start"] or prev_end:
            cur = {"lines": [], "marked": L["start"]}
            paras.append(cur)
        cur["lines"].append(L)
        prev_end = L["end"]
    return paras


def opener(L, conv):
    if not L["words"]:
        return "?"
    return first_glyph(L["words"][0], conv)


def build(pages, conv):
    drops = {"same-page breaks": 0, "no paragraph mark": 0, "head not a gallows": 0,
             "previous has one line": 0, "new has one line": 0, "upper unreadable": 0,
             "line 2 unreadable": 0}
    units = []     # (page_index, upper, lower, lang, id)
    ctrl = []
    for pi, pg in enumerate(pages):
        paras = paragraphs(pg)
        for a, b in zip(paras, paras[1:]):
            drops["same-page breaks"] += 1
            if not b["marked"]:
                drops["no paragraph mark"] += 1
                continue
            first = b["lines"][0]["words"]
            if not first or not is_gallows(first_glyph(first[0], conv)):
                drops["head not a gallows"] += 1
                continue
            if len(a["lines"]) < 2:
                drops["previous has one line"] += 1
                continue
            if len(b["lines"]) < 2:
                drops["new has one line"] += 1
                continue
            up = opener(a["lines"][-1], conv)
            lo = opener(b["lines"][1], conv)
            if up == "?":
                drops["upper unreadable"] += 1
                continue
            if lo == "?":
                drops["line 2 unreadable"] += 1
                continue
            units.append((pi, up, lo, pg["lang"], b["lines"][1]["id"]))
    unit_pages = {u[0] for u in units}
    for pi in sorted(unit_pages):
        for p in paragraphs(pages[pi]):
            ls = p["lines"]
            for k in range(1, len(ls) - 1):
                up, lo = opener(ls[k], conv), opener(ls[k + 1], conv)
                if up == "?" or lo == "?":
                    continue
                ctrl.append((pi, up, lo, pages[pi]["lang"], ls[k + 1]["id"]))
    return units, ctrl, drops


def hit(u, l):
    return 1 if (u, l) in PAIRSET else 0


def by_page(units):
    d = {}
    for u in units:
        d.setdefault(u[0], []).append(u)
    return d


def exact(units):
    """O, E, per-pair O/E, exact null variance (Hoeffding), per page lists"""
    pg = by_page(units)
    O = 0
    E = 0.0
    V = 0.0
    pairO = [0] * 7
    pairE = [0.0] * 7
    per_page = {}
    for p, us in pg.items():
        n = len(us)
        a = [[hit(x[1], y[2]) for y in us] for x in us]
        Op = sum(a[i][i] for i in range(n))
        Ep = sum(sum(r) for r in a) / n
        O += Op
        E += Ep
        per_page[p] = (Op, Ep)
        if n > 1:
            ri = [sum(r) / n for r in a]
            cj = [sum(a[i][j] for i in range(n)) / n for j in range(n)]
            g = sum(ri) / n
            s = 0.0
            for i in range(n):
                for j in range(n):
                    d = a[i][j] - ri[i] - cj[j] + g
                    s += d * d
            V += s / (n - 1)
        for k, (pu, pl) in enumerate(PAIRS):
            pairO[k] += sum(1 for x in us if (x[1], x[2]) == (pu, pl))
            pairE[k] += sum(1 for x in us for y in us if (x[1], y[2]) == (pu, pl)) / n
    return O, E, V, pairO, pairE, per_page


def draw_null(units, nd, rng):
    pg = by_page(units)
    groups = [([x[1] for x in us], [x[2] for x in us]) for us in pg.values()]
    totals = []
    for _ in range(nd):
        t = 0
        for ups, los in groups:
            if len(ups) == 1:
                t += hit(ups[0], los[0])
                continue
            l = los[:]
            rng.shuffle(l)
            t += sum(1 for u, w in zip(ups, l) if (u, w) in PAIRSET)
        totals.append(t)
    return totals


PCT = "interp"


def central(xs):
    xs = sorted(xs)
    if PCT == "rank":
        return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]
    return pct(xs, 0.025), pct(xs, 0.975)


def pct(xs, q):
    xs = sorted(xs)
    k = (len(xs) - 1) * q
    f = int(math.floor(k))
    c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def bootstrap(per_page, nb, rng):
    keys = sorted(per_page)
    vals = [per_page[k] for k in keys]
    n = len(vals)
    r = []
    for _ in range(nb):
        o = e = 0.0
        for _ in range(n):
            a, b = vals[rng.randrange(n)]
            o += a
            e += b
        if e > 0:
            r.append(o / e)
    return r


def score(units, seed, nd=10000, nb=2000):
    O, E, V, pO, pE, per_page = exact(units)
    rng = random.Random(seed)
    nulls = draw_null(units, nd, rng)
    p = (1 + sum(1 for t in nulls if t >= O)) / (nd + 1)
    nm = sum(nulls) / nd
    nsd = math.sqrt(sum((t - nm) ** 2 for t in nulls) / (nd - 1))
    cut = min(t for t in sorted(set(nulls)) if (1 + sum(1 for x in nulls if x >= t)) / (nd + 1) < 0.05) \
        if any((1 + sum(1 for x in nulls if x >= t)) / (nd + 1) < 0.05 for t in set(nulls)) else None
    bs = bootstrap(per_page, nb, random.Random(seed))
    return {"units": len(units), "pages": len(per_page), "O": O, "E": E, "ratio": O / E,
            "exact_null_sd": math.sqrt(V), "draw_null_mean": nm, "draw_null_sd": nsd,
            "p": p, "p_mc_se": math.sqrt(p * (1 - p) / nd), "cut": cut,
            "interval": list(central(bs)),
            "pairO": pO, "pairE": pE}


def interval_mc(units, seeds=40, nb=2000):
    """spread of the interval ends over seeds -> MC standard error"""
    _, _, _, _, _, per_page = exact(units)
    lo, hi = [], []
    for s in range(seeds):
        bs = bootstrap(per_page, nb, random.Random(90000 + s))
        a, b = central(bs)
        lo.append(a)
        hi.append(b)
    sd = lambda x: math.sqrt(sum((v - sum(x) / len(x)) ** 2 for v in x) / (len(x) - 1))
    return sd(lo), sd(hi)


def binom_sf(n, p, k):
    """P(X >= k), X ~ Binomial(n,p), in log space"""
    tot = 0.0
    for x in range(k, n + 1):
        lg = math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(n - x + 1) + x * math.log(p) + (n - x) * math.log(1 - p)
        tot += math.exp(lg)
    return tot


def binom_draw(n, p, rng):
    return sum(1 for _ in range(n) if rng.random() < p)


def plant(units, goal, rng):
    """arrange lowers within pages by random exchange, then swap greedily until total == goal.
    returns achieved total"""
    pg = by_page(units)
    groups = []
    for us in pg.values():
        ups = [x[1] for x in us]
        los = [x[2] for x in us]
        rng.shuffle(los)
        groups.append([ups, los])
    def tot():
        return sum(1 for ups, los in groups for u, w in zip(ups, los) if (u, w) in PAIRSET)
    t = tot()
    # candidate swaps in random order until goal reached
    order = [(gi, i, j) for gi, (ups, los) in enumerate(groups) for i in range(len(ups)) for j in range(i + 1, len(ups))]
    rng.shuffle(order)
    for _pass in range(30):
        if t == goal:
            break
        moved = False
        for gi, i, j in order:
            if t == goal:
                break
            ups, los = groups[gi]
            before = hit(ups[i], los[i]) + hit(ups[j], los[j])
            after = hit(ups[i], los[j]) + hit(ups[j], los[i])
            d = after - before
            if d == 0:
                continue
            if (goal > t and d > 0 and t + d <= goal) or (goal < t and d < 0 and t + d >= goal):
                los[i], los[j] = los[j], los[i]
                t += d
                moved = True
        if not moved:
            break
    return t


def gate(units, E, cut, seed, copies=20, mult=1.37):
    rng = random.Random(seed)
    n = len(units)
    p = mult * E / n
    rows = []
    for _ in range(copies):
        goal = binom_draw(n, p, rng)
        got = plant(units, goal, rng)
        rows.append((goal, got))
    completed = sum(1 for g, t in rows if g == t)
    detected = sum(1 for g, t in rows if g == t and cut is not None and t >= cut)
    pd = binom_sf(n, p, cut) if cut is not None else float("nan")
    # chance of >= 16 of 20 detections, if each copy detected with prob pd
    p16 = sum(math.comb(copies, k) * pd ** k * (1 - pd) ** (copies - k) for k in range(16, copies + 1))
    return {"copies": copies, "completed": completed, "detected": detected,
            "goal_mean": sum(g for g, _ in rows) / copies,
            "planted_mean": sum(t for _, t in rows) / copies,
            "exact_detect_prob_per_copy": pd, "exact_prob_16_of_20": p16,
            "p_binom": p, "passes": completed >= 16 and detected >= 16}


def run(path, conv, seed):
    pages = read(path, conv)
    units, ctrl, drops = build(pages, conv)
    res = {"pages_read": len(pages), "drops": drops, "units": len(units)}
    res["by_language"] = {l: sum(1 for u in units if u[3] == l) for l in sorted({u[3] for u in units})}
    res["pages_with_one_unit"] = sum(1 for v in by_page(units).values() if len(v) == 1)
    res["across"] = score(units, seed)
    res["across_interval_mc_se"] = interval_mc(units)
    res["control"] = score(ctrl, seed + 1)
    res["gate"] = gate(units, res["across"]["E"], res["across"]["cut"], seed + 2)
    for l in ("A", "B"):
        sub = [u for u in units if u[3] == l]
        res["across_" + l] = score(sub, seed + 3) if sub else None
    return res, units, ctrl


def toy():
    """hand-built check of the unit builder; returns list of (name, expected, got)"""
    conv = dict(CONV)
    txt = ["<f1r>      <! $L=A>",
           "<f1r.1,@P0>  <%>kor.ar.al",           # para 1 (3 lines)
           "<f1r.2,+P0>  ydaiin.ar",
           "<f1r.3,=Pt>  oly<$>",                 # last opener o
           "<f1r.4,*P0>  <%>cthor.dar",           # new, gallows head (bench)
           "<f1r.5,+P0>  dal.[o:y]r",             # line 2 opener d  -> unit (o,d)? upper o lower d no pair
           "<f1r.6,=Pt>  chol<$>",
           "<f1r.7,*P0>  <%>sory",                # head s: not gallows
           "<f1r.8,=Pt>  oky<$>",
           "<f1r.9,*P0>  <%>pol",                 # one line paragraph
           "<f1r.10,*P0> <%>tol.ar",
           "<f1r.11,=Pt> qol.x<$>"]               # new paragraph, upper = one-line para -> dropped
    import tempfile
    d = tempfile.mkdtemp(prefix="t1109toy_")
    p = os.path.join(d, "toy.txt")
    with open(p, "w") as f:
        f.write("\n".join(txt) + "\n")
    pages = read(p, conv)
    units, ctrl, drops = build(pages, conv)
    out = []
    out.append(("units", 1, len(units)))
    out.append(("unit (upper,lower)", ("o", "d"), (units[0][1], units[0][2]) if units else None))
    out.append(("control pairs", [("y", "o"), ("d", "ch")], [(c[1], c[2]) for c in ctrl]))
    out.append(("break count", 4, drops["same-page breaks"]))
    out.append(("head not gallows", 1, drops["head not a gallows"]))
    out.append(("previous one line", 1, drops["previous has one line"]))
    out.append(("new one line", 1, drops["new has one line"]))
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    conv = dict(CONV)
    if "--conv" in args:
        i = args.index("--conv")
        for kv in args[i + 1:]:
            k, v = kv.split("=")
            conv[k] = v
        args = args[:i]
    quick = "--quick" in args
    args = [a for a in args if a != "--quick"]
    ivtff, out = args[0], args[1]
    if quick:
        for name in ("ZL3b-n.txt", "IT2a-n.txt"):
            pages = read(os.path.join(ivtff, name), conv)
            units, ctrl, drops = build(pages, conv)
            O, E = exact(units)[:2]
            Oc, Ec = exact(ctrl)[:2]
            print(name[:4], "units=%d O=%d E=%.2f ratio=%.3f | control n=%d O=%d E=%.1f ratio=%.3f | breaks=%d notgal=%d nomark=%d l2unread=%d" % (
                len(units), O, E, O / E, len(ctrl), Oc, Ec, Oc / Ec, drops["same-page breaks"], drops["head not a gallows"], drops["no paragraph mark"], drops["line 2 unreadable"]))
        sys.exit(0)
    PCT = conv["pct"]
    os.makedirs(out, exist_ok=True)
    allres = {"conv": conv, "toy": [(a, str(b), str(c)) for a, b, c in toy()]}
    for name in ("ZL3b-n.txt", "IT2a-n.txt"):
        res, units, ctrl = run(os.path.join(ivtff, name), conv, 1109)
        allres[name[:4]] = res
        with open(os.path.join(out, "units_%s.tsv" % name[:4]), "w") as f:
            f.write("page\tlower_line\tupper\tlower\tlang\n")
            for u in units:
                f.write("%d\t%s\t%s\t%s\t%s\n" % (u[0], u[4], u[1], u[2], u[3]))
    with open(os.path.join(out, "results.json"), "w") as f:
        json.dump(allres, f, indent=1, sort_keys=True)
    print(json.dumps({k: (v if k in ("conv", "toy") else {kk: vv for kk, vv in v.items() if kk in ("units", "drops", "by_language")}) for k, v in allres.items()}, indent=1))
    for r in ("ZL3b", "IT2a"):
        a, c, g = allres[r]["across"], allres[r]["control"], allres[r]["gate"]
        print(r, "across O=%d E=%.2f ratio=%.3f p=%.4f int=%.3f-%.3f cut=%s" % (a["O"], a["E"], a["ratio"], a["p"], *a["interval"], a["cut"]))
        print(r, "control n=%d O=%d E=%.1f ratio=%.3f p=%.4f" % (c["units"], c["O"], c["E"], c["ratio"], c["p"]))
        print(r, "gate", g)
