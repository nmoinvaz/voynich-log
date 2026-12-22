"""T952: independent recount of T934 (paragraph line phase). Standard library only.

usage: t952_recount.py DATA_DIR OUT_DIR [--unstated=KEY=VAL ...] [--sweep]
DATA_DIR holds ivtff/ZL3b-n.txt and ivtff/IT2a-n.txt. Writes pages.csv, score.csv, checks.csv in OUT_DIR
(with --sweep, unstated.csv). Reads no T934 or T784 output.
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

OPT = {"page": "last", "ltype": "P", "comment": "strip", "numeric": "rv1", "end": "dollar",
       "orphan": "skip", "hl": "strict", "hash": "list", "draw": "randrange", "call": "ge"}
CHOICES = {"page": ["last", "locus"], "ltype": ["P", "any"], "comment": ["strip", "keep"],
           "numeric": ["rv1", "rv", "notRos"], "end": ["dollar", "start"], "orphan": ["skip", "attach"],
           "hl": ["strict", "any"], "hash": ["list", "tuple", "variable"],
           "draw": ["randrange", "randint", "float"], "call": ["ge", "gt"]}
HASHES = {"ZL": "536b0e91f79e96cb86c7c993352697ef0d01ac43d05ba604d0c4aef0a115070b",
          "IT": "7148c434b28469a1d4f800fa9afedfbc9cad6e3a7b11c44ea42fea9f174c6b0d"}
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
# decisive numbers from T934's README and the #537 table
CLAIM = {"ZL": dict(pages=48, variable=40, starts=264, X=135, E="134.57", p="0.5038", crit=148,
                    size="0.042948", power="0.895780", calls=(9, 185)),
         "IT": dict(pages=56, variable=43, starts=281, X=146, E="144.04", p="0.4267", crit=158,
                    size="0.042112", power="0.908494", calls=(7, 181))}
BESIDE = {("ZL", "Q20"): (22, 206, 102, "103.61", "0.6200"), ("ZL", "other"): (26, 58, 33, "30.97", "0.3186"),
          ("IT", "Q20"): (22, 210, 107, "106.14", "0.4797"), ("IT", "other"): (34, 71, 39, "37.90", "0.4372")}

HEAD = re.compile(r"^<(?P<page>f[^>.,\s]+)>\s+<!(?P<meta>.*)>")
LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s?(?P<text>.*)$")


def fmt(fr, nd=6):
    """Fraction to a decimal string with nd places, rounded half up."""
    sc = 10 ** nd
    n = (fr.numerator * sc * 2 + fr.denominator) // (fr.denominator * 2)
    return "%d.%0*d" % (n // sc, nd, n % sc)


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def load_pages(path):
    pages, cur, order = {}, None, []
    for ln, line in enumerate(read_lines(path), 1):
        if not line or line.startswith("#"):
            continue
        m = HEAD.match(line)
        if m:
            meta = m.group("meta")
            g = lambda k: (re.search(r"\$%s=(\S)" % k, meta) or [None, None])[1]
            cur = m.group("page")
            pages[cur] = dict(H=g("H"), L=g("L"), Q=g("Q"), first=ln, lines=[])
            order.append(cur)
            continue
        m = LOCUS.match(line)
        if not m or cur is None:
            continue
        if OPT["page"] == "locus" and m.group("page") != cur:
            continue
        if OPT["ltype"] == "P" and m.group("type") != "P":
            continue
        if m.group("sfx"):
            continue
        pages[cur]["lines"].append((ln, m.group("text")))
    return pages, order


def paragraphs(lines):
    """Paragraph = list of (file_line, text); returns list of paragraphs (each a list)."""
    out, cur, closed = [], None, False
    for ln, text in lines:
        probe = re.sub(r"<![^>]*>", "", text) if OPT["comment"] == "strip" else text
        if probe.lstrip().startswith("<%>"):
            if cur:
                out.append(cur)
            cur, closed = [], False
        elif cur is None or closed:
            if OPT["orphan"] == "attach" and out and closed:
                out[-1].append((ln, text))
            continue
        cur.append((ln, text))
        if OPT["end"] == "dollar" and "<$>" in text:
            out.append(cur)
            cur, closed = None, True
    if cur:
        out.append(cur)
    return out


def select(pages, order):
    keep = {}
    for p in order:
        pg = pages[p]
        if OPT["numeric"] == "rv1" and not re.fullmatch(r"f[0-9]+[rv][0-9]?", p):
            continue
        if OPT["numeric"] == "rv" and not re.fullmatch(r"f[0-9]+[rv]", p):
            continue
        if OPT["numeric"] == "notRos" and p == "fRos":
            continue
        if OPT["hl"] == "strict" and not (pg["H"] is not None and pg["H"] in "12345" and pg["L"] in ("A", "B")):
            continue
        if OPT["hl"] == "any" and pg["H"] is None:
            continue
        paras = paragraphs(pg["lines"])
        if len(paras) < 4:
            continue
        keep[p] = dict(pg, paras=paras, lens=[len(q) for q in paras])
    return keep


# ---------- page laws ----------
def law_dp(f, m, O):
    """Distribution of X over the C(m,O) parity orderings; f = first length mod 2."""
    E = m - O
    dp = {(0, 0): {0: 1}}
    for j in range(0, m):
        nxt = {}
        for (k, e), d in dp.items():
            if k + e != j:
                continue
            for dk, de in ((1, 0), (0, 1)):
                k2, e2 = k + dk, e + de
                if k2 > O or e2 > E:
                    continue
                add = 1 if (1 <= j + 1 <= m - 1 and (f + k2) % 2 == 0) else 0
                tgt = nxt.setdefault((k2, e2), {})
                for x, c in d.items():
                    tgt[x + add] = tgt.get(x + add, 0) + c
        dp = {kk: v for kk, v in dp.items() if kk[0] + kk[1] != j}
        dp.update(nxt)
    return dict(sorted(dp[(O, E)].items()))


def law_gap(f, m, O):
    """Same law from gap compositions of the even lengths around the odd ones."""
    E = m - O
    state = {0: {0: 1}}
    for k in range(O + 1):
        new = {}
        for used, d in state.items():
            for g in range(0, E - used + 1):
                c = g + (1 if k >= 1 else 0) - (1 if k == O else 0)
                gain = c if (f + k) % 2 == 0 else 0
                tgt = new.setdefault(used + g, {})
                for x, cnt in d.items():
                    tgt[x + gain] = tgt.get(x + gain, 0) + cnt
        state = new
    return dict(sorted(state[E].items()))


def convolve(a, b):
    out = {}
    for x, ca in a.items():
        for y, cb in b.items():
            out[x + y] = out.get(x + y, 0) + ca * cb
    return out


def x_prefix(lens, last_included=False):
    n = len(lens)
    tot, x = lens[0], 0
    hi = n if last_included else n - 1
    for i in range(3, hi + 1):
        tot_before = sum(lens[: i - 1])
        if tot_before % 2 == 0:
            x += 1
    return x


def x_numbered(paras):
    """Number the page's paragraph lines from one; count starts 3..n-1 whose line number is odd."""
    x, num = 0, 0
    n = len(paras)
    for i, q in enumerate(paras, 1):
        if 3 <= i <= n - 1 and (num + 1) % 2 == 1:
            x += 1
        num += len(q)
    return x


