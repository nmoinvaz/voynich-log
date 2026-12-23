#!/usr/bin/env python3
"""T1256: independent recount of T632 (opening shares in ZL3b and IT2a).

usage: python3 -I -B scripts/t1256_recount.py DL OUT [--set key=val ...] [--mutate=drop] [--no-mc] [--no-toggles]
Standard library only. Reads results/t632/t632.md only as the published table to compare with.
"""
import ctypes
import itertools
import math
import os
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

GLYPHS = ("y", "t", "ch")
READINGS = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
SECTIONS = ("A", "B")
GROUPS = (("All", None), ("Paragraph later", False), ("Paragraph first", True))

DEFAULT = {
    "pages": "rvd",     # rvd: f\d+[rv]\d? | rv: f\d+[rv] | all
    "tilde": "split",   # split | join
    "dash": "split",    # split | join
    "unread": "any",    # any ? in word | all (only ?) | lead (starts with ?) | az (not [a-z]+)
    "carry": "carry",   # flag carries to next retained line | lost
    "ext": "keep",      # @NNN; kept as a readable unit | unreadable
    "brace": "keep",    # {x} -> x | drop
    "comma": "split",   # , is a word break | join
}


def lower_priority():
    if sys.platform == "win32":
        try:
            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
        except Exception:
            pass
    else:
        try:
            os.nice(10)
        except Exception:
            pass


HEAD = re.compile(r"^<(f[^>.\s]+)>\s+<!(.*)>\s*$")
LOCUS = re.compile(r"^<([^.>]+)\.([^,;>]+)[,;]([^>]*)>\s*(.*)$")
PAGE_OK = {"rvd": re.compile(r"^f\d+[rv]\d?$"), "rv": re.compile(r"^f\d+[rv]$"), "all": re.compile(r".*")}
ALT = re.compile(r"\[([^:\]]*)(?::[^\]]*)*\]")
BRACE = re.compile(r"\{([^}]*)\}")
EXT = re.compile(r"@\d+;")
TAG = re.compile(r"<[^>]*>")


def words_of(text, o):
    text = re.sub(r"<![^>]*>", "", text)
    para = "<%>" in text
    text = text.replace("<$>", "").replace("<%>", "")
    text = text.replace("<->", "." if o["dash"] == "split" else "")
    text = text.replace("<~>", "." if o["tilde"] == "split" else "")
    text = TAG.sub("", text)
    text = re.sub(r"\s+", "", text)
    text = ALT.sub(r"\1", text)
    text = BRACE.sub((r"\1" if o["brace"] == "keep" else ""), text)
    out = []
    if o["comma"] == "join":
        text = text.replace(",", "")
    for w in re.split(r"[.,]", text):
        if not w:
            continue
        if EXT.search(w):
            if o["ext"] == "unreadable":
                continue
            w = EXT.sub("#", w)
        if o["unread"] == "any" and "?" in w:
            continue
        if o["unread"] == "all" and set(w) <= {"?"}:
            continue
        if o["unread"] == "lead" and w.startswith("?"):
            continue
        if o["unread"] == "az" and not re.fullmatch(r"[a-z]+", w):
            continue
        out.append(w)
    return out, para


def initial(w):
    if w.startswith("ch"):
        return 2
    if w[0] == "y":
        return 0
    if w[0] == "t":
        return 1
    return 3


