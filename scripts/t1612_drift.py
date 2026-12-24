"""T1612: is the line drift a habit of the B scribes or a rule of the script?

Usage: python3 -I -B t1612_drift.py DL OUT {control|score} [SRC ...]
  DL   folder holding ivtff/IT2a-n.txt and ivtff/ZL3b-n.txt
  OUT  results folder (results/t1612)
  SRC  IT2a (deciding) and/or ZL3b (exploratory); default both
Stage control writes control_<SRC>.json, pairs_<SRC>.txt; stage score needs it.
Python standard library only. Rules are in results/t1612/plan.md.
"""
import json, math, os, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

PAIRS = ["ch/sh", "o/qo", "t/k"]
MINTOK = int(os.environ.get("T1612_MINTOK", "30"))  # 30 is the rule; other values are exploratory
MINPAIRS = 5
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
SEEDS = dict(b=1612, null=16121, calib=16124, plant=16125, neg=16126, hand=16127)


def units(w):
    return GLYPH.findall(w)


def load(path, loci="@+"):
    """{page: {lang, hand}}, lines: list of (page, [words])"""
    pages, lines = {}, []
    pat = re.compile(r"<(f\w+)\.(\d+),([" + re.escape(loci) + r"])P\w*>\s*(.*)")
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if h:
            v = dict(re.findall(r"\$(\w)=([^\s>]+)", h[2]))
            pages[h[1]] = {"lang": v.get("L"), "hand": v.get("H")}
            continue
        m = pat.match(raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4])
        t = re.sub(r"<[^>]*>", lambda g: " " if g[0] in ("<->", "<~>") else "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1", t)
        t = t.replace(",", ".").replace(" ", ".")
        w = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if len(w) >= 4:
            lines.append((m[1], w))
    return pages, lines


def pct(vals, q):
    s = sorted(vals)
    return s[min(len(s) - 1, max(0, math.ceil(q * len(s)) - 1))]


def median(vals):
    s = sorted(vals)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def mid_counts(lines):
    c = Counter()
    for w in lines:
        c.update(w[1:-1])
    return c


def find_pairs(counts):
    """{pair: sorted list of (A-form type, B-form type)} from mid-line type counts alone."""
    ok = {t for t, n in counts.items() if n >= MINTOK}
    out = {p: [] for p in PAIRS}
    for t in sorted(ok):
        u = units(t)
        if u[0] == "ch":
            b = "sh" + "".join(u[1:])
            if b in ok:
                out["ch/sh"].append((t, b))
        if u[0] == "o":
            b = "q" + t
            if b in ok:
                out["o/qo"].append((t, b))
        for i, x in enumerate(u):
            if x == "t":
                b = "".join(u[:i]) + "k" + "".join(u[i + 1:])
                if b in ok:
                    out["t/k"].append((t, b))
    return out


def prep(lines, pairs):
    """Index structure: types -> (pair, side) membership; lines as lists of words."""
    member = {p: {} for p in PAIRS}
    for p in PAIRS:
        for k, (a, b) in enumerate(pairs[p]):
            member[p].setdefault(a, []).append((k, 0))
            member[p].setdefault(b, []).append((k, 1))
    return member


def stat_from_positions(pairs, sums, cnts):
    """sums/cnts: {pair: [[sumA, sumB],...]} -> D, npairs, ndir"""
    num = den = 0.0
    nd = npair = 0
    for k in range(len(sums)):
        na, nb = cnts[k]
        if na == 0 or nb == 0:
            continue
        d = sums[k][0] / na - sums[k][1] / nb
        wgt = na + nb
        num += wgt * d
        den += wgt
        npair += 1
        nd += d > 0
    return (num / den if den else None), npair, nd


def observed(lines, pairs, member, p):
    """D for one glyph pair on the lines as written."""
    m = member[p]
    n = len(pairs[p])
    sums = [[0.0, 0.0] for _ in range(n)]
    cnts = [[0, 0] for _ in range(n)]
    for w in lines:
        L = len(w)
        for i in range(1, L - 1):
            for k, s in m.get(w[i], ()):
                sums[k][s] += i / (L - 1)
                cnts[k][s] += 1
    return stat_from_positions(pairs[p], sums, cnts)


