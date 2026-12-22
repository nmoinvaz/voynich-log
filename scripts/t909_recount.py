"""T909: independent recount of T897 (line-end disagreement). Standard library only.

usage: t909_recount.py DATA_DIR OUT_DIR [--unstated=KEY=VAL ...]
DATA_DIR holds ivtff/ZL3b-n.txt, IT2a-n.txt, GC2a-n.txt. Writes tables to OUT_DIR.
Reference tables from results/t847 and results/t897 are read only to compare.
"""
import csv
import hashlib
import itertools
import os
import re
import sys
from fractions import Fraction
from math import comb

HASHES = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "GC2a-n.txt": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
}

# unstated-step switches, first convention by default
OPT = {
    "comma": "split",     # U1: split | join
    "drawing": "split",   # U1: split | join
    "alt": "first",       # U3: first | second
    "bench": "yes",       # U7: yes | no
    "cols": "plan",       # U8: plan | swapped
    "empty": "drop",      # U9: drop | keep
    "types": "P",         # U2: P | any
}

LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s*(?P<text>.*)$")
PAGEH = re.compile(r"^<(?P<page>f[^>.,\s]+)>\s+<!(?P<meta>.*)>")


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def tokens(text):
    """Native tokens of a locus text, as raw strings (before reading checks)."""
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "")
    sep_draw = " " if OPT["drawing"] == "split" else ""
    text = text.replace("<->", sep_draw).replace("<~>", sep_draw)
    pat = re.compile(r"\[([^\[\]:]*(?:\{[^{}]*\}[^\[\]:]*)*):([^\[\]]*)\]")
    k = 1 if OPT["alt"] == "first" else 2
    while True:
        new = pat.sub(lambda m: m.group(k), text)
        if new == text:
            break
        text = new
    text = re.sub(r"\{([^{}]*)\}", r"\1", text)
    seps = ".," if OPT["comma"] == "split" else "."
    out, cur = [], []
    for ch in text:
        if ch in seps or ch == " ":
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    if OPT["empty"] == "drop":
        out = [t for t in out if t != ""]
    return out


def load(path, ptype_only=True):
    """Returns (pages: page->lang, loci: key->list of tokens, dup keys, tag stats)."""
    lang, loci, dup = {}, {}, set()
    for line in read_lines(path):
        if not line or line.startswith("#"):
            continue
        m = PAGEH.match(line)
        if m:
            lm = re.search(r"\$L=(\S)", m.group("meta"))
            lang[m.group("page")] = lm.group(1) if lm else None
            continue
        m = LOCUS.match(line)
        if not m:
            continue
        if OPT["types"] == "P" and m.group("type") != "P":
            continue
        if m.group("sfx"):
            continue
        key = (m.group("page"), int(m.group("num")))
        if key in loci:
            dup.add(key)
        loci[key] = tokens(m.group("text"))
    return lang, loci, dup


READABLE = re.compile(r"^[a-z]+$")
BENCH = ("cth", "ckh", "cph", "cfh")
GALLOWS = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}


def glyphs(w):
    out, i = [], 0
    while i < len(w):
        if OPT["bench"] == "yes" and w[i:i + 3] in BENCH:
            out.append(w[i:i + 3]); i += 3
        elif w[i:i + 2] in ("ch", "sh"):
            out.append(w[i:i + 2]); i += 2
        else:
            out.append(w[i]); i += 1
    return out


def left_class(g):
    order = ["y", "n", "l", "r", "o", "s"]
    if g in order:
        return order.index(g)
    if g in ("m", "g"):
        return 6
    return 7


def right_class(g):
    if g == "o": return 0
    if g in ("ch", "sh"): return 1
    if g == "q": return 2
    if g == "d": return 3
    if g == "a": return 4
    if g in ("l", "r"): return 5
    if g in GALLOWS: return 6
    return 7