def x_mutant(paras):
    x, num = 0, 0
    n = len(paras)
    for i, q in enumerate(paras, 1):
        if 3 <= i <= n and (num + 1) % 2 == 1:
            x += 1
        num += len(q)
    return x


def brute_law(first, interior, last):
    """X distribution over distinct interior orderings, weighted by parity ordering (uniform over perms)."""
    cnt, tot = {}, 0
    for perm in itertools.permutations(interior):
        lens = [first] + list(perm) + [last]
        x = x_prefix(lens)
        cnt[x] = cnt.get(x, 0) + 1
        tot += 1
    return {x: Fraction(c, tot) for x, c in sorted(cnt.items())}


def norm(d):
    t = sum(d.values())
    return {x: Fraction(c, t) for x, c in sorted(d.items())}


def tail(dist, x):
    return Fraction(sum(c for k, c in dist.items() if k >= x), sum(dist.values()))


def analyze(sel):
    rows, dist = [], {0: 1}
    starts = 0
    Esum = Fraction(0)
    for p, pg in sel.items():
        lens = pg["lens"]
        n = len(lens)
        m = n - 2
        inter = lens[1:-1]
        O = sum(v % 2 for v in inter)
        f = lens[0] % 2
        law = law_dp(f, m, O)
        law2 = law_gap(f, m, O)
        tot = sum(law.values())
        E = Fraction(sum(x * c for x, c in law.items()), tot)
        xo = x_numbered(pg["paras"])
        rows.append(dict(page=p, H=pg["H"], L=pg["L"], Q=pg["Q"], n=n, lens=" ".join(map(str, lens)),
                         f=f, m=m, odd=O, starts=m - 1, X=xo, Xprefix=x_prefix(lens), E=E,
                         variable=len(law) > 1, agree=(law == law2), line=pg["first"]))
        starts += m - 1
        Esum += E
        dist = convolve(dist, law)
    return rows, dist, starts, Esum