def shuffled_d(lines, pairs, member, rnd, plant=None):
    """D for each glyph pair on one within-line shuffle (optionally planted for pair plant=(p,q)).
    Returns {pair: D}. Shuffle is of whole mid-line word lists; planting swaps A-form tokens right."""
    n = {p: len(pairs[p]) for p in PAIRS}
    sums = {p: [[0.0, 0.0] for _ in range(n[p])] for p in PAIRS}
    cnts = {p: [[0, 0] for _ in range(n[p])] for p in PAIRS}
    for w in lines:
        L = len(w)
        mid = w[1:-1]
        rnd.shuffle(mid)
        if plant:
            pp, q = plant
            a_types = member[pp]
            for i in range(L - 4, -1, -1):  # mid index i, partner i+1 must stay mid
                t = mid[i]
                if t in a_types and any(s == 0 for _, s in a_types[t]) and rnd.random() < q:
                    mid[i], mid[i + 1] = mid[i + 1], mid[i]
        for i, t in enumerate(mid, 1):
            r = i / (L - 1)
            for p in PAIRS:
                for k, s in member[p].get(t, ()):
                    sums[p][k][s] += r
                    cnts[p][k][s] += 1
    return {p: stat_from_positions(pairs[p], sums[p], cnts[p])[0] for p in PAIRS}


def null_dist(lines, pairs, member, draws, seed):
    rnd = random.Random(seed)
    out = {p: [] for p in PAIRS}
    for _ in range(draws):
        d = shuffled_d(lines, pairs, member, rnd)
        for p in PAIRS:
            if d[p] is not None:
                out[p].append(d[p])
    return out


def equal_size_draws(b_lines, n_a, draws, seed):
    rnd = random.Random(seed)
    res = {p: [] for p in PAIRS}
    excluded = Counter()
    npairs = {p: [] for p in PAIRS}
    for _ in range(draws):
        sub = rnd.sample(b_lines, n_a)
        pairs = find_pairs(mid_counts(sub))
        member = prep(sub, pairs)
        for p in PAIRS:
            d, npr, _ = observed(sub, pairs, member, p)
            if d is None:
                excluded[p] += 1
            else:
                res[p].append(d)
                npairs[p].append(npr)
    return res, excluded, npairs


def split_lines(pages, lines, lang=None, hand=None):
    out = []
    for pg, w in lines:
        info = pages.get(pg, {})
        if lang and info.get("lang") != lang:
            continue
        if hand and info.get("hand") != hand:
            continue
        out.append(w)
    return out


def fmt(x):
    return "n/a" if x is None else "%+.4f" % x


