"""T914: independent recount of T888 (p/f heads of long paragraphs). Standard library only.

usage: t914_recount.py DATA_DIR OUT_DIR [--unstated=KEY=VAL]
Reads results/t888 and results/t760 tables only to compare.
"""
import csv
import hashlib
import os
import re
import sys
from fractions import Fraction
from math import comb

HASHES = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
OPT = {"end": "dollar", "lang": "own", "numeric": "notRos", "suffix": "no", "comment": "strip",
       "alt": "first", "rare": "N", "probe": "strip", "hand": "strip"}
RARE = {132, 133, 156, 159, 176, 177, 180, 181, 183, 199, 216}
LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s*(?P<text>.*)$")
PAGEH = re.compile(r"^<(?P<page>f[^>.,\s]+)>\s+<!(?P<meta>.*)>")
BENCH = ("cph", "cth", "ckh", "cfh")


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def head_class(text):
    """Class of the first word's first glyph, or None for no class ('?')."""
    t = text.replace("<%>", "")
    if OPT["comment"] == "strip":
        t = re.sub(r"<![^>]*>", "", t)
    if OPT["hand"] == "strip":
        t = re.sub(r"<@[^>]*>", "", t)
    t = t.replace("<->", " ").replace("<~>", " ").replace("<$>", "")
    pat = re.compile(r"\[([^\[\]:]*(?:\{[^{}]*\}[^\[\]:]*)*):([^\[\]]*)\]")
    k = 1 if OPT["alt"] == "first" else 2
    while True:
        new = pat.sub(lambda m: m.group(k), t)
        if new == t:
            break
        t = new
    t = re.sub(r"\{([^{}]*)\}", r"\1", t).lstrip(" .,")
    if not t:
        return None
    if t[:3] in BENCH:
        return "G"
    if t[0] in "pftk":
        return t[0]
    if t[0] == "?":
        return None
    m = re.match(r"@(\d+);", t)
    if m and OPT["rare"] == "G" and int(m.group(1)) in RARE:
        return "G"
    return "N"


def load(path):
    """Returns pages: dict page -> dict(L, Q, lines=[(file_line, text)])."""
    pages, cur = {}, None
    for ln, line in enumerate(read_lines(path), 1):
        if not line or line.startswith("#"):
            continue
        m = PAGEH.match(line)
        if m:
            meta = m.group("meta")
            lm, qm = re.search(r"\$L=(\S)", meta), re.search(r"\$Q=(\S)", meta)
            cur = m.group("page")
            pages[cur] = dict(L=lm.group(1) if lm else None, Q=qm.group(1) if qm else None, lines=[])
            continue
        m = LOCUS.match(line)
        if not m or cur is None:
            continue
        if m.group("page") != cur:
            continue
        if m.group("type") != "P":
            continue
        if m.group("sfx") and OPT["suffix"] == "no":
            continue
        pages[cur]["lines"].append((ln, m.group("text")))
    return pages


def paragraphs(lines):
    """List of (start_file_line, length, class)."""
    out, cur = [], None
    for ln, text in lines:
        probe = re.sub(r"<![^>]*>", "", text) if OPT["probe"] == "strip" else text
        if probe.lstrip().startswith("<%>"):
            if cur:
                out.append(cur)
            cur = [ln, 0, head_class(text)]
        if cur:
            cur[1] += 1
            if OPT["end"] == "dollar" and "<$>" in text:
                out.append(cur)
                cur = None
    if cur:
        out.append(cur)
    return [tuple(c) for c in out]


def poly(strata, tilt=1):
    dist = {0: 1}
    for L, O, pf in strata:
        w = {x: comb(L, x) * comb(O, pf - x) * tilt ** x
             for x in range(max(0, pf - O), min(L, pf) + 1)}
        new = {}
        for a, ca in dist.items():
            for b, cb in w.items():
                new[a + b] = new.get(a + b, 0) + ca * cb
        dist = new
    return dist


