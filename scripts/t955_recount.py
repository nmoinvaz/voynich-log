"""T955: independent recount of T937 (short final words of circular Cc loci). Standard library only.

usage: t955_recount.py DATA_DIR OUT_DIR [--unstated=KEY=VAL ...] [--sweep]
DATA_DIR holds ivtff/ZL3b-n.txt and ivtff/IT2a-n.txt. Writes loci.csv, score.csv, checks.csv in OUT_DIR
(with --sweep, unstated.csv). Reads no T937 or T442 output.
"""
import csv
import hashlib
import itertools
import os
import random
import re
import sys
from fractions import Fraction
from math import comb

OPT = {"numeric": "rv1", "kind": "Cc", "comment": "strip", "alt": "first", "brace": "keep", "tags": "keep",
       "empty": "drop", "glyph": "greedy", "short": "le2", "final": "last", "hash": "list",
       "draw": "randrange", "call": "ge", "weights": "rotation"}
CHOICES = {"numeric": ["rv1", "rv", "notRos"], "kind": ["Cc", "C"], "comment": ["strip", "keep"],
           "alt": ["first", "second"], "brace": ["keep", "drop"], "tags": ["keep", "strip"],
           "empty": ["drop", "keep"], "glyph": ["greedy", "letters"], "short": ["le2", "lt2"],
           "final": ["last", "first"], "hash": ["list", "tuple", "locusstr"],
           "draw": ["randrange", "randint", "float"], "call": ["ge", "gt"], "weights": ["rotation", "hyper"]}
HASHES = {"ZL": "7afc0f15ced0385943066133bb9981d57ded6912c4d421acc3ceb370fb0dfa26",
          "IT": "fff11478e798284556188fe7d6532c77ee431e47dc273365d9c0254fb71b75d7"}
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
CLAIM = {"ZL": dict(loci=40, pages=23, variable=36, words=1050, X=6, E="5.97", p="0.5669", cut=11,
                    size="0.02470", power="0.95373", calls=(5, 186), records=72, under5=1, nonplain=31,
                    first=1, shared=(34, 4, "5.15", 1)),
         "IT": dict(loci=49, pages=24, variable=43, words=1281, X=7, E="6.54", p="0.4883", cut=11,
                    size="0.04841", power="0.98487", calls=(6, 197), records=72, under5=1, nonplain=22,
                    first=1, shared=(34, 5, "4.56", 1))}

LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s?(?P<text>.*)$")
ALT = re.compile(r"\[([^\[\]:]*):([^\[\]]*)\]")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
PLAIN = re.compile(r"[a-z]+")