def summarize(rows, dist, starts, Esum):
    X = sum(r["X"] for r in rows)
    tot = sum(dist.values())
    pval = tail(dist, X)
    crit = next(x for x in sorted(dist) if tail(dist, x) <= Fraction(1, 20))
    size = tail(dist, crit)
    xmax = max(dist)
    pw = {x: c * 3 ** x * 2 ** (xmax - x) for x, c in dist.items()}
    power = Fraction(sum(c for x, c in pw.items() if x >= crit), sum(pw.values()))
    return dict(pages=len(rows), variable=sum(r["variable"] for r in rows), starts=starts, X=X, E=Esum,
                p=pval, crit=crit, size=size, power=power, pw=pw, tot=tot, xmax=xmax)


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


def group_stats(rows, q20):
    sub = [r for r in rows if (r["Q"] == "T") == q20]
    dist = {0: 1}
    Es = Fraction(0)
    for r in sub:
        lens = [int(v) for v in r["lens"].split()]
        dist = convolve(dist, law_dp(r["f"], r["m"], r["odd"]))
        Es += r["E"]
    X = sum(r["X"] for r in sub)
    return len(sub), sum(r["starts"] for r in sub), X, Es, tail(dist, X)


def margins_hash(rows, mode):
    tup = sorted((r["page"], r["f"], r["m"], r["odd"]) for r in rows if mode != "variable" or r["variable"])
    rep = repr(tuple(tup)) if mode == "tuple" else repr(tup)
    return hashlib.sha256(rep.encode("utf-8")).hexdigest()


def toy_checks(chk):
    ok_dp = ok_gap = 0
    total = 0
    for m in range(2, 7):
        for inter in itertools.combinations_with_replacement([1, 2, 3, 4], m):
            for first in (1, 2):
                for last in (1, 2):
                    total += 1
                    br = brute_law(first, list(inter), last)
                    O = sum(v % 2 for v in inter)
                    f = first % 2
                    ok_dp += norm(law_dp(f, m, O)) == br
                    ok_gap += norm(law_gap(f, m, O)) == br
    chk("toy-dp-vs-permutations", ok_dp == total, "%d of %d cases (ties, all-even, both first parities)" % (ok_dp, total))
    chk("toy-gap-vs-permutations", ok_gap == total, "%d of %d cases" % (ok_gap, total))
    # numbered counter against prefix counter on the toys
    bad = 0
    for lens in itertools.product([1, 2, 3], repeat=5):
        paras = [[0] * v for v in lens]
        bad += x_numbered(paras) != x_prefix(list(lens))
    chk("toy-numbered-vs-prefix", bad == 0, "%d mismatches of 243 length lists" % bad)
    # mutant counting the last start must disagree with the exhaustive law
    mism = 0
    for lens in itertools.product([1, 2, 3], repeat=5):
        paras = [[0] * v for v in lens]
        mism += x_mutant(paras) != x_prefix(list(lens))
    chk("toy-index-mutant-fails", mism > 0, "mutant disagrees on %d of 243 length lists" % mism)


