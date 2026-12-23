"""T1542: independent recount of T1131 (conditioned count of ten-label zodiac rings).

Usage: python3 -I -B scripts/t1542_recount.py DL OUT [--toy] [--mutate]
DL holds ZL3b-n.txt and IT2a-n.txt. Standard library only.
"""
import csv
import os
import re
import sys
from fractions import Fraction
from itertools import product
from math import comb

ZL_NAME = "ZL3b-n.txt"
IT_NAME = "IT2a-n.txt"
HDR = re.compile(r"^<([^.>\s,]+)>\s*<!(.*)>")
LOC = re.compile(r"^<([^.>\s,]+)\.([^,>\s]+),([^A-Za-z>]*)([A-Za-z])([^>]*)>(.*)$")
ICODE = re.compile(r"\$I=(\w)")


def lower_priority():
    try:
        import ctypes
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def read_lines(path):
    with open(path, "rb") as fh:
        data = fh.read().decode("utf-8", errors="replace")
    return data.split("\n")


def has_text(rest, braces):
    rest = re.sub(r"<![^>]*>", "", rest)
    if braces == "delete":
        rest = re.sub(r"\{[^}]*\}", "", rest)
    return re.search(r"[a-z]", rest) is not None


def parse(lines, pages, restart_at=True, star_eq=False, text=None, strict=True):
    """Return {page: [(size, first_line, last_line)]} for pages in `pages` (a set) or None for all.

    A run restarts at an @ flag (and at * or = when star_eq), after a non-L locus and at a header.
    With strict, a locus whose flag holds a character outside @+=*&~ is skipped without touching
    the run (the grammar T1125's report states); otherwise every flag is admitted.
    """
    out = {}
    cur = None
    run = None
    for ln, raw in enumerate(lines, 1):
        line = raw.rstrip("\r")
        if not line.startswith("<"):
            continue
        m = LOC.match(line)
        if m:
            page, _num, flag, typ, _sub, rest = m.groups()
            if strict and any(c not in "@+=*&~" for c in flag):
                continue
            if pages is not None and page not in pages:
                run = None
                continue
            if typ != "L":
                run = None
                continue
            restart = run is None
            if restart_at and "@" in flag:
                restart = True
            if star_eq and ("*" in flag or "=" in flag):
                restart = True
            if restart:
                run = [0, ln, ln]
                out.setdefault(page, []).append(run)
            counts = True
            if text is not None:
                counts = has_text(rest, text)
            if counts:
                run[0] += 1
                run[2] = ln
            continue
        h = HDR.match(line)
        if h:
            run = None
    return {p: [(s, a, b) for s, a, b in runs if s > 0] for p, runs in out.items()}


def headers(lines):
    """Return {page: I code} from page headers, in file order."""
    res = {}
    for raw in lines:
        h = HDR.match(raw.rstrip("\r"))
        if h:
            c = ICODE.search(h.group(2))
            res[h.group(1)] = c.group(1) if c else None
    return res


def natkey(p):
    m = re.match(r"f(\d+)([rv]?)(\d*)(.*)$", p)
    if not m:
        return (10**6, p, 0, "")
    return (int(m.group(1)), m.group(2), int(m.group(3) or 0), m.group(4))


# ---- exact counting -------------------------------------------------------------------------


def dp_page(N, k, m, free_m=False):
    """{tens: count} over ordered positive compositions of N into k parts with exactly m
    parts divisible by five (all compositions when free_m)."""
    state = {(0, 0, 0): 1}
    for _ in range(k):
        nxt = {}
        for (s, mu, te), c in state.items():
            for part in range(1, N - s + 1):
                key = (s + part, mu + (part % 5 == 0), te + (part == 10))
                nxt[key] = nxt.get(key, 0) + c
        state = nxt
    res = {}
    for (s, mu, te), c in state.items():
        if s == N and (free_m or mu == m):
            res[te] = res.get(te, 0) + c
    return res