def fmt(fr, nd=6):
    sc = 10 ** nd
    n = (fr.numerator * sc * 2 + fr.denominator) // (fr.denominator * 2)
    return "%d.%0*d" % (n // sc, nd, n % sc)


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def numeric_ok(p):
    if OPT["numeric"] == "rv1":
        return re.fullmatch(r"f[0-9]+[rv][0-9]?", p) is not None
    if OPT["numeric"] == "rv":
        return re.fullmatch(r"f[0-9]+[rv]", p) is not None
    return p != "fRos"


def tokens(text):
    t = text.strip()
    if OPT["comment"] == "strip":
        t = re.sub(r"<![^>]*>", "", t)
    k = 1 if OPT["alt"] == "first" else 2
    while True:
        new = ALT.sub(lambda m: m.group(k), t)
        if new == t:
            break
        t = new
    if OPT["brace"] == "keep":
        t = t.replace("{", "").replace("}", "")
    else:
        t = re.sub(r"\{[^{}]*\}", "", t)
    t = t.replace("<->", ".").replace("<~>", ".")
    if OPT["tags"] == "strip":
        t = re.sub(r"<[^>]*>", "", t)
    parts = re.split(r"[.,]", t)
    if OPT["empty"] == "drop":
        parts = [x for x in parts if x != ""]
    return parts


def glyphs(tok):
    if OPT["glyph"] == "letters":
        return len(tok)
    return len(GLYPH.findall(tok))


def is_short(tok):
    g = glyphs(tok)
    return g <= 2 if OPT["short"] == "le2" else g < 2


def load(path):
    """Returns (records, eligible); records = all Cc loci in numeric folios."""
    recs, elig = 0, []
    under5 = nonplain = 0
    for ln, line in enumerate(read_lines(path), 1):
        m = LOCUS.match(line)
        if not m or m.group("sfx"):
            continue
        if m.group("type") != "C" or (OPT["kind"] == "Cc" and m.group("tr") != "c"):
            continue
        page = m.group("page")
        if not numeric_ok(page):
            continue
        recs += 1
        toks = tokens(m.group("text"))
        if len(toks) < 5:
            under5 += 1
            continue
        if not all(PLAIN.fullmatch(x) for x in toks):
            nonplain += 1
            continue
        flags = [1 if is_short(x) else 0 for x in toks]
        elig.append(dict(page=page, num=int(m.group("num")), line=ln, n=len(toks), k=sum(flags),
                         first=flags[0], last=flags[-1], last_tok=toks[-1], flags=flags))
    return recs, under5, nonplain, elig


def end_flag(r):
    return r["last"] if OPT["final"] == "last" else r["first"]


def law(loci, mult=1):
    d = {0: 1}
    for n, k in loci:
        a, b = n - k, mult * k
        new = {}
        for x, c in d.items():
            if a:
                new[x] = new.get(x, 0) + c * a
            if b:
                new[x + 1] = new.get(x + 1, 0) + c * b
        d = new
    return dict(sorted(d.items()))


def tail(d, x):
    return Fraction(sum(c for k, c in d.items() if k >= x), sum(d.values()))


def summarize(elig):
    nk = [(r["n"], r["k"]) for r in elig]
    d = law(nk)
    X = sum(end_flag(r) for r in elig)
    E = sum(Fraction(k, n) for n, k in nk)
    cut = next(x for x in sorted(d) if tail(d, x) <= Fraction(1, 20))
    d4 = law(nk, 4)
    d3 = law(nk, 3)
    return dict(loci=len(elig), pages=len(set(r["page"] for r in elig)),
                variable=sum(1 for n, k in nk if 0 < k < n), words=sum(n for n, k in nk), X=X, E=E,
                p=tail(d, X), cut=cut, size=tail(d, cut), power=tail(d4, cut), power3=tail(d3, cut),
                d=d, d4=d4)


def margins_hash(elig, mode):
    if mode == "locusstr":
        tup = sorted(((r["page"], str(r["num"])), 1, r["n"] - 1, r["k"]) for r in elig)
    else:
        tup = sorted(((r["page"], r["num"]), 1, r["n"] - 1, r["k"]) for r in elig)
    rep = repr(tuple(tup)) if mode == "tuple" else repr(tup)
    return hashlib.sha256(rep.encode("utf-8")).hexdigest()


def sample(rng, weights, n):
    xs = sorted(weights)
    tot = sum(weights.values())
    out = []
    for _ in range(n):
        if OPT["draw"] == "randrange":
            r = rng.randrange(tot)
        elif OPT["draw"] == "randint":
            r = rng.randint(1, tot) - 1
        else:
            r = int(rng.random() * tot)
        acc = 0
        for x in xs:
            acc += weights[x]
            if r < acc:
                out.append(x)
                break
    return out


def binom_below(p, n, lim):
    return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(lim))


def toy_checks(chk):
    lists = [fl for n in range(1, 5) for fl in itertools.product([0, 1], repeat=n)]
    bad = total = 0
    for a, b in itertools.product(lists, repeat=2):
        total += 1
        cnt = {}
        for ra in range(len(a)):
            for rb in range(len(b)):
                x = a[ra - 1] + b[rb - 1]
                cnt[x] = cnt.get(x, 0) + 1
        conv = law([(len(a), sum(a)), (len(b), sum(b))])
        bad += cnt != conv
    chk("toy-rotations-vs-convolution", bad == 0, "%d mismatches of %d pairs (ties, constant lists)" % (bad, total))
    swapped = sum(1 for fl in lists if fl[0] != fl[-1])
    chk("toy-swap-mutant-fails", swapped > 0, "first-token count differs from last-token count on %d of %d lists" % (swapped, len(lists)))
    ok = all(law([(len(fl), sum(fl))] * 3) == law([(len(fl), sum(fl))] * 3, 1) for fl in lists)
    chk("toy-multiplier-one", ok, "mult=1 leaves the null unchanged")