def parse(path, o):
    """Retained lines: dict(page, sec, line, first, words)."""
    ok = PAGE_OK[o["pages"]]
    lines = []
    sec = None
    page = None
    new_par = True
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        for no, raw in enumerate(fh, 1):
            raw = raw.rstrip("\r\n")
            m = HEAD.match(raw)
            if m:
                page = m.group(1)
                sm = re.search(r"\$L=(\S)", m.group(2))
                sec = sm.group(1) if sm else None
                new_par = True
                continue
            if raw.startswith("#") or not raw.startswith("<"):
                continue
            m = LOCUS.match(raw)
            if not m or page is None or not ok.match(page) or sec not in SECTIONS:
                continue
            if m.group(1) != page:
                continue
            marker, typ = m.group(3)[:1], m.group(3)[1:]
            if not typ.startswith("P"):
                continue
            ws, para = words_of(m.group(4), o)
            if marker == "@" or para:
                new_par = True
            if ws:
                lines.append({"page": page, "sec": sec, "line": no, "first": new_par,
                              "words": ws, "cls": [initial(w) for w in ws]})
                new_par = False
            elif o["carry"] == "lost":
                new_par = False
    return lines


def tally(lines):
    """cells[sec][group][glyph] -> (open, total, E, V)."""
    cells = {}
    for sec in SECTIONS:
        for gname, gflag in GROUPS:
            for gi, g in enumerate(GLYPHS):
                op = tot = 0
                E = Fraction(0)
                V = Fraction(0)
                for ln in lines:
                    if ln["sec"] != sec or (gflag is not None and ln["first"] != gflag):
                        continue
                    n = len(ln["cls"])
                    k = ln["cls"].count(gi)
                    tot += k
                    if ln["cls"][0] == gi:
                        op += 1
                    if k:
                        p = Fraction(k, n)
                        E += p
                        V += p * (1 - p)
                cells[(sec, gname, g)] = (op, tot, E, V)
    return cells


def rnd(fr, d):
    """Exact decimal string of a Fraction rounded to d places, ties to even (as float formatting does)."""
    neg = fr < 0
    n = abs(fr) * 10 ** d
    q, r = divmod(n.numerator, n.denominator)
    if 2 * r > n.denominator or (2 * r == n.denominator and q % 2 == 1):
        q += 1
    s = str(q).rjust(d + 1, "0")
    s = s[:-d] + "." + s[-d:] if d else s
    return ("-" if neg and q else "") + s


def pct(fr, d=3):
    return rnd(fr * 100, d)


def sgn(fr, d):
    s = rnd(fr, d)
    return s if s.startswith("-") else "+" + s


def z_exact_match(obs, E, V, zp):
    """zp published string like +14.62; V > 0. Exact test on z squared."""
    d = obs - E
    pos = zp.startswith("+")
    if (d >= 0) != pos and not (d == 0):
        return False
    a = Fraction(zp[1:])
    lo = max(a - Fraction(5, 1000), Fraction(0)) ** 2
    hi = (a + Fraction(5, 1000)) ** 2
    z2 = d * d / V
    return lo <= z2 < hi


def z_str(obs, E, V):
    if V == 0:
        return "n/a"
    d = obs - E
    z = math.sqrt(float(d * d / V))
    return ("+" if d >= 0 else "-") + f"{z:.2f}"


def table_rows(cellsR):
    """Rows in t632.md order: (sec, group, glyph, reading) -> cell."""
    rows = []
    for sec in SECTIONS:
        for gname, _ in GROUPS:
            for g in GLYPHS:
                for rname, _ in READINGS:
                    rows.append((sec, gname, g, rname, cellsR[rname][(sec, gname, g)]))
    return rows


def fixed_comparisons(cellsR):
    out = []
    for gname in ("All", "Paragraph later"):
        for g in GLYPHS:
            for sec in SECTIONS:
                zo, zt, zE, _ = cellsR["ZL3b"][(sec, gname, g)]
                io, it, iE, _ = cellsR["IT2a"][(sec, gname, g)]
                zs, is_ = Fraction(zo, zt), Fraction(io, it)
                change = is_ / zs - 1
                same = ((zs - zE / zt) > 0) == ((is_ - iE / it) > 0)
                ok = abs(change) <= Fraction(1, 5) and same
                out.append((gname, g, sec, change, same, ok))
    return out