def compositions(N, k):
    if k == 0:
        if N == 0:
            yield ()
        return
    if k == 1:
        if N >= 1:
            yield (N,)
        return
    for first in range(1, N - k + 2):
        for rest in compositions(N - first, k - 1):
            yield (first,) + rest


def enum_page(N, k, m):
    res = {}
    for comp in compositions(N, k):
        if sum(1 for x in comp if x % 5 == 0) == m:
            t = sum(1 for x in comp if x == 10)
            res[t] = res.get(t, 0) + 1
    return res


def convolve(polys):
    tot = {0: 1}
    for poly in polys:
        nxt = {}
        for a, ca in tot.items():
            for b, cb in poly.items():
                nxt[a + b] = nxt.get(a + b, 0) + ca * cb
        tot = nxt
    return tot


def frac_str(f):
    return "%d/%d" % (f.numerator, f.denominator)


def dec(f, places=8):
    n, d = f.numerator, f.denominator
    v = (n * 10 ** places * 2 + d) // (2 * d)
    s = str(v).rjust(places + 1, "0")
    return s[:-places] + "." + s[-places:]


def analyze(groups, order, observed_tens=None):
    """groups {page: [(size,a,b)]}. Return per-page rows and totals."""
    rows = []
    polys = []
    for p in order:
        gs = [g[0] for g in groups.get(p, [])]
        N, k = sum(gs), len(gs)
        m = sum(1 for x in gs if x % 5 == 0)
        t = sum(1 for x in gs if x == 10)
        poly = dp_page(N, k, m) if k else {0: 1}
        tot = sum(poly.values())
        mn, mx = min(poly), max(poly)
        ex = Fraction(sum(d * c for d, c in poly.items()), tot)
        rows.append(dict(page=p, N=N, k=k, m=m, sizes="+".join(map(str, gs)), obs=t, comps=tot,
                         mn=mn, mx=mx, E=ex, poly=poly,
                         kind="forced" if mn >= 1 else ("variable" if mn < mx else "none")))
        polys.append(poly)
    dist = convolve(polys)
    total = sum(dist.values())
    return rows, dist, total


def tail(dist, total, d0):
    return Fraction(sum(c for d, c in dist.items() if d >= d0), total)


# ---- toys -----------------------------------------------------------------------------------


def toy_text(n10=10):
    L = []
    L.append("<f1r>      <! $Q=A $I=Z $X=M>")
    L.append("<f1r.1,@Cc>   aaa")
    for i in range(n10):
        L.append("<f1r.%d,%sLz>   x%d" % (i + 2, "@" if i == 0 else "&", i))
    L.append("<f1r.20,@Lz>   y0")
    L.append("<f1r.21,&Lz>   y1")
    L.append("<f1r.22,@Rz>   r")
    L.append("<f1r.23,&Lz>   z0")
    L.append("<f1r.24,&Lz>   z1")
    L.append("<f1v>      <! $Q=A $I=Z $X=M>")
    for i, size in enumerate([1, 2, 3, 4]):
        for j in range(size):
            L.append("<f1v.%d,%sLz>   w" % (100 + 10 * i + j, "@" if j == 0 else "&"))
    L.append("<f2r>      <! $Q=A $I=T $X=M>")
    L.append("<f2r.1,@Lz>   nope")
    return L