def control(src, path, out):
    pages, lines = load(path)
    A = split_lines(pages, lines, "A")
    B = split_lines(pages, lines, "B")
    info = {"src": src, "lines_A": len(A), "lines_B": len(B),
            "mid_tokens_A": sum(len(w) - 2 for w in A), "mid_tokens_B": sum(len(w) - 2 for w in B),
            "pages_without_lang": sum(1 for v in pages.values() if v["lang"] not in ("A", "B"))}
    pairsA = find_pairs(mid_counts(A))
    pairsB = find_pairs(mid_counts(B))
    info["twin_pairs_A"] = {p: len(pairsA[p]) for p in PAIRS}
    info["twin_pairs_B_full"] = {p: len(pairsB[p]) for p in PAIRS}
    with open(out / ("pairs_%s.txt" % src), "w") as f:
        for name, pr in (("A", pairsA), ("B(full)", pairsB)):
            for p in PAIRS:
                f.write("%s %s %d: %s\n" % (name, p, len(pr[p]), " ".join("%s|%s" % x for x in pr[p])))
    memberA = prep(A, pairsA)
    nullA = null_dist(A, pairsA, memberA, 1000, SEEDS["null"])
    bdraw, excl, bnp = equal_size_draws(B, len(A), 200, SEEDS["b"])
    info["B_equal"] = {}
    info["null_A"] = {}
    info["control"] = {}
    for pi, p in enumerate(PAIRS):
        info["null_A"][p] = {"p95": pct(nullA[p], .95), "p99": pct(nullA[p], .99), "median": median(nullA[p])} if nullA[p] else None
        info["B_equal"][p] = {"n": len(bdraw[p]), "excluded": excl[p], "median": median(bdraw[p]) if bdraw[p] else None,
                              "p2.5": pct(bdraw[p], .025) if bdraw[p] else None,
                              "p97.5": pct(bdraw[p], .975) if bdraw[p] else None,
                              "mean_pairs": sum(bnp[p]) / len(bnp[p]) if bnp[p] else None}
        c = {"decidable_pairs": len(pairsA[p]) >= MINPAIRS}
        if not c["decidable_pairs"] or not bdraw[p]:
            c["status"] = "undecided: fewer than %d twin pairs in A" % MINPAIRS
            c["pass"] = False
            info["control"][p] = c
            continue
        delta = info["B_equal"][p]["median"]
        p99 = info["null_A"][p]["p99"]
        c["delta"] = delta
        # bisection for q
        lo, hi = 0.0, 1.0
        def mean_plant(q):
            rnd = random.Random(SEEDS["calib"] + pi)
            return sum(shuffled_d(A, pairsA, memberA, rnd, (p, q))[p] for _ in range(30)) / 30
        top = mean_plant(1.0)
        if top < delta:
            q = 1.0
            c["unreachable"] = True
        else:
            for _ in range(14):
                mid = (lo + hi) / 2
                if mean_plant(mid) < delta:
                    lo = mid
                else:
                    hi = mid
            q = (lo + hi) / 2
        c["q"] = q
        c["max_mean_planted_D"] = top
        rnd = random.Random(SEEDS["plant"] + pi)
        pl = [shuffled_d(A, pairsA, memberA, rnd, (p, q))[p] for _ in range(20)]
        rnd = random.Random(SEEDS["neg"] + pi)
        ng = [shuffled_d(A, pairsA, memberA, rnd)[p] for _ in range(20)]
        c["planted_D"] = pl
        c["planted_pass"] = sum(x > p99 for x in pl)
        c["unplanted_pass"] = sum(x > p99 for x in ng)
        c["ratio_delta_over_p99"] = delta / p99 if p99 > 0 else None
        c["pass"] = c["planted_pass"] >= 18
        c["status"] = "control passed" if c["pass"] else "control-failed"
        c["negative_ok"] = c["unplanted_pass"] <= 1
        info["control"][p] = c
    (out / ("control_%s.json" % src)).write_text(json.dumps(info, indent=1, sort_keys=True) + "\n")
    lines_out = ["## Control %s" % src,
                 "A lines %d, B lines %d; A mid tokens %d, B mid tokens %d; pages without A/B: %d" % (
                     info["lines_A"], info["lines_B"], info["mid_tokens_A"], info["mid_tokens_B"], info["pages_without_lang"]), "",
                 "| Pair | twin pairs A | B equal-size median | A null p95 | A null p99 | plant q | planted >p99 | unplanted >p99 | Delta/p99 | status |",
                 "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for p in PAIRS:
        c = info["control"][p]
        be = info["B_equal"][p]
        na = info["null_A"][p]
        lines_out.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            p, len(pairsA[p]), fmt(be["median"]), fmt(na["p95"]) if na else "n/a", fmt(na["p99"]) if na else "n/a",
            "%.3f" % c["q"] if "q" in c else "n/a", "%s/20" % c["planted_pass"] if "planted_pass" in c else "n/a",
            "%s/20" % c["unplanted_pass"] if "unplanted_pass" in c else "n/a",
            "%.2f" % c["ratio_delta_over_p99"] if c.get("ratio_delta_over_p99") else "n/a", c["status"]))
    (out / ("control_%s.md" % src)).write_text("\n".join(lines_out) + "\n")
    print("\n".join(lines_out))
    return info