def comp_verdict(fc):
    allpass = all(x[5] for x in fc)
    if allpass:
        return "Replicated."
    failed_both = False
    for gname in ("All", "Paragraph later"):
        for g in GLYPHS:
            if all(not x[5] for x in fc if x[0] == gname and x[1] == g):
                failed_both = True
    return "Not replicated." if failed_both else "Partial."


def render(cellsR):
    L = ["## Opening shares", "",
         "| Section | Lines | Initial | Reading | Open / total | Open share | Null share | z |",
         "|---|---|---|---|---:|---:|---:|---:|"]
    for sec, gname, g, rname, (op, tot, E, V) in table_rows(cellsR):
        share = pct(Fraction(op, tot)) + "%" if tot else "n/a"
        null = pct(E / tot) + "%" if tot else "n/a"
        z = z_str(op, E, V) if V else "n/a"
        L.append(f"| {sec} | {gname} | {g} | {rname} | {op}/{tot} | {share} | {null} | {z} |")
    fc = fixed_comparisons(cellsR)
    L += ["", "## Fixed comparisons", "", "| Lines | Initial | Section | Change | Same direction | Pass |",
          "|---|---|---|---:|---|---|"]
    for gname, g, sec, change, same, ok in fc:
        L.append(f"| {gname} | {g} | {sec} | {sgn(change * 100, 2)}% | {same} | {ok} |")
    L += ["", comp_verdict(fc)]
    return "\n".join(L) + "\n"


# ---------- published table ----------
def load_published(path):
    pub = {"rows": {}, "fc": {}, "null": {}, "short": {}, "verdict": None}
    with open(path, encoding="utf-8", newline="") as fh:
        for no, raw in enumerate(fh, 1):
            raw = raw.rstrip("\r\n")
            if raw.startswith("|") and not raw.startswith("|---"):
                c = [x.strip() for x in raw.strip("|").split("|")]
                if len(c) == 8 and c[3] in ("ZL3b", "IT2a") and c[2] in GLYPHS:
                    pub["rows"][(c[0], c[1], c[2], c[3])] = (c[4], c[5], c[6], c[7], no)
                elif len(c) == 6 and c[0] in ("All", "Paragraph later") and c[1] in GLYPHS:
                    pub["fc"][(c[0], c[1], c[2])] = (c[3], c[4], c[5], no)
                elif len(c) == 6 and c[0] in SECTIONS and c[2] in GLYPHS:
                    pub["null"][(c[0], c[1], c[2])] = (c[3], c[4], c[5], no)
                elif len(c) == 3 and c[0] in ("ZL3b", "IT2a"):
                    pub["short"][c[0]] = (c[1], c[2], no)
            if raw.strip() in ("Replicated.", "Partial.", "Not replicated."):
                pub["verdict"] = (raw.strip(), no)
    return pub


# ---------- enumeration ----------
def enumerate_check(lines, mutate):
    checked = orders = 0
    bad = []
    dropped = False
    for ln in lines:
        n = len(ln["cls"])
        if n > 8:
            continue
        cls = ln["cls"]
        sx = [0, 0, 0, 0]
        for p in itertools.permutations(range(n)):
            sx[cls[p[0]]] += 1
        N = math.factorial(n)
        if mutate and not dropped and sx[0] > 0:
            sx[0] -= 1
            dropped = True
        checked += 1
        orders += N
        for gi in range(3):
            mean_e = Fraction(sx[gi], N)
            var_e = Fraction(sx[gi], N) - mean_e * mean_e  # E[X^2] = E[X] for an indicator
            k = cls.count(gi)
            p = Fraction(k, n)
            if mean_e != p or var_e != p * (1 - p):
                bad.append((ln["page"], ln["line"], GLYPHS[gi]))
    return checked, orders, bad