def run_toys(free_m=False, ignore_at=False):
    bad = []
    d = dp_page(15, 2, 2, free_m)
    if d != {1: 2}:
        bad.append("S1 N=15,k=2,m=2: %s" % d)
    d = dp_page(20, 2, 2, free_m)
    if d != {0: 2, 2: 1}:
        bad.append("S2 N=20,k=2,m=2: %s" % d)
    for N in range(1, 16):
        for k in range(1, N + 1):
            tot_all = 0
            for m in range(0, k + 1):
                a, b = dp_page(N, k, m), enum_page(N, k, m)
                tot_all += sum(a.values())
                if a != b:
                    bad.append("S3 DP != enumeration at N=%d k=%d m=%d" % (N, k, m))
            if tot_all != comb(N - 1, k - 1):
                bad.append("S3 total %d != C(%d,%d) at k=%d" % (tot_all, N - 1, k - 1, k))
    dist = convolve([dp_page(15, 2, 2, free_m), dp_page(30, 2, 2, free_m)])
    tot = sum(dist.values())
    e = Fraction(sum(a * c for a, c in dist.items()), tot)
    if tail(dist, tot, 2) != Fraction(2, 5) or e != Fraction(7, 5):
        bad.append("S4 planted: P(D>=2)=%s E=%s" % (tail(dist, tot, 2), e))
    lines = toy_text()
    hd = headers(lines)
    zpages = {p for p, c in hd.items() if c in ("Z", "C")}
    g = parse(lines, zpages, restart_at=not ignore_at)
    got = {p: [x[0] for x in v] for p, v in g.items()}
    want = {"f1r": [10, 2, 2], "f1v": [1, 2, 3, 4]}
    if got != want:
        bad.append("S5 parser: %s != %s" % (got, want))
    return bad


# ---- main -----------------------------------------------------------------------------------

G1 = {"f70v1": [10, 5], "f70v2": [19, 10, 1], "f71r": [10, 5], "f71v": [10, 5], "f72r1": [10, 5],
      "f72r2": [5, 15, 9], "f72r3": [12, 11, 7], "f72v1": [20, 10], "f72v2": [18, 12],
      "f72v3": [18, 12], "f73r": [4, 16, 10], "f73v": [4, 16, 10]}
P6 = {1: 126, 2: 2, 3: 6, 4: 2, 5: 5, 7: 1, 8: 1, 9: 1, 10: 8, 11: 1, 12: 3, 15: 1, 16: 3,
      18: 2, 19: 1, 20: 1}
C1 = {"f70v1": (15, 2, 2), "f71r": (15, 2, 2), "f71v": (15, 2, 2), "f72r1": (15, 2, 2),
      "f70v2": (30, 3, 1), "f72r2": (29, 3, 2), "f72r3": (30, 3, 0), "f72v1": (30, 2, 2),
      "f72v2": (30, 2, 0), "f72v3": (30, 2, 0), "f73r": (30, 3, 1), "f73v": (30, 3, 1)}
C6 = {"f70v1": Fraction(1), "f71r": Fraction(1), "f71v": Fraction(1), "f72r1": Fraction(1),
      "f70v2": Fraction(4, 15), "f73r": Fraction(4, 15), "f73v": Fraction(4, 15),
      "f72v1": Fraction(2, 5), "f72r2": Fraction(3, 5), "f72r3": Fraction(0),
      "f72v2": Fraction(0), "f72v3": Fraction(0)}
FORCED = {"f70v1", "f71r", "f71v", "f72r1"}
VARIABLE = {"f70v2", "f73r", "f73v", "f72v1", "f72r2"}
NONE_ = {"f72r3", "f72v2", "f72v3"}
TENS = {"f70v1", "f70v2", "f71r", "f71v", "f72r1", "f72v1", "f73r", "f73v"}
P_EXPECT = Fraction(6004, 84375)