def score(src, path, out, loci_note=""):
    ctl = json.loads((out / ("control_%s.json" % src)).read_text())
    pages, lines = load(path)
    A = split_lines(pages, lines, "A")
    pairsA = find_pairs(mid_counts(A))
    memberA = prep(A, pairsA)
    res = {"src": src, "pairs": {}}
    rows = ["## Score %s" % src, "",
            "| Pair | twin pairs in A | D in A | pairs d>0 | B equal-size p2.5 | B median | B p97.5 | A null p95 | A null p99 | call |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    calls = {}
    for p in PAIRS:
        c = ctl["control"][p]
        be, na = ctl["B_equal"][p], ctl["null_A"][p]
        if not c["pass"]:
            calls[p] = "undecided"
            rows.append("| %s | %d | withheld | | %s | %s | %s | %s | %s | undecided (%s) |" % (
                p, len(pairsA[p]), fmt(be["p2.5"]), fmt(be["median"]), fmt(be["p97.5"]),
                fmt(na["p95"]) if na else "n/a", fmt(na["p99"]) if na else "n/a", c["status"]))
            continue
        d, npr, nd = observed(A, pairsA, memberA, p)
        if d < be["p2.5"] and d < na["p95"]:
            call = "S"
        elif be["p2.5"] <= d <= be["p97.5"] and d > na["p95"]:
            call = "R"
        else:
            call = "M"
        calls[p] = call
        res["pairs"][p] = {"D_A": d, "npairs": npr, "ndir": nd, "call": call}
        rows.append("| %s | %d | %s | %d/%d | %s | %s | %s | %s | %s | %s |" % (
            p, npr, fmt(d), nd, npr, fmt(be["p2.5"]), fmt(be["median"]), fmt(be["p97.5"]), fmt(na["p95"]), fmt(na["p99"]), call))
    dec = [p for p in PAIRS if calls[p] in "SRM" and calls[p] != "undecided"]
    nS = sum(calls[p] == "S" for p in PAIRS)
    nR = sum(calls[p] == "R" for p in PAIRS)
    elig = [p for p in PAIRS if ctl["control"][p]["decidable_pairs"]]
    if elig and not any(ctl["control"][p]["pass"] for p in elig):
        verdict = "control-failed"
    elif nS >= 2:
        verdict = "supported (a B scribes' habit)"
    elif nR >= 2:
        verdict = "refuted (a rule of the script)"
    elif len(dec) >= 2:
        verdict = "mixed"
    else:
        verdict = "undecided"
    res["calls"] = calls
    res["verdict"] = verdict
    rows += ["", "S = below B's p2.5 and A's null p95; R = inside B's central 95% and above A's null p95; M = other.",
             "Verdict (%s): **%s**" % ("deciding" if src == "IT2a" else "exploratory", verdict), ""]
    # by hand, not deciding
    rows += ["### By language and hand (not deciding)", "",
             "| Cell | lines | D ch/sh (pairs) | D o/qo (pairs) | D t/k (pairs) | null p99 ch/sh | o/qo | t/k |", "|---|---:|---|---|---|---|---|---|"]
    for lang, hand in (("A", "1"), ("B", "2"), ("B", "3"), ("B", None), ("A", None)):
        cell = split_lines(pages, lines, lang, hand)
        pr = find_pairs(mid_counts(cell))
        mem = prep(cell, pr)
        nl = null_dist(cell, pr, mem, 1000, SEEDS["hand"]) if cell else {p: [] for p in PAIRS}
        vals, p99s = [], []
        for p in PAIRS:
            d, npr, nd = observed(cell, pr, mem, p) if cell else (None, 0, 0)
            vals.append("n/a (%d)" % npr if d is None or npr < MINPAIRS else "%s (%d)" % (fmt(d), npr))
            p99s.append("n/a" if not nl[p] or npr < MINPAIRS else fmt(pct(nl[p], .99)))
        rows.append("| %s hand %s | %d | %s | %s | %s | %s | %s | %s |" % (lang, hand or "all", len(cell), *vals, *p99s))
    text = "\n".join(rows) + "\n"
    (out / ("score_%s.md" % src)).write_text(text)
    (out / ("score_%s.json" % src)).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(text)


def sensitivity(src, path, out):
    """Exploratory: loci @ + * = (all paragraph lines); D in A and B at full size, no deciding."""
    pages, lines = load(path, "@+*=")
    rows = ["## Sensitivity %s: loci @ + * = P (exploratory, not deciding)" % src, "",
            "| Language | lines | D ch/sh (pairs) | D o/qo (pairs) | D t/k (pairs) |", "|---|---:|---|---|---|"]
    for lang in ("A", "B"):
        cell = split_lines(pages, lines, lang)
        pr = find_pairs(mid_counts(cell))
        mem = prep(cell, pr)
        vals = []
        for p in PAIRS:
            d, npr, nd = observed(cell, pr, mem, p)
            vals.append("n/a (%d)" % npr if d is None else "%s (%d)" % (fmt(d), npr))
        rows.append("| %s | %d | %s | %s | %s |" % (lang, len(cell), *vals))
    text = "\n".join(rows) + "\n"
    (out / ("sensitivity_%s.md" % src)).write_text(text)
    print(text)


def main():
    dl, out, stage = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    srcs = sys.argv[4:] or ["IT2a", "ZL3b"]
    out.mkdir(parents=True, exist_ok=True)
    for src in srcs:
        path = dl / "ivtff" / ("%s-n.txt" % src)
        if stage == "control":
            control(src, path, out)
        elif stage == "score":
            score(src, path, out)
        elif stage == "sensitivity":
            sensitivity(src, path, out)
        else:
            sys.exit("stage?")


if __name__ == "__main__":
    main()
