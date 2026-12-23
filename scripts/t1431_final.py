"""T1431 pass 2: recount under the reviewed code's conventions (read after pass 1). Standard library only.
Usage: python3 -I -B t1431_final.py ZL3b-n.txt OUTDIR [draws]"""
import sys, re, math, random, collections, os

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
TARGET = {  # results/t106.md, Voynich rows
    "A": dict(lines=1557, wpl="7.2", first="2.5%", last="2.1%", kept="-9%", across=1443),
    "B": dict(lines=2467, wpl="9.3", first="3.9%", last="2.6%", kept="6%", across=2385),
}


def load(path, reading):
    """Pages of lines of words (tuples of glyph units), per language. reading: 'logged' (brace letters
    deleted) or 'current' (kept)."""
    lang, rows = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if reading == "logged":
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        else:
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        t = t.replace(",", ".")
        words = [tuple(TOK.findall(w)) for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            rows.append((m[1], lang.get(m[1]), words))
    out = {"A": [], "B": []}
    last = None
    for page, lg, words in rows:
        if lg not in out:
            continue
        if page != last or not out[lg] or out[lg][-1][0] != page:
            out[lg].append((page, []))
        out[lg][-1][1].append(words)
        last = page
    return {k: [p for _, p in v] for k, v in out.items()}


def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def edge_info(lines):
    fs, ls = collections.Counter(), collections.Counter()
    for ln in lines:
        if len(ln) < 3:
            continue
        for i, u in enumerate(ln):
            p = "first" if i == 0 else "last" if i == len(ln) - 1 else "mid"
            fs[p, u[0]] += 1
            ls[p, u[-1]] += 1
    out = []
    for j in (fs, ls):
        a, b = collections.Counter(), collections.Counter()
        for (p, s), c in j.items():
            a[p] += c
            b[s] += c
        out.append((H(a) + H(b) - H(j)) / H(b))
    return out


def mi(pairs):
    n = len(pairs)
    a = collections.Counter(x for x, _ in pairs)
    b = collections.Counter(y for _, y in pairs)
    ab = collections.Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def excess(pairs, reps=5):
    ends = [a for a, _ in pairs]
    base = 0
    for s in range(reps):
        st = [b for _, b in pairs]
        random.Random(s).shuffle(st)
        base += mi(list(zip(ends, st)))
    return mi(pairs) - base / reps


def pair_sets(pages):
    wi, ac = [], []
    for pg in pages:
        for k, ln in enumerate(pg):
            wi += [(a[-1], b[0]) for a, b in zip(ln, ln[1:])]
            if k:
                ac.append((pg[k - 1][-1][-1], ln[0][0]))
    return wi, ac


def kept_seed1(wi, ac):
    sub = random.Random(1).sample(wi, min(len(ac), len(wi)))
    return excess(ac) / excess(sub), excess(ac), excess(sub)


def kept_draws(wi, ac, draws, seed=1431):
    rng = random.Random(seed)
    ea = excess(ac)
    r = []
    for _ in range(draws):
        sub = rng.sample(wi, len(ac))
        ex = mi(sub) - sum(_sh(sub, rng) for _ in range(5)) / 5
        r.append(ea / ex)
    m = sum(r) / len(r)
    sd = math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))
    return m, sd


def _sh(pairs, rng):
    ends = [a for a, _ in pairs]
    st = [b for _, b in pairs]
    rng.shuffle(st)
    return mi(list(zip(ends, st)))


if __name__ == "__main__":
    path, out = sys.argv[1], sys.argv[2]
    draws = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    os.makedirs(out, exist_ok=True)
    counts, checks = [], []
    for reading in ("logged", "current"):
        data = load(path, reading)
        for L in "AB":
            pages = data[L]
            lines = [ln for pg in pages for ln in pg]
            nw = sum(map(len, lines))
            fi, la = edge_info(lines)
            wi, ac = pair_sets(pages)
            k1, eac, esub = kept_seed1(wi, ac)
            km, ksd = kept_draws(wi, ac, draws)
            t = TARGET[L]
            se_own = ksd / math.sqrt(draws)
            se_tgt = se_own * math.sqrt(draws / 1)
            tol = 4 * math.sqrt(se_own ** 2 + se_tgt ** 2) + 0.005
            tgt = int(t["kept"].rstrip("%")) / 100
            counts.append(dict(reading=reading, lang=L, pages=len(pages), lines=len(lines), words=nw,
                               wpl="%.4f" % (nw / len(lines)), across=len(ac), within=len(wi),
                               lines_ge3=sum(len(l) >= 3 for l in lines), first="%.6f" % fi, last="%.6f" % la,
                               kept_seed1="%.6f" % k1, ex_across="%.6f" % eac, ex_within_seed1="%.6f" % esub,
                               kept_draws_mean="%.6f" % km, kept_draws_sd="%.6f" % ksd, draws=draws))
            rows = [
                ("lines", t["lines"], len(lines), len(lines) == t["lines"], "exact"),
                ("words_per_line", t["wpl"], "%.1f" % (nw / len(lines)), "%.1f" % (nw / len(lines)) == t["wpl"], "exact"),
                ("across_pairs", t["across"], len(ac), len(ac) == t["across"], "exact"),
                ("first_info", t["first"], f"{fi:.1%}", f"{fi:.1%}" == t["first"], "exact"),
                ("last_info", t["last"], f"{la:.1%}", f"{la:.1%}" == t["last"], "exact"),
                ("kept_seed1_code_convention", t["kept"], f"{k1:.0%}", f"{k1:.0%}" == t["kept"], "exact (one draw, seed 1)"),
                ("kept_independent_draws", t["kept"], f"{km:.0%}", abs(km - tgt) <= tol,
                 "|d|=%.4f tol=%.4f (4 sd, SEown %.4f, SEtarget %.4f, +.005)" % (abs(km - tgt), tol, se_own, se_tgt)),
            ]
            for r in rows:
                checks.append((reading, L) + r)
    with open(os.path.join(out, "counts.csv"), "w") as fh:
        keys = list(counts[0])
        fh.write(",".join(keys) + "\n")
        for c in counts:
            fh.write(",".join(str(c[k]) for k in keys) + "\n")
    with open(os.path.join(out, "checks_raw.csv"), "w") as fh:
        fh.write("reading,lang,measure,target,own,match,tolerance\n")
        for c in checks:
            fh.write(",".join('"%s"' % str(x) if "," in str(x) else str(x) for x in c) + "\n")
    print(open(os.path.join(out, "counts.csv")).read())
    print(open(os.path.join(out, "checks_raw.csv")).read())
