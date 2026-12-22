"""T911: independent recount of T900 (a lone ? at word edges). Standard library only.

usage: t911_recount.py DATA_DIR OUT_DIR [--unstated=KEY=VAL]
Reads results/t900 tables only to compare.
"""
import csv
import hashlib
import os
import re
import sys
from fractions import Fraction

HASHES = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
OPT = {"comma": "split", "drawing": "split", "types": "P", "suffix": "no", "alt": "first",
       "brace": "keep", "bench": "yes", "dup": "all", "numeric": "notRos"}

LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s*(?P<text>.*)$")
BENCH = ("cth", "ckh", "cph", "cfh")


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def tokens(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "")
    d = " " if OPT["drawing"] == "split" else ""
    text = text.replace("<->", d).replace("<~>", d)
    pat = re.compile(r"\[([^\[\]:]*(?:\{[^{}]*\}[^\[\]:]*)*):([^\[\]]*)\]")
    k = 1 if OPT["alt"] == "first" else 2
    while True:
        new = pat.sub(lambda m: m.group(k), text)
        if new == text:
            break
        text = new
    if OPT["brace"] == "keep":
        text = re.sub(r"\{([^{}]*)\}", r"\1", text)
    seps = ".," if OPT["comma"] == "split" else "."
    out, cur = [], []
    for ch in text:
        if ch in seps or ch == " ":
            out.append("".join(cur)); cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return [t for t in out if t]


def glyph_count(run):
    n, i = 0, 0
    while i < len(run):
        if OPT["bench"] == "yes" and run[i:i + 3] in BENCH:
            i += 3
        elif run[i:i + 2] in ("ch", "sh"):
            i += 2
        else:
            i += 1
        n += 1
    return n


def load(path):
    """Words with exactly one ? and >= 3 glyphs: (page, lineno, token, left, right)."""
    words, seen = [], {}
    nloci = 0
    for ln, line in enumerate(read_lines(path), 1):
        if not line or line.startswith("#"):
            continue
        m = LOCUS.match(line)
        if not m:
            continue
        if OPT["types"] == "P" and m.group("type") != "P":
            continue
        if m.group("sfx") and OPT["suffix"] == "no":
            continue
        nloci += 1
        key = (m.group("page"), m.group("num"), m.group("sfx"))
        if OPT["dup"] == "keyed":
            seen[key] = (ln, m)
            continue
        seen[(ln,)] = (ln, m)
    for ln, m in seen.values():
        for t in tokens(m.group("text")):
            if not re.fullmatch(r"[a-z?]+", t) or t.count("?") != 1:
                continue
            left, right = t.split("?")
            n = glyph_count(left) + 1 + glyph_count(right)
            if n >= 3:
                words.append((m.group("page"), ln, t, glyph_count(left), glyph_count(right), n))
    words.sort(key=lambda w: w[1])
    return words, nloci


def poly(ns, weight=1):
    """Exact distribution of the edge count. edge prob 2/n; weight = odds of an edge slot."""
    dist = {0: 1}
    tot = 1
    for n in ns:
        e, i = 2 * weight, n - 2          # edge weight, internal weight
        new = {}
        for x, c in dist.items():
            new[x] = new.get(x, 0) + c * i
            new[x + 1] = new.get(x + 1, 0) + c * e
        dist = new
        tot *= e + i
    return dist, tot