def cases(groups, pages, fname):
    out = []
    for p in sorted(pages, key=natkey):
        for s, a, b in groups.get(p, []):
            out.append("%s:%d-%d(%s,%d)" % (fname, a, b, p, s))
    return " ".join(out)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    flags = {a for a in argv if a.startswith("--")}
    lower_priority()
    if "--mutate" in flags:
        b1 = run_toys(free_m=True)
        b2 = run_toys(ignore_at=True)
        print("mutation free_m: %d toy failures" % len(b1))
        for x in b1[:3]:
            print("  ", x)
        print("mutation ignore_at: %d toy failures" % len(b2))
        for x in b2[:3]:
            print("  ", x)
        return 1 if (b1 and b2) else 0
    bad = run_toys()
    if bad:
        for x in bad:
            print("TOY FAIL", x)
        return 1
    print("toys pass")
    if "--toy" in flags:
        return 0
    DL, OUT = args[0], args[1]
    os.makedirs(OUT, exist_ok=True)
    zl_lines = read_lines(os.path.join(DL, ZL_NAME))
    it_lines = read_lines(os.path.join(DL, IT_NAME))
    zh, ih = headers(zl_lines), headers(it_lines)
    zodiac = {p for p, c in zh.items() if c == "Z"}
    frame23 = {p for p, c in zh.items() if c in ("Z", "C")}
    order = sorted(zodiac, key=natkey)
    checks = []

    def add(cid, text, exp, obs, ok, cs=""):
        checks.append((cid, text, exp, obs, "pass" if ok else "FAIL", cs))

    zg = parse(zl_lines, frame23)
    ig = parse(it_lines, frame23)
    zgb = parse(zl_lines, frame23, strict=False)
    igb = parse(it_lines, frame23, strict=False)
    add("P1", "zodiac pages in ZL3b header", "12", str(len(zodiac)), len(zodiac) == 12)
    zz = {p for p in zodiac if zg.get(p)}
    iz = {p for p in zodiac if ig.get(p)}
    add("P2", "zodiac pages with L loci ZL3b / IT2a", "12 / 12", "%d / %d" % (len(zz), len(iz)),
        len(zz) == 12 and len(iz) == 12)
    izs = {p for p, c in ih.items() if c == "Z"}
    add("P3", "IT2a $I=Z page names equal ZL3b's", "same 12", "same" if izs == zodiac else
        "ZL only %s; IT only %s" % (sorted(zodiac - izs), sorted(izs - zodiac)), izs == zodiac)
    add("P4", "23-page frame pages (ZL) / with labels ZL3b / IT2a", "23 / 17 / 16",
        "%d / %d / %d" % (len(frame23), len([p for p in frame23 if zg.get(p)]),
                          len([p for p in frame23 if ig.get(p)])),
        len(frame23) == 23 and len([p for p in frame23 if zg.get(p)]) == 17
        and len([p for p in frame23 if ig.get(p)]) == 16)
    nz = sum(len(v) for v in zg.values())
    ni = sum(len(v) for v in ig.values())
    add("P5", "groups on 23-page frame ZL3b / IT2a", "164 / 45", "%d / %d" % (nz, ni),
        nz == 164 and ni == 45, "" if (nz == 164 and ni == 45) else
        cases(zg, frame23, ZL_NAME) + " " + cases(ig, frame23, IT_NAME))
    ms = {}
    for v in zg.values():
        for s, _a, _b in v:
            ms[s] = ms.get(s, 0) + 1
    add("P6", "ZL3b group-size multiset, 23-page frame", str(sorted(P6.items())),
        str(sorted(ms.items())), ms == P6,
        "" if ms == P6 else cases(zg, frame23, ZL_NAME))

    msb = {}
    for v in zgb.values():
        for s_, _a, _b in v:
            msb[s_] = msb.get(s_, 0) + 1
    diff_cases = []
    for pg in sorted(frame23, key=natkey):
        have = set(zg.get(pg, []))
        for s_, a1, b1 in zgb.get(pg, []):
            if (s_, a1, b1) not in have:
                diff_cases.append("%s:%d-%d(%s,%d)" % (ZL_NAME, a1, b1, pg, s_))
    checks.append(("P6/blind", "ZL3b group-size multiset, every flag admitted (blind reading)",
                   str(sorted(P6.items())), str(sorted(msb.items())),
                   "pass" if msb == P6 else "FAIL-blind", " ".join(diff_cases)))
    results = {}
    for name, g, fname in (("ZL3b", zg, ZL_NAME), ("IT2a", ig, IT_NAME)):
        sizes = {p: [x[0] for x in g.get(p, [])] for p in order}
        bad_pages = [p for p in order if sizes[p] != G1[p]]
        add("G1/" + name, "zodiac group sizes in file order", "T495 table", "match" if not
            bad_pages else "differ on %s" % bad_pages, not bad_pages,
            cases(g, bad_pages, fname))
        mult = sum(1 for p in order for s in sizes[p] if s % 5 == 0)
        mult23 = sum(1 for v in g.values() for s, _a, _b in v if s % 5 == 0)
        tens_pages = {p for p in order if 10 in sizes[p]}
        ten_n = sum(1 for p in order for s in sizes[p] if s == 10)
        add("M1/" + name, "groups divisible by five: zodiac / 23-page frame", "15 / 15",
            "%d / %d" % (mult, mult23), mult == 15 and mult23 == 15)
        add("M2/" + name, "groups of exactly ten", "8 on " + " ".join(sorted(TENS, key=natkey)),
            "%d on %s" % (ten_n, " ".join(sorted(tens_pages, key=natkey))),
            ten_n == 8 and tens_pages == TENS)
        rows, dist, total = analyze(g, order)
        byp = {r["page"]: r for r in rows}
        c1bad = [p for p in order if (byp[p]["N"], byp[p]["k"], byp[p]["m"]) != C1[p]]
        add("C1/" + name, "page (N, k, m)", "as frozen", "match" if not c1bad else
            "differ on " + str([(p, byp[p]["N"], byp[p]["k"], byp[p]["m"]) for p in c1bad]),
            not c1bad, cases(g, c1bad, fname))
        c2bad = [p for p in order if byp[p]["poly"] != enum_page(byp[p]["N"], byp[p]["k"],
                                                                 byp[p]["m"])]
        add("C2/" + name, "DP equals enumeration on every page", "12 of 12",
            "%d of 12" % (12 - len(c2bad)), not c2bad)
        forced = {p for p in order if byp[p]["kind"] == "forced"}
        variable = {p for p in order if byp[p]["kind"] == "variable"}
        none_ = {p for p in order if byp[p]["kind"] == "none"}
        add("C3/" + name, "forced pages (every composition holds exactly one ten)",
            "4 " + " ".join(sorted(FORCED, key=natkey)),
            "%d %s" % (len(forced), " ".join(sorted(forced, key=natkey))),
            forced == FORCED and all(byp[p]["mn"] == byp[p]["mx"] == 1 for p in forced))
        add("C4/" + name, "variable pages", "5 " + " ".join(sorted(VARIABLE, key=natkey)),
            "%d %s" % (len(variable), " ".join(sorted(variable, key=natkey))),
            variable == VARIABLE and byp["f72r2"]["mx"] == 2
            and all(byp[p]["mx"] == 1 for p in VARIABLE - {"f72r2"}))
        add("C5/" + name, "pages that cannot hold a ten", "3 " + " ".join(sorted(NONE_, key=natkey)),
            "%d %s" % (len(none_), " ".join(sorted(none_, key=natkey))), none_ == NONE_)
        c6bad = [p for p in order if byp[p]["E"] != C6[p]]
        add("C6/" + name, "expected tens per page", "as frozen", "match" if not c6bad else
            str([(p, frac_str(byp[p]["E"])) for p in c6bad]), not c6bad, cases(g, c6bad, fname))
        ED = sum(r["E"] for r in rows)
        add("C7/" + name, "E[D]", "29/5", frac_str(ED), ED == Fraction(29, 5))
        nforced = len(forced)
        obs = sum(r["obs"] for r in rows)
        add("C8/" + name, "observed additional / expected additional tens", "4 / 9/5",
            "%d / %s" % (obs - nforced, frac_str(ED - nforced)),
            obs - nforced == 4 and ED - nforced == Fraction(9, 5))
        p = tail(dist, total, 8)
        add("C9/" + name, "exact P(D >= 8)", "6004/84375 = .07115852",
            "%s = %s" % (frac_str(p), dec(p).lstrip("0")),
            p == P_EXPECT and dec(p) == "0.07115852")
        add("C10/" + name, "call: p <= 1/20 supports, else undecided", "p > 1/20: undecided",
            "p %s 1/20: %s" % (">" if p > Fraction(1, 20) else "<=",
                               "undecided" if p > Fraction(1, 20) else "supported"),
            p > Fraction(1, 20))
        results[name] = (rows, dist, total, p, ED, forced, obs)

    with open(os.path.join(OUT, "checks.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "check", "expected", "observed", "result", "failing_cases"])
        w.writerows(checks)
    with open(os.path.join(OUT, "pages.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "page", "sizes", "N", "k", "m", "observed_tens", "compositions",
                    "min_tens", "max_tens", "kind", "expected_tens", "upper_tail_at_observed"])
        for name, (rows, dist, total, p, ED, forced, obs) in results.items():
            for r in rows:
                pt = Fraction(sum(c for d, c in r["poly"].items() if d >= r["obs"]), r["comps"])
                w.writerow([name, r["page"], r["sizes"], r["N"], r["k"], r["m"], r["obs"],
                            r["comps"], r["mn"], r["mx"], r["kind"], frac_str(r["E"]),
                            frac_str(pt)])
    with open(os.path.join(OUT, "distribution.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "D", "count", "total", "probability", "upper_tail"])
        for name, (rows, dist, total, p, ED, forced, obs) in results.items():
            for d in sorted(dist):
                pr = Fraction(dist[d], total)
                w.writerow([name, d, dist[d], total, frac_str(pr), frac_str(tail(dist, total, d))])
    with open(os.path.join(OUT, "scores.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "pages", "groups_div5", "observed_tens", "forced_pages",
                    "variable_pages", "expected_tens", "observed_additional",
                    "expected_additional", "p_D_ge_8", "p_decimal"])
        for name, (rows, dist, total, p, ED, forced, obs) in results.items():
            w.writerow([name, len(rows), sum(r["m"] for r in rows), obs, len(forced),
                        sum(1 for r in rows if r["kind"] == "variable"), frac_str(ED),
                        obs - len(forced), frac_str(ED - len(forced)), frac_str(p), dec(p)])

    tog = [("base", {}, ZL_NAME, IT_NAME)]
    tog += [("any_flag_admitted", dict(strict=False), ZL_NAME, IT_NAME),
            ("text_braces_kept", dict(text="keep"), ZL_NAME, IT_NAME),
            ("text_braces_deleted", dict(text="delete"), ZL_NAME, IT_NAME),
            ("star_eq_restart", dict(star_eq=True), ZL_NAME, IT_NAME)]
    with open(os.path.join(OUT, "toggles.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["toggle", "reading", "pages_changed", "groups", "mult5", "tens", "E_D",
                    "forced_pages", "p_D_ge_8", "p_decimal"])
        for tname, kw, zf, itf in tog + [("frame_own_header", {}, None, None)]:
            for name, lines, hdr in (("ZL3b", zl_lines, zh), ("IT2a", it_lines, ih)):
                pages = zodiac if tname != "frame_own_header" else \
                    {p for p, c in hdr.items() if c == "Z"}
                g = parse(lines, pages, **kw)
                ordr = sorted(g, key=natkey)
                rows, dist, total = analyze(g, ordr)
                base = results[name][0]
                changed = sum(1 for r in rows if r["sizes"] != next(
                    (b["sizes"] for b in base if b["page"] == r["page"]), None)) \
                    + sum(1 for b in base if b["page"] not in g)
                p = tail(dist, total, 8)
                w.writerow([tname, name, changed, sum(r["k"] for r in rows),
                            sum(r["m"] for r in rows), sum(r["obs"] for r in rows),
                            frac_str(sum(r["E"] for r in rows)),
                            sum(1 for r in rows if r["kind"] == "forced"), frac_str(p), dec(p)])
    nfail = sum(1 for c in checks if c[4] == "FAIL")
    print("checks: %d, failing: %d" % (len(checks), nfail))
    for c in checks:
        print(c[0], c[4], c[3])
    return 0 if nfail == 0 else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