def feature(w):
    g = glyphs(w)
    first, last = right_class(g[0]), left_class(g[-1])
    if OPT["cols"] == "swapped":
        first, last = left_class(g[0]), right_class(g[-1])
    return (len(g), first, last)


# ---------- exact statistics ----------
def convolve(strata, tilt=1):
    """strata: list of (a targets, b controls, d flags). Exact weights of X, optionally tilted."""
    dist = {0: 1}
    for a, b, d in strata:
        w = {}
        for x in range(max(0, d - b), min(a, d) + 1):
            w[x] = comb(a, x) * comb(b, d - x) * (tilt ** x)
        new = {}
        for x0, c0 in dist.items():
            for x1, c1 in w.items():
                new[x0 + x1] = new.get(x0 + x1, 0) + c0 * c1
        dist = new
    return dist


def tail(dist, x):
    tot = sum(dist.values())
    return Fraction(sum(c for k, c in dist.items() if k >= x), tot)


def brute(strata, x):
    """Brute force enumeration of ways to place flags among slots, for toy checks."""
    ways = total = 0
    stacks = []
    for a, b, d in strata:
        n = a + b
        stacks.append([sum(1 for i in c if i < a) for c in itertools.combinations(range(n), d)])
    for combo in itertools.product(*stacks):
        total += 1
        if sum(combo) >= x:
            ways += 1
    return Fraction(ways, total)