def run(data, out):
    res, checks, score, locirows = {}, [], [], []

    def chk(name, ok, detail):
        checks.append((name, "pass" if ok else "FAIL", detail))

    info = lambda name, detail: checks.append((name, "info", detail))
    loaded = {}
    for rd in ("ZL", "IT"):
        recs, u5, npl, elig = load(os.path.join(data, "ivtff", FILES[rd]))
        s = summarize(elig)
        loaded[rd] = (recs, u5, npl, elig)
        res[rd] = s
        c = CLAIM[rd]
        chk("%s-loci" % rd, s["loci"] == c["loci"], "got %d expect %d" % (s["loci"], c["loci"]))
        chk("%s-pages" % rd, s["pages"] == c["pages"], "got %d expect %d" % (s["pages"], c["pages"]))
        chk("%s-variable" % rd, s["variable"] == c["variable"], "got %d expect %d" % (s["variable"], c["variable"]))
        chk("%s-words" % rd, s["words"] == c["words"], "got %d expect %d" % (s["words"], c["words"]))
        chk("%s-X" % rd, s["X"] == c["X"], "got %d expect %d" % (s["X"], c["X"]))
        chk("%s-E" % rd, fmt(s["E"], 2) == c["E"], "got %s expect %s" % (fmt(s["E"], 2), c["E"]))
        chk("%s-upper-p" % rd, fmt(s["p"], 4) == c["p"], "got %s expect %s" % (fmt(s["p"], 4), c["p"]))
        chk("%s-cut" % rd, s["cut"] == c["cut"], "got %d expect %d" % (s["cut"], c["cut"]))
        chk("%s-size" % rd, fmt(s["size"], 5) == c["size"], "got %s expect %s" % (fmt(s["size"], 5), c["size"]))
        chk("%s-size<=.05" % rd, s["size"] <= Fraction(1, 20), "exact %s" % fmt(s["size"], 6))
        chk("%s-power" % rd, fmt(s["power"], 5) == c["power"], "got %s expect %s" % (fmt(s["power"], 5), c["power"]))
        chk("%s-power>=.80" % rd, s["power"] >= Fraction(4, 5), "exact %s" % fmt(s["power"], 6))
        info("%s-observed-p<=.05" % rd, "%s: observed p %s" % ("yes" if s["p"] <= Fraction(1, 20) else "no", fmt(s["p"], 6)))
        chk("%s-cc-records" % rd, recs == c["records"], "got %d expect %d (not decisive)" % (recs, c["records"]))
        chk("%s-under-five" % rd, u5 == c["under5"], "got %d expect %d (not decisive)" % (u5, c["under5"]))
        chk("%s-nonplain" % rd, npl == c["nonplain"], "got %d expect %d (not decisive)" % (npl, c["nonplain"]))
        h = margins_hash(elig, OPT["hash"])
        chk("%s-margins-sha256" % rd, h == HASHES[rd], h[:16] + " (not decisive)")
        for hm in CHOICES["hash"]:
            if hm != OPT["hash"]:
                hh = margins_hash(elig, hm)
                info("%s-margins-sha256-%s" % (rd, hm), "%s %s" % ("match" if hh == HASHES[rd] else "differs", hh[:16]))
        chk("%s-first-slot-short" % rd, sum(r["first"] for r in elig) == c["first"],
            "got %d expect %d at %s" % (sum(r["first"] for r in elig), c["first"],
                                        " ".join("%s.%d" % (r["page"], r["num"]) for r in elig if r["first"])))
        for r in elig:
            locirows.append([rd, r["page"], r["num"], "%s:%d" % (FILES[rd], r["line"]), r["n"], r["k"],
                             r["first"], r["last"], r["last_tok"]])
        pp = {}
        for r in elig:
            if end_flag(r):
                pp[r["page"]] = pp.get(r["page"], 0) + 1
        info("%s-short-endings-by-page" % rd, " ".join("%s:%d" % kv for kv in sorted(pp.items())))
        score.append([rd, s["loci"], s["pages"], s["variable"], s["words"], s["X"], fmt(s["E"], 4), fmt(s["p"], 6),
                      s["cut"], fmt(s["size"], 6), fmt(s["power"], 6)])
    # shared subset
    keys = {rd: {(r["page"], r["num"]): r for r in loaded[rd][3]} for rd in loaded}
    common = set(keys["ZL"]) & set(keys["IT"])
    for rd in ("ZL", "IT"):
        sub = [keys[rd][k] for k in sorted(common)]
        E = sum(Fraction(r["k"], r["n"]) for r in sub)
        got = (len(sub), sum(r["last"] for r in sub), fmt(E, 2), sum(r["first"] for r in sub))
        ex = CLAIM[rd]["shared"]
        chk("%s-shared-subset" % rd, got == ex, "got loci %d last %d E %s first %d; expect %d %d %s %d (not decisive)" % (got + ex))
    chk("f70r2-two-of-ZL-short-endings", sum(1 for r in loaded["ZL"][3] if r["page"] == "f70r2" and r["last"]) == 2,
        "got %d expect 2 (not decisive)" % sum(1 for r in loaded["ZL"][3] if r["page"] == "f70r2" and r["last"]))
    it_pages = [r["page"] for r in loaded["IT"][3] if r["last"]]
    chk("IT-short-endings-on-separate-pages", len(it_pages) == len(set(it_pages)),
        "%d endings on %d pages (not decisive)" % (len(it_pages), len(set(it_pages))))
    toy_checks(chk)
    # sampled calls
    rng = random.Random(937)
    for rd in ("ZL", "IT"):
        s = res[rd]
        d0 = s["d"]
        if OPT["weights"] == "hyper":
            d0 = {0: 1}
            for r in loaded[rd][3]:
                a, b = comb(r["n"] - 1, r["k"]), comb(r["n"] - 1, r["k"] - 1) if r["k"] else 0
                nd = {}
                for x, c in d0.items():
                    if a:
                        nd[x] = nd.get(x, 0) + c * a
                    if b:
                        nd[x + 1] = nd.get(x + 1, 0) + c * b
                d0 = nd
            d0 = dict(sorted(d0.items()))
        w4 = {x: c * 4 ** x for x, c in d0.items()}
        calls = []
        for w in (d0, w4):
            xs = sample(rng, w, 200)
            calls.append(sum(1 for x in xs if (x >= s["cut"] if OPT["call"] == "ge" else x > s["cut"])))
        ex = CLAIM[rd]["calls"]
        chk("%s-sampled-null-calls" % rd, calls[0] == ex[0], "got %d expect %d (not decisive; draw weight scale, see unstated.csv)" % (calls[0], ex[0]))
        chk("%s-sampled-plant-calls" % rd, calls[1] == ex[1], "got %d expect %d (not decisive; draw weight scale, see unstated.csv)" % (calls[1], ex[1]))
        chk("%s-gate-null<=16" % rd, calls[0] <= 16, "got %d" % calls[0])
        chk("%s-gate-plant>=160" % rd, calls[1] >= 160, "got %d" % calls[1])
        b4 = binom_below(s["power"], 200, 160)
        b3 = binom_below(s["power3"], 200, 160)
        info("%s-binomial-miss-4x-3x" % rd, "P(plant calls<160) at 4x %.4f%%, at 3x %.1f%%" % (float(b4) * 100, float(b3) * 100))
    chk("ZL-3x-miss-chance", abs(float(binom_below(res["ZL"]["power3"], 200, 160)) - 0.328) < 0.0005,
        "got %.4f expect .328 (not decisive)" % float(binom_below(res["ZL"]["power3"], 200, 160)))
    chk("both-4x-miss-below-1pct", all(binom_below(res[r]["power"], 200, 160) < Fraction(1, 100) for r in res),
        "ZL %.5f IT %.5f (not decisive)" % (float(binom_below(res["ZL"]["power"], 200, 160)),
                                            float(binom_below(res["IT"]["power"], 200, 160))))
    if out:
        os.makedirs(out, exist_ok=True)

        def wr(name, head, rows):
            with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh, lineterminator="\n")
                w.writerow(head)
                w.writerows(rows)

        wr("loci.csv", ["reading", "page", "locus", "file_line", "tokens", "short", "first_short", "last_short", "last_token"], locirows)
        wr("score.csv", ["reading", "loci", "pages", "variable", "words", "X", "E", "upper_p", "cut", "size", "power4"], score)
        wr("checks.csv", ["check", "result", "detail"], checks)
    return checks, score


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sweep = False
    for a in sys.argv[1:]:
        if a == "--sweep":
            sweep = True
        elif a.startswith("--unstated="):
            k, v = a[len("--unstated="):].split("=")
            assert k in OPT and v in CHOICES[k], a
            OPT[k] = v
    data, out = args[0], args[1]
    if not sweep:
        checks, score = run(data, out)
        for c in checks:
            if c[1] == "FAIL":
                print(*c, sep="\t")
        print("score:", score)
        return
    base = dict(OPT)
    rows = []
    for key, vals in CHOICES.items():
        for v in vals:
            OPT.clear()
            OPT.update(base)
            OPT[key] = v
            try:
                checks, score = run(data, None)
            except StopIteration:
                rows.append([key, v, "default" if v == base[key] else "variant", "n/a", "no cut reaches .05", ""])
                continue
            fails = [c[0] for c in checks if c[1] == "FAIL"]
            rows.append([key, v, "default" if v == base[key] else "variant", len(fails), " ".join(fails[:6]),
                         " ".join("%s:%s/%s/%s/%s" % (s[0], s[1], s[4], s[5], s[7]) for s in score)])
    OPT.clear()
    OPT.update(base)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "unstated.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "value", "kind", "failing_checks", "first_failures", "reading:loci/words/X/p"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