def tail(dist, x):
    return Fraction(sum(c for k, c in dist.items() if k >= x), sum(dist.values()))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for a in sys.argv[1:]:
        if a.startswith("--unstated="):
            k, v = a[len("--unstated="):].split("=")
            OPT[k] = v
    data, out = args[0], args[1]
    res = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
    os.makedirs(out, exist_ok=True)
    checks = []

    def chk(name, ok, detail):
        checks.append((name, "pass" if ok else "FAIL", detail))

    loaded = {}
    for rd, fn in (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        p = os.path.join(data, "ivtff", fn)
        got = hashlib.sha256(open(p, "rb").read()).hexdigest()
        chk("sha256 " + fn, got == HASHES[fn], got)
        loaded[rd] = load(p)
    zl_q = {pg: v["Q"] for pg, v in loaded["ZL"].items()}
    zl_l = {pg: v["L"] for pg, v in loaded["ZL"].items()}

    def numeric(pg):
        if OPT["numeric"] == "notRos":
            return pg != "fRos"
        return re.fullmatch(r"f\d+[rv]\d*", pg) is not None

    # head census for T760 comparison
    census = {}
    rows, margins = [], {}
    for rd in ("ZL", "IT2a"):
        pg_rows = {}
        for pg, v in loaded[rd].items():
            lang = v["L"] if (rd == "ZL" or OPT["lang"] == "own") else zl_l.get(pg)
            if not numeric(pg) or lang not in ("A", "B"):
                continue
            paras = paragraphs(v["lines"])
            c = census.setdefault((rd, lang), dict(pages=0, heads=0, unread=0))
            if paras:
                c["pages"] += 1
            c["heads"] += len(paras)
            c["unread"] += sum(1 for q in paras if q[2] is None)
            keep = [q for q in paras[1:] if q[2] in ("p", "f", "k", "t")]
            if len(keep) < 2:
                continue
            mean = Fraction(sum(q[1] for q in keep), len(keep))
            pg_rows[pg] = [(q[1] > mean, q[2] in ("p", "f"), q[0]) for q in keep]
        for arm in ("all", "no20"):
            sel = {pg: r for pg, r in pg_rows.items() if arm == "all" or zl_q.get(pg) != "T"}
            long_n = sum(1 for r in sel.values() for x in r if x[0])
            rest_n = sum(1 for r in sel.values() for x in r if not x[0])
            pf = sum(1 for r in sel.values() for x in r if x[1])
            lpf = sum(1 for r in sel.values() for x in r if x[0] and x[1])
            strata, exp, tup, fixed, alltup = [], Fraction(0), [], 0, []
            for pg in sorted(sel):
                r = sel[pg]
                n = len(r)
                L = sum(1 for x in r if x[0])
                F = sum(1 for x in r if x[1])
                exp += Fraction(L * F, n)
                alltup.append((pg, L, n - L, F))
                if 0 < L < n and 0 < F < n:
                    strata.append((L, n - L, F))
                    tup.append((pg, L, n - L, F))
                else:
                    fixed += sum(1 for x in r if x[0] and x[1])
            dist = poly(strata)
            p = tail(dist, lpf - fixed)
            rows.append(dict(reading=rd, arm=arm, pages=len(sel), long=long_n, rest=rest_n, pf=pf,
                             long_pf=lpf, rest_pf=pf - lpf, expected=float(exp), upper_p=float(p),
                             strata=strata, tup=tup, fixed=fixed, alltup=alltup))
    with open(os.path.join(out, "score.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        cols = ["reading", "arm", "pages", "long", "rest", "pf", "long_pf", "rest_pf", "expected", "upper_p"]
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols[:8]] + ["%.6f" % r["expected"], "%.10g" % r["upper_p"]])

    # compare score.csv
    refs = {}
    with open(os.path.join(res, "t888", "score.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            refs[(r["reading"], r["arm"])] = r
    for r in rows:
        rr = refs[(r["reading"], r["arm"])]
        tag = f"{r['reading']} {r['arm']}"
        for c in ("pages", "long", "rest", "pf", "long_pf", "rest_pf"):
            chk(f"{tag} {c}", str(r[c]) == rr[c], f"here {r[c]} t888 {rr[c]}")
        chk(f"{tag} expected", "%.2f" % r["expected"] == "%.2f" % float(rr["expected"]),
            f"here {r['expected']:.6f} t888 {rr['expected']}")
        chk(f"{tag} upper_p", "%.3g" % r["upper_p"] == "%.3g" % float(rr["upper_p"]),
            f"here {r['upper_p']:.10g} t888 {rr['upper_p']}")
        chk(f"{tag} expected exact", "%.6f" % r["expected"] == rr["expected"] or
            abs(r["expected"] - float(rr["expected"])) < 5e-7, f"here {r['expected']:.6f} t888 {rr['expected']}")
        chk(f"{tag} upper_p exact", "%.10g" % r["upper_p"] == "%.10g" % float(rr["upper_p"]),
            f"here {r['upper_p']:.10g} t888 {rr['upper_p']}")

    # coverage, margins, gate (all arm)
    cov = {}
    with open(os.path.join(res, "t888", "coverage.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            cov[r["reading"]] = r
    mref = {}
    with open(os.path.join(res, "t888", "margins.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            mref.setdefault(r["reading"], {})[r["page"]] = (int(r["long"]), int(r["other"]), int(r["pf"]))
    gate = {}
    with open(os.path.join(res, "t888", "gate.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            gate[(r["reading"], r["odds"])] = r
    for r in rows:
        if r["arm"] != "all":
            continue
        rd = r["reading"]
        chk(f"{rd} coverage pages", str(r["pages"]) == cov[rd]["pages"], f"here {r['pages']} t888 {cov[rd]['pages']}")
        chk(f"{rd} coverage variable", str(len(r["tup"])) == cov[rd]["variable"],
            f"here {len(r['tup'])} t888 {cov[rd]['variable']}")
        mine = {t[0]: t[1:] for t in r["alltup"]}
        bad = sorted(set(mine) ^ set(mref[rd])) + sorted(k for k in mine if k in mref[rd] and mine[k] != mref[rd][k])
        chk(f"{rd} margins page by page", not bad, f"{len(bad)} differ " + " ".join(bad[:8]))
        d0, d2 = poly(r["strata"]), poly(r["strata"], 2)
        cut = min(x for x in sorted(d0) if tail(d0, x) <= Fraction(5, 100))
        fx = r["fixed"]
        for odds, val in (("1", tail(d0, cut)), ("2", tail(d2, cut))):
            pass
        cut += fx
        for odds, val in (("1", tail(d0, cut - fx)), ("2", tail(d2, cut - fx))):
            g = gate[(rd, odds)]
            chk(f"gate {rd} odds {odds} cutoff", int(g["cutoff"]) == cut, f"here {cut} t888 {g['cutoff']}")
            chk(f"gate {rd} odds {odds} exact", abs(float(val) - float(g["exact_probability"])) < 5e-11,
                f"here {float(val):.10f} t888 {g['exact_probability']}")
        # margin hash, forms tried
        want = {"ZL": "3a954233c40dba08efcf16d2d562a5de180655ee3424bd1906b188ccdb9933f7",
                "IT2a": "5def87c79928e99b91c5699aeb151cab76831aaa1812e5841aa9e38dd22a977c"}[rd]
        forms = {"all pages (page,long,other,pf)": sorted(r["alltup"]),
                 "variable pages (page,long,other,pf)": sorted(r["tup"])}
        hit = [k for k, v in forms.items() if hashlib.sha256(repr(v).encode("utf-8")).hexdigest() == want]
        chk(f"{rd} margin hash", bool(hit), hit[0] if hit else "no form matched")

    # T760 census
    t760 = {("ZL", "A"): (114, 234, 0), ("ZL", "B"): (82, 475, 0),
            ("IT2a", "A"): (114, 253, 2), ("IT2a", "B"): (82, 491, 0)}
    for key, want in t760.items():
        c = census.get(key, dict(pages=0, heads=0, unread=0))
        chk(f"t760 census {key[0]} {key[1]}", (c["pages"], c["heads"], c["unread"]) == want,
            f"here pages {c['pages']} heads {c['heads']} unreadable {c['unread']} t760 {want}")

    # toy: convolution vs enumeration
    import itertools
    toy = [(2, 2, 2), (1, 3, 2)]
    for x in range(0, 4):
        ways = tot = 0
        stacks = [[sum(1 for i in c if i < L) for c in itertools.combinations(range(L + O), F)]
                  for L, O, F in toy]
        for combo in itertools.product(*stacks):
            tot += 1
            ways += sum(combo) >= x
        chk(f"toy tail x={x}", tail(poly(toy), x) == Fraction(ways, tot), f"{ways}/{tot}")

    with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["check", "result", "detail"])
        w.writerows(checks)
    print(f"{len(checks)} checks, {sum(1 for c in checks if c[1] == 'FAIL')} fail; {OPT}")


main()
