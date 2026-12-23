"""T958: independent recount of T943 (long e run with long i run on a B line).

Usage: python3 -I -B t958_recount.py IVTFF_DIR OUT_DIR

Reads only ZL3b-n.txt and IT2a-n.txt. Standard library only. Imports nothing from
scripts/t943*, t806*, t854*, t862*, t867*.
"""
import sys, re, os, json, csv, math, random, hashlib, itertools, bisect
from fractions import Fraction
from math import comb

FILES = [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")]
PUBLISHED = {
    "ZL": dict(lines=1462, groups=794, variable=88, X=311, E=306.03, p=0.1798, crit=315,
               varlines=424, varX=100, varE=95.03, fixed=211, size=.04122, power=.94824),
    "IT": dict(lines=1481, groups=823, variable=93, X=317, E=315.06, p=0.3838, crit=324,
               varlines=460, varX=117, varE=115.06, fixed=200, size=.04178, power=.94951),
}

BASE = dict(ptype="P*", at="unread", empty="drop", exclude_pages=(), marker="*")


# ---------------------------------------------------------------- parsing

GAP = "\x00"
ALT = re.compile(r"\[([^:\]]*):[^\]]*\]")


def parse_text(txt, opt):
    """Return list of (segment_index, token) for one line's text."""
    t = txt.replace("<->", GAP).replace("<~>", GAP)
    t = re.sub(r"<[^>]*>", "", t)
    if opt["empty"] == "slot":
        t = ALT.sub(lambda m: m.group(1) or "'", t)
    else:
        t = ALT.sub(r"\1", t)
    if opt["at"] == "unread":
        t = re.sub(r"@\d+;", "?", t)
    else:
        t = re.sub(r"@\d+;", "", t)
    out = []
    for si, seg in enumerate(t.split(GAP)):
        seg = seg.strip(" .,")
        if not seg:
            continue
        for tok in re.split(r"[.,\s]+", seg):
            tok = tok.replace("{", "").replace("}", "").replace("'", "")
            if tok:
                out.append((si, tok))
            elif opt["empty"] == "slot":
                out.append((si, "?"))
    return out


def read_file(path, opt):
    """Yield (page, lineno_in_file, locus, text) for B P lines."""
    isB = False
    page = None
    with open(path, encoding="latin-1") as f:
        for n, ln in enumerate(f, 1):
            ln = ln.rstrip("\n")
            if not ln.strip() or ln.startswith("#"):
                continue
            m = re.match(r"<([^<>,.]+)>\s+<!(.*)>\s*$", ln)
            if m:
                page = m.group(1)
                isB = "$L=B" in m.group(2)
                continue
            m = re.match(r"<([^,>]+)\.(\d+),([^>]*)>\s*(.*)$", ln)
            if not m or not isB:
                continue
            if page in opt["exclude_pages"]:
                continue
            typ = m.group(3)[1:]
            if opt["ptype"] == "P*":
                ok = typ.startswith("P")
            else:
                ok = typ == "P0"
            if ok:
                yield page, n, m.group(1) + "." + m.group(2), m.group(4)


# ---------------------------------------------------------------- pairs

E_ONE = re.compile(r"^[^ei]*e+[^ei]*$")


def runs(word, ch):
    return [m.group(0) for m in re.finditer(ch + "+", word)]


def classify(word):
    """Return ('E', runlen, None) / ('I', runlen, frame) / None."""
    if not re.fullmatch(r"[a-z]+", word):
        return None
    if "i" not in word:
        r = runs(word, "e")
        if len(r) == 1:
            return ("E", len(r[0]), None)
    elif "e" not in word:
        r = runs(word, "i")
        if len(r) == 1:
            return ("I", len(r[0]), r[0])
    return None


def cands(toks):
    """Eligible E and I candidates: list of (slot, seg, kind, runlen, word)."""
    n = len(toks)
    out = []
    for slot, (seg, w) in enumerate(toks):
        if slot == 0 or slot == n - 1:
            continue
        c = classify(w)
        if c:
            out.append((slot, seg, c[0], c[1], w))
    return out


def pair_brute(cs):
    best = None
    for a in cs:
        if a[2] != "E":
            continue
        for b in cs:
            if b[2] != "I" or a[1] != b[1]:
                continue
            d = abs(a[0] - b[0])
            if d < 2:
                continue
            key = (-d, a[0], b[0])
            if best is None or key < best[0]:
                best = (key, a, b)
    return None if best is None else (best[1], best[2])


def pair_extremes(cs):
    """Same selection through per-E extreme I candidates."""
    best = None
    segs = {}
    for c in cs:
        segs.setdefault(c[1], []).append(c)
    for seg, lst in segs.items():
        Es = [c for c in lst if c[2] == "E"]
        Is = [c for c in lst if c[2] == "I"]
        if not Es or not Is:
            continue
        lo, hi = Is[0], Is[-1]
        for e in Es:
            dd = max(abs(e[0] - lo[0]), abs(e[0] - hi[0]))
            if dd < 2:
                continue
            # earliest I at that distance
            cand = [i for i in (lo, hi) if abs(e[0] - i[0]) == dd]
            i = min(cand, key=lambda x: x[0])
            key = (-dd, e[0], i[0])
            if best is None or key < best[0]:
                best = (key, e, i)
    return None if best is None else (best[1], best[2])


def frame_of(word, marker):
    m = re.search("i+", word)
    return word[:m.start()] + marker + word[m.end():]


UNIT = re.compile(r"c[tkpf]h|ch|sh|.")


def frame_units(word):
    out = []
    for u, grp in itertools.groupby(UNIT.findall(word)):
        out.append("E*" if u == "i" else None)
        if u != "i":
            out.pop()
            out.extend(grp)
    return tuple(out)


def build(path, opt):
    """Return list of line records."""
    recs = []
    for page, fileline, locus, txt in read_file(path, opt):
        toks = parse_text(txt, opt)
        cs = cands(toks)
        p1 = pair_brute(cs)
        p2 = pair_extremes(cs)
        agree = (p1 is None and p2 is None) or (p1 is not None and p2 is not None
                                                 and p1[0][0] == p2[0][0] and p1[1][0] == p2[1][0])
        if p1 is None:
            continue
        e, i = p1
        recs.append(dict(page=page, file=os.path.basename(path), fileline=fileline, locus=locus,
                         eslot=e[0], islot=i[0], eword=e[4], iword=i[4],
                         longE=int(e[3] >= 2), longI=int(i[3] >= 2),
                         frame=frame_of(i[4], opt["marker"]), units=frame_units(i[4]), agree=agree, ntok=len(toks)))
    return recs


# ---------------------------------------------------------------- exact null

def strata(recs):
    g = {}
    for r in recs:
        k = (r["page"], r["frame"])
        d = g.setdefault(k, [0, 0, 0, 0])   # n, longE, longI, both
        d[0] += 1
        d[1] += r["longE"]
        d[2] += r["longI"]
        d[3] += r["longE"] & r["longI"]
    return g


def hyper_num(n, a, b):
    """Integer numerators C(a,k)C(n-a,b-k), support start, denominator C(n,b)."""
    lo, hi = max(0, a + b - n), min(a, b)
    return [comb(a, k) * comb(n - a, b - k) for k in range(lo, hi + 1)], lo, comb(n, b)


def polymul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if x:
            for j, y in enumerate(q):
                out[i + j] += x * y
    return out


def exact(g):
    poly, shift, den = [1], 0, 1
    nvar = 0
    varlines = varX = 0
    varE = Fraction(0)
    fixed = 0
    fixden = 1
    E = Fraction(0)
    for (n, a, b, both) in g.values():
        nums, lo, d = hyper_num(n, a, b)
        E += Fraction(a * b, n)
        if len(nums) == 1:
            fixed += lo
            shift += lo
            fixden *= d
            continue
        nvar += 1
        varlines += n
        varX += both
        varE += Fraction(a * b, n)
        poly = polymul(poly, nums)
        den *= d
        shift += lo
    X = sum(v[3] for v in g.values())
    # poly[j] ~ P(X = shift + j) * den
    total = sum(poly)
    assert total == den
    return dict(poly=poly, shift=shift, den=den, nvar=nvar, varlines=varlines, varX=varX,
                varE=varE, fixed=fixed, fixden=fixden, E=E, X=X)


def tail(ex, x):
    j = max(0, x - ex["shift"])
    return Fraction(sum(ex["poly"][j:]), ex["den"])


def critical(ex):
    for x in range(ex["shift"], ex["shift"] + len(ex["poly"]) + 1):
        if tail(ex, x) <= Fraction(1, 20):
            return x
    return None


def tilt_power(ex, crit, base=2):
    w = [v * base ** (ex["shift"] + j) for j, v in enumerate(ex["poly"])]
    tot = sum(w)
    jc = max(0, crit - ex["shift"])
    return Fraction(sum(w[jc:]), tot)


# ---------------------------------------------------------------- hash (exploratory)

def margin_hash(g, marker, form):
    rows = sorted(((pg, fr), a, n - a, b) for (pg, fr), (n, a, b, _) in g.items())
    if form == "list":
        s = repr(rows)
    elif form == "tuple":
        s = repr(tuple(rows))
    else:
        s = "\n".join(repr(r) for r in rows)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def margin_rows(recs):
    g = {}
    for r in recs:
        row = g.setdefault((r["page"], r["units"]), [0, 0, 0, 0])
        row[0 if r["longE"] else 1] += 1
        row[2] += r["longI"]
        row[3] += r["longE"] & r["longI"]
    return sorted((k, *v) for k, v in g.items())


def hash_rows(rows):
    return hashlib.sha256(repr([(k, a, b, c) for k, a, b, c, _ in rows]).encode()).hexdigest()


# ---------------------------------------------------------------- controls

def fx(text, expect):
    toks = parse_text(text, BASE)
    cs = cands(toks)
    r1, r2 = pair_brute(cs), pair_extremes(cs)
    f = lambda r: None if r is None else (r[0][0], r[1][0], r[0][3] >= 2, r[1][3] >= 2)
    return f(r1), f(r2), expect


FIXTURES = [
    ("E before I", "x.e.y.z.i.x", (1, 4, False, False)),
    ("I before E", "x.i.y.z.e.x", (4, 1, False, False)),
    ("adjacent only", "x.e.i.x", None),
    ("one between", "x.e.y.i.x", (1, 3, False, False)),
    ("tie earliest E", "x.e.y.y.i.y.y.e.x", (1, 4, False, False)),
    ("longest wins over earlier E", "x.e.y.z.i.e.y.i.x", (1, 7, False, False)),
    ("tie I before and after E", "x.i.y.y.e.y.y.i.x", (4, 1, False, False)),
    ("first slot excluded", "e.y.y.i.x", None),
    ("last slot excluded", "x.i.y.y.e", None),
    ("gap between", "x.e.y.y<->i.y.x", None),
    ("gap does not hide in-segment pair", "x.e.y.i<->i.y.x", (1, 3, False, False)),
    ("farthest across segments", "x.e.y.i<->e.y.y.i.x", (4, 7, False, False)),
    ("two runs in word", "x.eaeb.y.i.x", None),
    ("e and i in word", "x.eil.y.i.x", None),
    ("unreadable keeps slot", "x.e.?.?.i.x", (1, 4, False, False)),
    ("unreadable not eligible", "x.e.y.i?.x", None),
    ("long runs", "x.eey.y.y.iiz.x", (1, 4, True, True)),
    ("comma splits", "x,e,y,z,i,x", (1, 4, False, False)),
    ("alternative first", "x.[ee:e]y.y.y.[i:ii]z.x", (1, 4, True, False)),
    ("brace apostrophe", "x.{e'e}y.y.y.{i'i}z.x", (1, 4, True, True)),
]


def brute_null(strat, trials_seed):
    """Enumerate every exchange for a small strata set: returns dict X -> count."""
    dist = {0: 1}
    for (n, a, b) in strat:
        # E flags first a lines, I flags chosen among n lines
        new = {}
        cnt = {}
        for sub in itertools.combinations(range(n), b):
            k = sum(1 for s in sub if s < a)
            cnt[k] = cnt.get(k, 0) + 1
        for x, c in dist.items():
            for k, d in cnt.items():
                new[x + k] = new.get(x + k, 0) + c * d
        dist = new
    return dist


def control_null(rng):
    bad = []
    for t in range(40):
        strat = []
        for _ in range(rng.randint(1, 3)):
            n = rng.randint(1, 6)
            strat.append((n, rng.randint(0, n), rng.randint(0, n)))
        br = brute_null(strat, 0)
        g = {i: [n, a, b, 0] for i, (n, a, b) in enumerate(strat)}
        ex = exact(g)
        got = {ex["shift"] + j: v for j, v in enumerate(ex["poly"]) if v}
        # compare as probabilities
        tb = sum(br.values())
        ok = all(Fraction(br.get(x, 0), tb) == Fraction(got.get(x, 0), ex["den"])
                 for x in set(br) | set(got))
        if not ok:
            bad.append(strat)
    return bad


def mc_check(recs, seed, draws):
    rng = random.Random(seed)
    g = {}
    for r in recs:
        g.setdefault((r["page"], r["frame"]), []).append(r)
    groups = [(sum(1 for r in v if r["longE"] and False), [r["longE"] for r in v],
               [r["longI"] for r in v]) for v in g.values()]
    obs = sum(r["longE"] & r["longI"] for r in recs)
    ge = 0
    tot = 0
    for _ in range(draws):
        x = 0
        for _, E, I in groups:
            if len(E) == 1:
                x += E[0] & I[0]
                continue
            I2 = I[:]
            rng.shuffle(I2)
            x += sum(e & i for e, i in zip(E, I2))
        tot += x
        ge += x >= obs
    return tot / draws, (ge + 1) / (draws + 1)


# ---------------------------------------------------------------- gate replay (exploratory)

def gate_replay(exs, crits, fixed_den, seed=943):
    """Draws from weights counted over every exchange (fixed strata included), X from 0."""
    rng = random.Random(seed)
    res, xs = {}, {}
    for lab in ("ZL", "IT"):
        ex = exs[lab]
        full = [0] * ex["shift"] + [v * fixed_den[lab] for v in ex["poly"]]
        out = []
        for base in (1, 2):
            w = [v * base ** i for i, v in enumerate(full)]
            cum = list(itertools.accumulate(w))
            calls = 0
            seq = []
            for _ in range(200):
                x = bisect.bisect_right(cum, rng.randrange(cum[-1]))
                calls += x >= crits[lab]
                seq.append(x)
            out.append(calls)
            xs[lab, base] = seq
        res[lab] = out
    return res, xs


# ---------------------------------------------------------------- main

def run_config(ivtff, opt):
    out = {}
    for lab, fn in FILES:
        recs = build(os.path.join(ivtff, fn), opt)
        g = strata(recs)
        ex = exact(g)
        crit = critical(ex)
        out[lab] = dict(recs=recs, g=g, ex=ex, crit=crit,
                        p=tail(ex, ex["X"]),
                        size=tail(ex, crit), power=tilt_power(ex, crit))
    return out


def summary_row(lab, o):
    ex = o["ex"]
    return dict(reading=lab, lines=len(o["recs"]), groups=len(o["g"]), variable=ex["nvar"],
                X=ex["X"], E=f"{float(ex['E']):.2f}", p=f"{float(o['p']):.4f}", crit=o["crit"],
                varlines=ex["varlines"], varX=ex["varX"], varE=f"{float(ex['varE']):.2f}",
                fixed=ex["fixed"], size=f"{float(o['size']):.5f}", power=f"{float(o['power']):.5f}")


def main():
    ivtff, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    log = []
    P = lambda *a: log.append(" ".join(str(x) for x in a))

    # controls first
    P("== controls")
    cfail = 0
    for name, text, exp in FIXTURES:
        a, b, e = fx(text, exp)
        ok = (a == e and b == e)
        cfail += not ok
        P("fixture", "PASS" if ok else "FAIL", name, text, "->", a, b, "expected", e)
    bad = control_null(random.Random(958))
    P("null enumeration (40 random small strata sets):", "PASS" if not bad else f"FAIL {bad[:2]}")
    cfail += bool(bad)

    results = {}
    configs = {
        "A_own_defaults": dict(BASE),
        "B_reviewed_conventions": dict(BASE, empty="slot"),
        "B_flip_at_drop": dict(BASE, empty="slot", at="drop"),
        "B_flip_P0_only": dict(BASE, empty="slot", ptype="P0"),
        "B_flip_no_fRos": dict(BASE, empty="slot", exclude_pages=("fRos",)),
    }
    for name, opt in configs.items():
        results[name] = run_config(ivtff, opt)

    for lab in ("ZL", "IT"):
        r = results["B_reviewed_conventions"][lab]
        disagree = sum(not x["agree"] for x in r["recs"])
        P("selector agreement", lab, "lines", len(r["recs"]), "disagreements", disagree)
        cfail += disagree > 0
        keys_s = {(x["page"], x["frame"]) for x in r["recs"]}
        keys_u = {(x["page"], x["units"]) for x in r["recs"]}
        P("strata by marker string vs by unit tuple", lab, len(keys_s), len(keys_u))
        cfail += len(keys_s) != len(keys_u)
        mean, pmc = mc_check(r["recs"], 958, 4000)
        P("monte carlo (4000 exchanges, Random(958))", lab, "mean X", f"{mean:.2f}", "exact E",
          f"{float(r['ex']['E']):.2f}", "MC upper p", f"{pmc:.4f}", "exact p", f"{float(r['p']):.4f}")
        se = math.sqrt(float(r["p"]) * (1 - float(r["p"])) / 4000)
        cfail += abs(pmc - float(r["p"])) > 4 * se + 0.002
        cfail += abs(mean - float(r["ex"]["E"])) > 1.0
    P("controls failed:", cfail)

    with open(os.path.join(outdir, "controls.txt"), "w") as f:
        f.write("\n".join(log) + "\n")
    if cfail:
        print("\n".join(log))
        print("CONTROL FAILED; not scoring")
        sys.exit(2)

    rows = []
    for name in configs:
        for lab in ("ZL", "IT"):
            d = summary_row(lab, results[name][lab])
            d["config"] = name
            rows.append(d)
    fields = ["config", "reading", "lines", "groups", "variable", "X", "E", "p", "crit",
              "varlines", "varX", "varE", "fixed", "size", "power"]
    with open(os.path.join(outdir, "counts.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    B = results["B_reviewed_conventions"]
    for lab in ("ZL", "IT"):
        o = B[lab]
        with open(os.path.join(outdir, f"pairs_{lab}.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["file", "fileline", "locus", "eslot", "islot", "eword", "iword", "longE",
                        "longI", "frame"])
            for r in o["recs"]:
                w.writerow([r["file"], r["fileline"], r["locus"], r["eslot"], r["islot"],
                            r["eword"], r["iword"], r["longE"], r["longI"], r["frame"]])
        with open(os.path.join(outdir, f"margins_{lab}.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["group", "page", "frame", "long_E", "short_E", "long_I", "both_long",
                        "variable"])
            for j, (key, a, b, k, both) in enumerate(margin_rows(o["recs"]), 1):
                w.writerow([j, key[0], " ".join(key[1]), a, b, k, both, int(min(a, k) > max(0, k - b))])
        with open(os.path.join(outdir, f"tail_{lab}.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["x", "upper_p_exact_fraction"])
            ex = o["ex"]
            for x in range(ex["shift"], ex["shift"] + len(ex["poly"])):
                t = tail(ex, x)
                w.writerow([x, f"{t.numerator}/{t.denominator}"])
        with open(os.path.join(outdir, f"hash_{lab}.txt"), "w") as f:
            f.write(hash_rows(margin_rows(o["recs"])) + "\n")

    with open(os.path.join(outdir, "convention_effects.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["config", "reading", "lines_with_different_pair", "lines_with_different_token_count"])
        for name in configs:
            for lab, fn in FILES:
                a = {x["locus"]: (x["eword"], x["iword"], x["longE"], x["longI"])
                     for x in results[name][lab]["recs"]}
                b = {x["locus"]: (x["eword"], x["iword"], x["longE"], x["longI"])
                     for x in B[lab]["recs"]}
                diff = sum(a.get(k) != b.get(k) for k in set(a) | set(b))
                o1 = dict(configs[name])
                ntok = 0
                for page, fl, locus, txt in read_file(os.path.join(ivtff, fn), o1):
                    ntok += len(parse_text(txt, o1)) != len(parse_text(txt, configs["B_reviewed_conventions"]))
                w.writerow([name, lab, diff, ntok])

    exs = {lab: B[lab]["ex"] for lab in ("ZL", "IT")}
    crits = {lab: B[lab]["crit"] for lab in ("ZL", "IT")}
    fden = {lab: B[lab]["ex"]["fixden"] for lab in ("ZL", "IT")}
    res, xs = gate_replay(exs, crits, fden)
    with open(os.path.join(outdir, "gate_replay.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "odds", "trial", "synthetic_X", "call"])
        for lab in ("ZL", "IT"):
            for base in (1, 2):
                for j, x in enumerate(xs[lab, base], 1):
                    w.writerow([lab, base, j, x, int(x >= crits[lab])])

    print("ok")


if __name__ == "__main__":
    main()