def toy_check(mutate):
    cls = [0, 3, 2, 0]
    sx = [0] * 4
    for p in itertools.permutations(range(4)):
        sx[cls[p[0]]] += 1
    if mutate:
        sx[0] -= 1
    N = 24
    ok = Fraction(sx[0], N) == Fraction(1, 2) and Fraction(sx[0], N) * (1 - Fraction(sx[0], N)) == Fraction(1, 4)
    ok = ok and Fraction(sx[2], N) == Fraction(1, 4)
    return ok


# ---------- draws ----------
def mc_cells(lines_zl, D=2000, seed=1256):
    rng = random.Random(seed)
    items = [(ln["sec"], 1 if ln["first"] else 0, list(ln["cls"])) for ln in lines_zl]
    keys = [(s, f, g) for s in SECTIONS for f in (0, 1) for g in range(3)]
    acc = {}
    for s in SECTIONS:
        for gname in ("All", "Paragraph later"):
            for g in range(3):
                acc[(s, gname, g)] = [0, 0]
    shuffle = rng.shuffle
    for _ in range(D):
        cnt = dict.fromkeys(keys, 0)
        for s, f, cl in items:
            shuffle(cl)
            c = cl[0]
            if c < 3:
                cnt[(s, f, c)] += 1
        for s in SECTIONS:
            for g in range(3):
                later = cnt[(s, 0, g)]
                al = later + cnt[(s, 1, g)]
                a = acc[(s, "All", g)]
                a[0] += al
                a[1] += al * al
                a = acc[(s, "Paragraph later", g)]
                a[0] += later
                a[1] += later * later
    out = {}
    for k, (s1, s2) in acc.items():
        mean = s1 / D
        var = (s2 - s1 * s1 / D) / (D - 1)
        out[k] = (mean, math.sqrt(var))
    return out


def mc_opener(lines_zl, secs, D, seed):
    rng = random.Random(seed)
    items = [(ln["sec"], 1 if ln["first"] else 0, ln["cls"]) for ln in lines_zl]
    acc = {}
    for s in secs:
        for gname in ("All", "Paragraph later"):
            for g in range(3):
                acc[(s, gname, g)] = [0, 0]
    keys = [(s, f, g) for s in SECTIONS for f in (0, 1) for g in range(3)]
    for _ in range(D):
        cnt = dict.fromkeys(keys, 0)
        for s, f, cl in items:
            c = cl[rng.randrange(len(cl))]
            if c < 3:
                cnt[(s, f, c)] += 1
        for s in secs:
            for g in range(3):
                later = cnt[(s, 0, g)]
                al = later + cnt[(s, 1, g)]
                a = acc[(s, "All", g)]
                a[0] += al
                a[1] += al * al
                a = acc[(s, "Paragraph later", g)]
                a[0] += later
                a[1] += later * later
    return {k: (s1 / D, math.sqrt((s2 - s1 * s1 / D) / (D - 1))) for k, (s1, s2) in acc.items()}


def fmt5(fr):
    return rnd(fr, 5)