def summarize(slots):
    """slots: list of (stratum, is_target, flag). Returns the score fields."""
    cells = {}
    for st, tgt, flag in slots:
        c = cells.setdefault(st, [0, 0, 0, 0])   # a_flag a_unflag c_flag c_unflag
        c[(0 if tgt else 2) + (0 if flag else 1)] += 1
    strata, exp, num, den = [], Fraction(0), Fraction(0), Fraction(0)
    mt = mc = mtf = mcf = 0
    for st in sorted(cells):
        af, au, cf, cu = cells[st]
        a, b, d = af + au, cf + cu, af + cf
        n = a + b
        if a and b and 0 < d < n:
            strata.append((a, b, d))
            exp += Fraction(a * d, n)
            num += Fraction(af * cu, n)
            den += Fraction(au * cf, n)
            mt += a; mc += b; mtf += af; mcf += cf
    obs = mtf
    p = tail(convolve(strata), obs)
    mh = float("inf") if den == 0 else float(num / den)
    tf = sum(c[0] for c in cells.values())
    cf_ = sum(c[2] for c in cells.values())
    tg = sum(c[0] + c[1] for c in cells.values())
    ct = sum(c[2] + c[3] for c in cells.values())
    return dict(cells=len(cells), targets=tg, controls=ct, target_flags=tf, control_flags=cf_,
                informative=len(strata), matched_targets=mt, matched_controls=mc,
                matched_target_flags=mtf, matched_control_flags=mcf,
                expected=float(exp), MH=mh, upper_p=float(p), strata=strata, p_exact=p)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for a in sys.argv[1:]:
        if a.startswith("--unstated="):
            k, v = a[len("--unstated="):].split("=")
            OPT[k] = v
    data, out = args[0], args[1]
    repo_results = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
    os.makedirs(out, exist_ok=True)
    checks = []

    def chk(name, ok, detail):
        checks.append((name, "pass" if ok else "FAIL", detail))

    ivtff = os.path.join(data, "ivtff")
    for name, want in HASHES.items():
        got = hashlib.sha256(open(os.path.join(ivtff, name), "rb").read()).hexdigest()
        chk("sha256 " + name, got == want, got)

    lang, zl, zdup = load(os.path.join(ivtff, "ZL3b-n.txt"))
    _, it, idup = load(os.path.join(ivtff, "IT2a-n.txt"))
    _, gc, gdup = load(os.path.join(ivtff, "GC2a-n.txt"))
    chk("ZL P loci", True, str(len(zl)))
    chk("duplicate keys", True, f"ZL {len(zdup)} IT {len(idup)} GC {len(gdup)}")

    # parent
    parent = []
    for key in sorted(zl, key=lambda k: (k[0], k[1])):
        if key in zdup or key in idup or key in gdup:
            continue
        if lang.get(key[0]) not in ("A", "B"):
            continue
        if key in it and key in gc and len(zl[key]) == len(it[key]) == len(gc[key]) > 0:
            parent.append(key)
    secs = {"A": 0, "B": 0}
    for k in parent:
        secs[lang[k[0]]] += 1
    chk("parent keys", len(parent) == 1960, str(len(parent)))
    chk("parent A", secs["A"] == 850, str(secs["A"]))
    chk("parent B", secs["B"] == 1110, str(secs["B"]))

    # T847 parents.csv key set compare (reference table, read only)
    ref = {}
    with open(os.path.join(repo_results, "t847", "parents.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            ref[(r["page"], int(r["number"]))] = (r["section"], int(r["slots"]), int(r["T653"]))
    mine = {k: (lang[k[0]], len(zl[k])) for k in parent}
    only_me = sorted(set(mine) - set(ref))
    only_ref = sorted(set(ref) - set(mine))
    chk("parent keys vs t847/parents.csv", not only_me and not only_ref,
        f"only_here {len(only_me)} only_t847 {len(only_ref)}")
    for k in only_me[:20]:
        chk("parent key only here", False, f"{k[0]}.{k[1]}")
    for k in only_ref[:20]:
        chk("parent key only t847", False, f"{k[0]}.{k[1]}")
    bad = [k for k in mine if k in ref and (ref[k][0], ref[k][1]) != mine[k]]
    chk("parent section and slots vs t847", not bad, f"{len(bad)} differ")
    t653 = {k for k, v in ref.items() if v[2] == 1 and k in mine}

    # eligible lines
    elig, pair = [], {}
    for k in parent:
        z, i = zl[k], it[k]
        if len(z) >= 3 and all(READABLE.match(w) for w in z) and all(READABLE.match(w) for w in i):
            elig.append(k)
            pair[k] = (z, i)
    chk("eligible lines", len(elig) == 1780, str(len(elig)))
    chk("slots first", True, str(len(elig)))
    internal = sum(len(pair[k][0]) - 2 for k in elig)
    chk("internal slots", internal == 10519, str(internal))

    # balanced shifts: equal glyph stream, spans differ at some index
    def spans(ws):
        out, p = [], 0
        for w in ws:
            n = len(glyphs(w))
            out.append((p, p + n)); p += n
        return out
    shift = set()
    for k in elig:
        z, i = pair[k]
        if glyphs("".join(z)) == glyphs("".join(i)) and spans(z) != spans(i):
            shift.add(k)
    chk("shift lines", len(shift) == 3, ";".join(f"{k[0]}.{k[1]}" for k in sorted(shift)))
    toff = set()
    with open(os.path.join(repo_results, "t847", "offsets.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            if r["sample"] == "T709" and r["other"] == "IT2a":
                toff.add((r["page"], int(r["number"])))
    chk("shift lines vs t847/offsets.csv", toff == shift,
        f"here {len(shift)} t847 {len(toff)}")

    # slot tables
    def slots(lines, frame, arm):
        out = []
        for k in lines:
            z, i = pair[k]
            n = len(z)
            fw = z if frame == "ZL3b" else i
            idx = {"last": (n - 1, range(1, n - 1)), "first": (0, range(1, n - 1))}[arm]
            tgt, ctl = idx
            for j in [tgt] + list(ctl):
                out.append(((k[0], ) + feature(fw[j]), j == tgt, z[j] != i[j]))
        return out

    rows = []
    for frame in ("ZL3b", "IT2a"):
        for arm, lines in (("last", elig), ("first", elig),
                           ("T653", [k for k in elig if k in t653]),
                           ("no_shifts", [k for k in elig if k not in shift])):
            base = "first" if arm == "first" else "last"
            s = summarize(slots(lines, frame, base))
            s.update(reading=frame, arm=arm)
            rows.append(s)

    cols = ["reading", "arm", "cells", "targets", "controls", "target_flags", "control_flags",
            "informative", "matched_targets", "matched_controls", "matched_target_flags",
            "matched_control_flags", "expected", "MH", "upper_p"]

    def fmt(r):
        return [r["reading"], r["arm"]] + [r[c] for c in cols[2:12]] + [
            "%.6f" % r["expected"], "%.6f" % r["MH"], "%.10g" % r["upper_p"]]

    with open(os.path.join(out, "score.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow(fmt(r))

    # compare with t897/score.csv
    refs = {}
    with open(os.path.join(repo_results, "t897", "score.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            refs[(r["reading"], r["arm"])] = r
    for r in rows:
        ref_r = refs[(r["reading"], r["arm"])]
        tag = f"{r['reading']} {r['arm']}"
        for c in cols[2:12]:
            chk(f"{tag} {c}", str(r[c]) == ref_r[c], f"here {r[c]} t897 {ref_r[c]}")
        chk(f"{tag} expected", abs(r["expected"] - float(ref_r["expected"])) < 0.0005,
            f"here {r['expected']:.6f} t897 {ref_r['expected']}")
        chk(f"{tag} MH", abs(r["MH"] - float(ref_r["MH"])) < 0.0005,
            f"here {r['MH']:.6f} t897 {ref_r['MH']}")
        a, b = "%.3g" % r["upper_p"], "%.3g" % float(ref_r["upper_p"])
        chk(f"{tag} upper_p", a == b, f"here {r['upper_p']:.10g} t897 {ref_r['upper_p']}")

    # exact null rejection and power at odds 2
    gate = {}
    with open(os.path.join(repo_results, "t897", "gate.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            gate[(r["reading"], r["odds"])] = r
    for r in rows:
        if r["arm"] != "last":
            continue
        d0 = convolve(r["strata"])
        d2 = convolve(r["strata"], 2)
        cut = min(x for x in sorted(d0) if tail(d0, x) <= Fraction(5, 100))
        null, pw = tail(d0, cut), tail(d2, cut)
        for odds, val in (("1", null), ("2", pw)):
            g = gate[(r["reading"], odds)]
            chk(f"gate {r['reading']} odds {odds} cells", int(g["cells"]) == r["informative"],
                f"here {r['informative']} t897 {g['cells']}")
            chk(f"gate {r['reading']} odds {odds} cutoff", int(g["cutoff"]) == cut,
                f"here {cut} t897 {g['cutoff']}")
            chk(f"gate {r['reading']} odds {odds} exact", abs(float(val) - float(g["exact_probability"])) < 5e-11,
                f"here {float(val):.10f} t897 {g['exact_probability']}")

    # toy: convolution against brute force
    toy = [(2, 3, 2), (1, 2, 1), (3, 2, 3)]
    tot = sum(a + b for a, b, _ in toy)
    ok = all(tail(convolve(toy), x) == brute(toy, x) for x in range(0, 7))
    chk("toy convolution vs brute force", ok, "x 0..6")
    chk("toy MH planted", summarize([(("p",), True, True), (("p",), True, False), (("p",), False, True),
                                      (("p",), False, False), (("p",), False, False)])["informative"] == 1, "one stratum")

    with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["check", "result", "detail"])
        for c in checks:
            w.writerow(c)
    with open(os.path.join(out, "parent_keys.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["page", "number", "section", "slots", "eligible", "T653"])
        for k in parent:
            w.writerow([k[0], k[1], lang[k[0]], len(zl[k]), int(k in pair), int(k in t653)])
    nfail = sum(1 for c in checks if c[1] == "FAIL")
    print(f"{len(checks)} checks, {nfail} fail; options {OPT}")


main()