def run(data, out, sweep_row=False):
    res, checks, score, pagerows = {}, [], [], []

    def chk(name, ok, detail):
        checks.append((name, "pass" if ok else "FAIL", detail))

    loaded = {}
    for rd in ("ZL", "IT"):
        path = os.path.join(data, "ivtff", FILES[rd])
        pages, order = load_pages(path)
        sel = select(pages, order)
        loaded[rd] = (path, sel)
        rows, dist, starts, Esum = analyze(sel)
        s = summarize(rows, dist, starts, Esum)
        res[rd] = (rows, dist, s)
        c = CLAIM[rd]
        chk("%s-pages" % rd, s["pages"] == c["pages"], "got %d expect %d" % (s["pages"], c["pages"]))
        chk("%s-variable-pages" % rd, s["variable"] == c["variable"], "got %d expect %d" % (s["variable"], c["variable"]))
        chk("%s-starts" % rd, s["starts"] == c["starts"], "got %d expect %d" % (s["starts"], c["starts"]))
        chk("%s-X" % rd, s["X"] == c["X"], "got %d expect %d" % (s["X"], c["X"]))
        chk("%s-X-prefix-vs-numbered" % rd, sum(r["Xprefix"] for r in rows) == s["X"],
            "prefix %d numbered %d" % (sum(r["Xprefix"] for r in rows), s["X"]))
        chk("%s-E" % rd, fmt(s["E"], 2) == c["E"], "got %s expect %s" % (fmt(s["E"], 2), c["E"]))
        chk("%s-upper-p" % rd, fmt(s["p"], 4) == c["p"], "got %s expect %s" % (fmt(s["p"], 4), c["p"]))
        chk("%s-critical-X" % rd, s["crit"] == c["crit"], "got %d expect %d" % (s["crit"], c["crit"]))
        chk("%s-size" % rd, fmt(s["size"], 6) == c["size"], "got %s expect %s" % (fmt(s["size"], 6), c["size"]))
        chk("%s-size<=.05" % rd, s["size"] <= Fraction(1, 20), "exact %s" % fmt(s["size"], 6))
        chk("%s-power" % rd, fmt(s["power"], 6) == c["power"], "got %s expect %s" % (fmt(s["power"], 6), c["power"]))
        chk("%s-power>=.80" % rd, s["power"] >= Fraction(4, 5), "exact %s" % fmt(s["power"], 6))
        checks.append(("%s-observed-p<=.05" % rd, "info", "%s: observed p %s" % ("yes" if s["p"] <= Fraction(1, 20) else "no", fmt(s["p"], 6))))
        dis = [r for r in rows if not r["agree"]]
        chk("%s-page-law-dp-vs-gap" % rd, not dis, "%d pages disagree%s" % (
            len(dis), "".join(" %s:%d" % (os.path.basename(path), r["line"]) for r in dis)))
        for hm in ("list", "tuple", "variable"):
            h = margins_hash(rows, hm)
            (chk("%s-margins-sha256" % rd, h == HASHES[rd], h[:16]) if hm == OPT["hash"] else checks.append(("%s-margins-sha256-%s" % (rd, hm), "info", "%s %s" % ("match" if h == HASHES[rd] else "differs", h[:16]))))
        for q20, tag in ((True, "Q20"), (False, "other")):
            n, st, X, Eg, pv = group_stats(rows, q20)
            ex = BESIDE[(rd, tag)]
            chk("%s-%s-group" % (rd, tag), (n, st, X, fmt(Eg, 2), fmt(pv, 4)) == (ex[0], ex[1], ex[2], ex[3], ex[4]),
                "got pages %d starts %d X %d E %s p %s; expect %d %d %d %s %s" % (n, st, X, fmt(Eg, 2), fmt(pv, 4), *ex))
        for r in rows:
            pagerows.append([rd, r["page"], r["H"], r["L"], r["Q"], r["n"], r["lens"], r["f"], r["m"], r["odd"],
                             r["starts"], r["X"], fmt(r["E"], 4), int(r["variable"]),
                             "%s:%d" % (FILES[rd], r["line"])])
        score.append([rd, s["pages"], s["variable"], s["starts"], s["X"], fmt(s["E"], 4), fmt(s["p"], 6),
                      s["crit"], fmt(s["size"], 6), fmt(s["power"], 6)])
    # page inventory between readings
    zl, it = set(res["ZL"][0] and [r["page"] for r in res["ZL"][0]]), set(r["page"] for r in res["IT"][0])
    chk("ZL-pages-all-in-IT", zl <= it, "%d ZL pages not in IT: %s" % (len(zl - it), " ".join(sorted(zl - it))))
    zn = {r["page"]: r["n"] for r in res["ZL"][0]}
    inn = {r["page"]: r["n"] for r in res["IT"][0]}
    diff = [p for p in zl & it if zn[p] != inn[p]]
    chk("shared-pages-differing-paragraph-count", len(diff) == 18, "got %d expect 18" % len(diff))
    chk("IT-only-pages", len(it - zl) == 8, "got %d expect 8" % len(it - zl))
    # toys
    toy_checks(chk)
    # sampled calls
    rng = random.Random(934)
    for rd in ("ZL", "IT"):
        rows, dist, s = res[rd]
        for arm, w in (("null", dist), ("plant", s["pw"])):
            xs = sample(rng, w, 200)
            if OPT["call"] == "ge":
                calls = sum(1 for x in xs if x >= s["crit"])
            else:
                calls = sum(1 for x in xs if x > s["crit"])
            res[rd] = res[rd] + (calls,) if arm == "null" else res[rd] + (calls,)
        nc, pc = res[rd][3], res[rd][4]
        ex = CLAIM[rd]["calls"]
        chk("%s-sampled-null-calls" % rd, nc == ex[0], "got %d expect %d (not decisive)" % (nc, ex[0]))
        chk("%s-sampled-plant-calls" % rd, pc == ex[1], "got %d expect %d (not decisive)" % (pc, ex[1]))
        chk("%s-gate-null<=16" % rd, nc <= 16, "got %d" % nc)
        chk("%s-gate-plant>=160" % rd, pc >= 160, "got %d" % pc)
    if out:
        os.makedirs(out, exist_ok=True)

        def wr(name, head, rows):
            with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh, lineterminator="\n")
                w.writerow(head)
                w.writerows(rows)

        wr("pages.csv", ["reading", "page", "H", "L", "Q", "paragraphs", "lengths", "first_mod2", "interior",
                         "interior_odd", "starts", "X", "E", "variable", "first_line"], pagerows)
        wr("score.csv", ["reading", "pages", "variable", "starts", "X", "E", "upper_p", "critical_X", "size", "power"], score)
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
            checks, score = run(data, None)
            fails = [c[0] for c in checks if c[1] == "FAIL"]
            rows.append([key, v, "default" if v == base[key] else "variant", len(fails), " ".join(fails[:6]),
                         " ".join("%s:%s/%s/%s/%s" % (s[0], s[1], s[3], s[4], s[6]) for s in score)])
    OPT.clear()
    OPT.update(base)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "unstated.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "value", "kind", "failing_checks", "first_failures", "reading:pages/starts/X/p"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