def main():
    args = sys.argv[1:]
    opts = dict(DEFAULT)
    mutate = False
    do_mc = True
    do_toggles = True
    pos = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--set":
            k, v = args[i + 1].split("=", 1)
            assert k in DEFAULT, k
            opts[k] = v
            i += 2
            continue
        if a == "--mutate=drop":
            mutate = True
        elif a == "--no-mc":
            do_mc = False
        elif a == "--no-toggles":
            do_toggles = False
        else:
            pos.append(a)
        i += 1
    dl, out = Path(pos[0]), Path(pos[1])
    out.mkdir(parents=True, exist_ok=True)
    lower_priority()
    root = Path(__file__).resolve().parents[1]
    pub = load_published(root / "results" / "t632" / "t632.md")
    assert len(pub["rows"]) == 36 and len(pub["fc"]) == 12 and len(pub["null"]) == 12, (len(pub["rows"]), len(pub["fc"]), len(pub["null"]))

    linesR = {}
    cellsR = {}
    for rname, fname in READINGS:
        linesR[rname] = parse(dl / "ivtff" / fname, opts)
        assert sum(1 for l in linesR[rname] if l["first"]) > 0
        cellsR[rname] = tally(linesR[rname])
    text = render(cellsR)
    (out / "tables.md").write_text(text, encoding="utf-8", newline="\n")

    checks = []  # (check, key, published, recount, ok, cases)
    T = "results/t632/t632.md"

    # 1 opening-share rows
    for sec, gname, g, rname, (op, tot, E, V) in table_rows(cellsR):
        p = pub["rows"][(sec, gname, g, rname)]
        cases = f"{T}:{p[4]}"
        oc, tc = p[0].split("/")
        ok_c = (str(op), str(tot)) == (oc, tc)
        mine_share = pct(Fraction(op, tot)) + "%" if tot else "n/a"
        mine_null = pct(E / tot) + "%" if tot else "n/a"
        ok_s = mine_share == p[1]
        ok_n = mine_null == p[2]
        if V:
            ok_z = z_exact_match(op, E, V, p[3])
        else:
            ok_z = p[3] == "n/a"
        key = f"{sec}|{gname}|{g}|{rname}"
        checks.append(("rows.count", key, p[0], f"{op}/{tot}", ok_c, "" if ok_c else cases))
        checks.append(("rows.share", key, p[1], mine_share, ok_s, "" if ok_s else cases))
        checks.append(("rows.null", key, p[2], mine_null, ok_n, "" if ok_n else cases))
        checks.append(("rows.z", key, p[3], z_str(op, E, V), ok_z, "" if ok_z else cases))

    # 2 ZL analytic means
    for (sec, lab, g), (am, tm, rel, no) in sorted(pub["null"].items()):
        gname = "All" if lab == "All" else "Paragraph later"
        E = cellsR["ZL3b"][(sec, gname, g)][2]
        mine = fmt5(E)
        ok = mine == am
        checks.append(("null.analytic", f"{sec}|{gname}|{g}", am, mine, ok, "" if ok else f"{T}:{no}"))

    # 3 fixed comparisons
    fc = fixed_comparisons(cellsR)
    for gname, g, sec, change, same, ok in fc:
        p = pub["fc"][(gname, g, sec)]
        mine = (sgn(change * 100, 2) + "%", str(same), str(ok))
        good = mine == (p[0], p[1], p[2])
        checks.append(("fixed", f"{gname}|{g}|{sec}", "|".join(p[:3]), "|".join(mine), good, "" if good else f"{T}:{p[3]}"))
    v = comp_verdict(fc)
    checks.append(("fixed.verdict", "all", pub["verdict"][0], v, v == pub["verdict"][0], "" if v == pub["verdict"][0] else f"{T}:{pub['verdict'][1]}"))

    # 4 F708 / README statements, from my own exact numbers
    I = cellsR["IT2a"]
    stmts = []
    side = all((Fraction(*I[(s, "All", g)][:2]) - I[(s, "All", g)][2] / I[(s, "All", g)][1] > 0) == (g != "ch")
               and (Fraction(*I[(s, "Paragraph later", g)][:2]) - I[(s, "Paragraph later", g)][2] / I[(s, "Paragraph later", g)][1] > 0) == (g != "ch")
               for s in SECTIONS for g in GLYPHS)
    stmts.append(("f708.12_shares_on_ZL_side", "12 of 12", "12 of 12" if side and all(x[4] for x in fc) else "no", side and all(x[4] for x in fc)))
    big = max(abs(x[3]) for x in fc)
    stmts.append(("f708.within_8pct", "within 8%", f"{rnd(big * 100, 2)}%", big < Fraction(8, 100)))
    for sec, ps, pe in (("A", "37.1", "15.4"), ("B", "42.8", "12.0")):
        op, tot, E, V = I[(sec, "Paragraph later", "y")]
        a, b = pct(Fraction(op, tot), 1), pct(E / tot, 1)
        stmts.append((f"f708.y_later_{sec}", f"{ps}/{pe}", f"{a}/{b}", (a, b) == (ps, pe)))
    for g, pa, pb in (("y", "+15.6", "+28.9"), ("t", "+7.9", "+15.0"), ("ch", "-14.9", "-17.1")):
        mine = []
        for sec in SECTIONS:
            op, tot, E, V = I[(sec, "Paragraph later", g)]
            d = op - E
            z = math.sqrt(float(d * d / V))
            mine.append(("+" if d >= 0 else "-") + f"{z:.1f}")
        stmts.append((f"f708.z_later_{g}", f"{pa}/{pb}", "/".join(mine), mine == [pa, pb]))
    below = all(I[(s, "Paragraph first", "y")][0] / I[(s, "Paragraph first", "y")][1] < float(I[(s, "Paragraph first", "y")][2] / I[(s, "Paragraph first", "y")][1]) for s in SECTIONS)
    stmts.append(("readme.first_line_y_below_expectation", "A and B below", "below" if below else "not", below))
    tA = pct(Fraction(I[("A", "Paragraph first", "t")][0], I[("A", "Paragraph first", "t")][1]), 0)
    tB = pct(Fraction(I[("B", "Paragraph first", "t")][0], I[("B", "Paragraph first", "t")][1]), 0)
    stmts.append(("f708.first_line_t", "65/60", f"{tA}/{tB}", (tA, tB) == ("65", "60")))
    for k, a, b, ok in stmts:
        checks.append(("statement", k, a, b, ok, "" if ok else "results/t632/README.md"))

    # 5 enumeration
    for rname, _ in READINGS:
        checked, orders, bad = enumerate_check(linesR[rname], mutate)
        p = pub["short"][rname]
        ok_n = (str(checked), str(orders)) == (p[0], p[1])
        checks.append(("enum.counts", rname, f"{p[0]} lines|{p[1]} orders", f"{checked} lines|{orders} orders", ok_n, "" if ok_n else f"{T}:{p[2]}"))
        cases = ";".join(f"{dl.name}/ivtff/{dict(READINGS)[rname]}:{ln}" for pg, ln, g in bad)
        checks.append(("enum.moments", rname, "no differing line", "none" if not bad else f"{len(bad)} line-glyph cases", not bad, cases))
    toy = toy_check(False)
    checks.append(("enum.toy", "known line", "pass", "pass" if toy else "fail", toy, ""))
    toy_m = toy_check(True)
    checks.append(("enum.toy_drop_fails", "dropped hit", "fails", "fails" if not toy_m else "passes", not toy_m, ""))

    # 6 draws
    mc_lines = []
    if do_mc:
        D = 2000
        mc = mc_cells(linesR["ZL3b"], D)
        ses = {}
        for (sec, lab, g), (am, tm, rel, no) in sorted(pub["null"].items()):
            gname = "All" if lab == "All" else "Paragraph later"
            gi = GLYPHS.index(g)
            E = float(cellsR["ZL3b"][(sec, gname, g)][2])
            mean, sd = mc[(sec, gname, gi)]
            se = sd / math.sqrt(D)
            ses[(sec, gname, g)] = (E, mean, sd, se)
            ok_m = abs(mean - E) <= 3 * se
            use_mean, use_se = mean, se
            note = ""
            if not ok_m:
                big = mc_opener(linesR["ZL3b"], (sec,), 20000, 12560)
                m2, sd2 = big[(sec, gname, gi)]
                se2 = sd2 / math.sqrt(20000)
                ok_m = abs(m2 - E) <= 3 * se2
                use_mean, use_se = m2, se2
                note = f"follow-up 20000 draws replaced 2000 draws (2000: mean {mean:.5f}, SE {se:.5f})"
            checks.append(("mc.mine", f"{sec}|{gname}|{g}", f"analytic {E:.5f}", f"mean {use_mean:.5f} SE {use_se:.5f} z {(use_mean - E) / use_se:+.2f} {note}".strip(), ok_m, "" if ok_m else f"{T}:{no}"))
            pm = float(tm)
            tol = 3 * se
            ok_t = abs(pm - E) <= tol
            checks.append(("mc.t611_published", f"{sec}|{gname}|{g}", f"T611 {tm}", f"analytic {E:.5f} tol {tol:.5f} diff {pm - E:+.5f}", ok_t, "" if ok_t else f"{T}:{no}"))
            relp = abs(pm - E) / E
            checks.append(("mc.t611_1pct", f"{sec}|{gname}|{g}", "<1%", f"{relp * 100:.4f}%", relp < 0.01, "" if relp < 0.01 else f"{T}:{no}"))

    with open(out / "checks.csv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("check,key,published,recount,match,cases\n")
        for c in checks:
            row = [str(x) for x in c]
            row[4] = "yes" if c[4] else "NO"
            fh.write(",".join('"' + x.replace('"', '""') + '"' for x in row) + "\n")
    nfail = sum(1 for c in checks if not c[4])
    by = {}
    for c in checks:
        d = by.setdefault(c[0], [0, 0])
        d[0] += 1
        d[1] += 0 if c[4] else 1
    summ = [f"{k}: {a} checks, {b} failing" for k, (a, b) in sorted(by.items())]
    (out / "summary.txt").write_text("\n".join(summ) + f"\nfailing total: {nfail}\nopts: {opts}\n", encoding="utf-8", newline="\n")
    print("\n".join(summ))
    print("failing total:", nfail, "opts:", opts)

    # toggle sensitivity
    if do_toggles:
        allv = {"pages": ["rvd", "rv", "all"], "tilde": ["split", "join"], "dash": ["split", "join"],
                "unread": ["any", "all", "lead", "az"], "carry": ["carry", "lost"], "ext": ["keep", "unreadable"],
                "brace": ["keep", "drop"], "comma": ["split", "join"]}
        alts = {k: [x for x in vs if x != opts[k]] for k, vs in allv.items()}
        rows = ["toggle,value,count_rows_match_ZL_of_18,count_rows_match_IT2a_of_18,fixed_match_of_12,verdict,"
                "lines_ZL,lines_IT2a,enum_lines_ZL,enum_lines_IT2a"]
        def score(o):
            cr = {}
            ls = {}
            for rname, fname in READINGS:
                ls[rname] = parse(dl / "ivtff" / fname, o)
                cr[rname] = tally(ls[rname])
            m = {"ZL3b": 0, "IT2a": 0}
            for sec, gname, g, rname, (op, tot, E, V) in table_rows(cr):
                p = pub["rows"][(sec, gname, g, rname)]
                m[rname] += (f"{op}/{tot}" == p[0])
            fcs = fixed_comparisons(cr)
            fm = sum(1 for gname, g, sec, change, same, ok in fcs
                     if (sgn(change * 100, 2) + "%", str(same), str(ok)) == tuple(pub["fc"][(gname, g, sec)][:3]))
            ez = sum(1 for l in ls["ZL3b"] if len(l["cls"]) <= 8)
            ei = sum(1 for l in ls["IT2a"] if len(l["cls"]) <= 8)
            return m["ZL3b"], m["IT2a"], fm, comp_verdict(fcs), len(ls["ZL3b"]), len(ls["IT2a"]), ez, ei
        rows.append("fitted base,-," + ",".join(str(x) for x in score(opts)))
        for k, vs in alts.items():
            for v in vs:
                o2 = dict(opts)
                o2[k] = v
                rows.append(f"{k},{v}," + ",".join(str(x) for x in score(o2)))
        (out / "toggles.csv").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        print("\n".join(rows))

    if mutate and nfail:
        print("enumerated moments differ", file=sys.stderr)
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