def tail(dist, tot, x):
    return Fraction(sum(c for k, c in dist.items() if k >= x), tot)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for a in sys.argv[1:]:
        if a.startswith("--unstated="):
            k, v = a[len("--unstated="):].split("=")
            OPT[k] = v
    data, out = args[0], args[1]
    ref = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "t900")
    os.makedirs(out, exist_ok=True)
    checks = []

    def chk(name, ok, detail):
        checks.append((name, "pass" if ok else "FAIL", detail))

    rows, wordrows, lens = [], [], {}
    for rd, fn in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        p = os.path.join(data, "ivtff", fn)
        got = hashlib.sha256(open(p, "rb").read()).hexdigest()
        chk("sha256 " + fn, got == HASHES[fn], got)
        words, nloci = load(p)
        chk(f"{rd} P loci", True, str(nloci))
        for w in words:
            wordrows.append((rd, f"{fn}:{w[1]}", w[0], w[2], w[5],
                             "first" if w[3] == 0 else "last" if w[4] == 0 else "inside"))
        for pages in ("all", "numeric"):
            if pages == "all":
                sel = words
            elif OPT["numeric"] == "notRos":
                sel = [w for w in words if w[0] != "fRos"]
            else:
                sel = [w for w in words if re.fullmatch(r"f\d+[rv]\d*", w[0])]
            ns = [w[5] for w in sel]
            first = sum(1 for w in sel if w[3] == 0)
            last = sum(1 for w in sel if w[4] == 0)
            inside = len(sel) - first - last
            edges = first + last
            exp = sum(Fraction(2, n) for n in ns)
            dist, tot = poly(ns)
            p = tail(dist, tot, edges)
            rows.append(dict(reading=rd, pages=pages, words=len(sel), first=first, inside=inside,
                             last=last, edges=edges, expected=float(exp), upper_p=float(p), ns=ns))
            if pages == "all":
                for n in ns:
                    lens[(rd, n)] = lens.get((rd, n), 0) + 1

    with open(os.path.join(out, "score.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "pages", "words", "first", "inside", "last", "edges", "expected", "upper_p"])
        for r in rows:
            w.writerow([r["reading"], r["pages"], r["words"], r["first"], r["inside"], r["last"],
                        r["edges"], "%.6f" % r["expected"], "%.10g" % r["upper_p"]])
    with open(os.path.join(out, "words.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "file_line", "page", "token", "n", "position"])
        w.writerows(wordrows)

    refs = {}
    with open(os.path.join(ref, "score.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            refs[(r["reading"], r["pages"])] = r
    first_line = {}
    for wr in wordrows:
        first_line.setdefault(wr[0], wr[1])
    for r in rows:
        rr = refs[(r["reading"], r["pages"])]
        tag = f"{r['reading']} {r['pages']}"
        for c in ("words", "first", "inside", "last", "edges"):
            chk(f"{tag} {c}", str(r[c]) == rr[c], f"here {r[c]} t900 {rr[c]}")
        chk(f"{tag} expected", "%.2f" % r["expected"] == "%.2f" % float(rr["expected"]),
            f"here {r['expected']:.6f} t900 {rr['expected']}")
        chk(f"{tag} upper_p", "%.3g" % r["upper_p"] == "%.3g" % float(rr["upper_p"]),
            f"here {r['upper_p']:.10g} t900 {rr['upper_p']}")
        chk(f"{tag} expected exact", abs(r["expected"] - float(rr["expected"])) < 5e-7,
            f"here {r['expected']:.6f} t900 {rr['expected']}")
        chk(f"{tag} upper_p exact", "%.10g" % r["upper_p"] == "%.10g" % float(rr["upper_p"]),
            f"here {r['upper_p']:.10g} t900 {rr['upper_p']}")

    # lengths
    rl = {}
    with open(os.path.join(ref, "lengths.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            rl[(r["reading"], int(r["length"]))] = int(r["words"])
    chk("length histogram vs lengths.csv", lens == rl,
        f"{sum(1 for k in set(lens)|set(rl) if lens.get(k) != rl.get(k))} lengths differ")

    # gate
    gate = {}
    with open(os.path.join(ref, "gate.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            gate[(r["reading"], r["odds"])] = r
    for r in rows:
        if r["pages"] != "all":
            continue
        d0, t0 = poly(r["ns"])
        cut = min(x for x in sorted(d0) if tail(d0, t0, x) <= Fraction(5, 100))
        d3, t3 = poly(r["ns"], 3)
        for odds, val in (("1", tail(d0, t0, cut)), ("3", tail(d3, t3, cut))):
            g = gate[(r["reading"], odds)]
            chk(f"gate {r['reading']} odds {odds} words", int(g["words"]) == r["words"],
                f"here {r['words']} t900 {g['words']}")
            chk(f"gate {r['reading']} odds {odds} cutoff", int(g["cutoff"]) == cut,
                f"here {cut} t900 {g['cutoff']}")
            chk(f"gate {r['reading']} odds {odds} exact",
                abs(float(val) - float(g["exact_probability"])) < 5e-11,
                f"here {float(val):.10f} t900 {g['exact_probability']}")

    # toy: convolution vs enumeration of every placement
    import itertools
    toy = [3, 4, 5]
    for x in range(0, 4):
        cnt = sum(1 for pl in itertools.product(*[range(n) for n in toy])
                  if sum(1 for n, s in zip(toy, pl) if s in (0, n - 1)) >= x)
        tot_ = 3 * 4 * 5
        d, t = poly(toy)
        chk(f"toy tail x={x}", tail(d, t, x) == Fraction(cnt, tot_), f"{cnt}/{tot_}")

    with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["check", "result", "detail"])
        w.writerows(checks)
    print(f"{len(checks)} checks, {sum(1 for c in checks if c[1] == 'FAIL')} fail; {OPT}")


main()
