#!/usr/bin/env python3
"""T1027: independent recount of T861 (ring labels, neighbor finals). Standard library only.

Usage: python3 -I -B scripts/t1027_recount.py DL_IVTFF_DIR OUT_DIR
"""
import csv
import ctypes
import itertools
import os
import random
import re
import sys
from fractions import Fraction
from math import factorial

BASE = dict(
    typekey="type",      # type | marker+type
    clock12="mod",       # mod: 12:xx == 00:xx | raw: 12:xx sorts after 11:xx
    bracket="first",     # first | second reading of [a:b]
    unreadable="non_az", # non_az | qmark_at
    tokenizer="left",    # left | right | letter
    tie="num",           # num | str
    pages="all",         # all | rv_only (skip fRos)
    runrule="clock",     # clock: a locus without a clock ends the run | reviewed: it stays in the run and voids it; "@" on an L type starts a run
    space="split",       # split: whitespace splits words | keep: only . , <-> split
)

LOCUS = re.compile(r"^<([^.>,]+)\.(\d+),(\S)(\S*?)>\s*(.*)$")
CLOCK = re.compile(r"^<!(\d\d):(\d\d)>")
GLYPH3 = ("cth", "ckh", "cph", "cfh")
GLYPH2 = ("ch", "sh")


def lower_priority():
    try:
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def read_loci(path):
    loci = []
    stray = 0
    with open(path, encoding="latin-1") as fh:
        for ln, raw in enumerate(fh, 1):
            line = raw.rstrip("\r\n")
            if not line.startswith("<f"):
                continue
            m = LOCUS.match(line)
            if not m:
                if "," in line.split(">")[0]:
                    stray += 1
                continue
            page, num, marker, typ, text = m.groups()
            loci.append(dict(line=ln, page=page, num=int(num), marker=marker, typ=typ, text=text))
    return loci, stray


def clean(text, conv):
    t = CLOCK.sub("", text, count=1)
    idx = 0 if conv["bracket"] == "first" else 1

    def br(m):
        parts = m.group(1).split(":")
        return parts[idx] if idx < len(parts) else parts[0]

    t = re.sub(r"\[([^\]]*)\]", br, t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    t = t.replace("<->", " ")
    t = re.sub(r"<[^>]*>", "", t)
    sep = r"[.,\s]+" if conv["space"] == "split" else r"[.,]+"
    return [w for w in re.split(sep, t.strip()) if w]


def readable(words, conv):
    if not words:
        return False
    s = "".join(words)
    if conv["unreadable"] == "non_az":
        return re.fullmatch(r"[a-z]+", s) is not None
    return ("?" not in s) and ("@" not in s)


def final_glyph(word, conv):
    if conv["tokenizer"] == "letter":
        return word[-1]
    if conv["tokenizer"] == "right":
        if word[-3:] in GLYPH3:
            return word[-3:]
        if word[-2:] in GLYPH2:
            return word[-2:]
        return word[-1]
    last = None
    i = 0
    while i < len(word):
        if word[i:i + 3] in GLYPH3:
            last = word[i:i + 3]
            i += 3
        elif word[i:i + 2] in GLYPH2:
            last = word[i:i + 2]
            i += 2
        else:
            last = word[i]
            i += 1
    return last


def angle_key(h, mi, conv):
    h = h % 12 if conv["clock12"] == "mod" else h
    return h * 60 + mi


def build_rings(loci, conv):
    rings = []
    run = []

    def flush():
        if len(run) >= 4:
            rings.append(list(run))
        run.clear()

    if conv["runrule"] == "reviewed":
        cur = None
        runs = []
        for L in loci:
            if conv["pages"] == "rv_only" and not re.fullmatch(r"f\d+[rv]\d?", L["page"]):
                cur = None
                continue
            new = (cur is None or cur[0]["page"] != L["page"] or cur[0]["typ"] != L["typ"]
                   or (L["typ"][:1] == "L" and L["marker"] == "@"))
            if new:
                cur = []
                runs.append(cur)
            cur.append(L)
        for r in runs:
            if len(r) >= 4 and r[0]["typ"][:1] in ("L", "R") and all(CLOCK.match(L["text"]) for L in r):
                for L in r:
                    c = CLOCK.match(L["text"])
                    L["clock"] = angle_key(int(c.group(1)), int(c.group(2)), conv)
                rings.append(list(r))
    else:
        for L in loci:
            if conv["pages"] == "rv_only" and not re.fullmatch(r"f\d+[rv]\d?", L["page"]):
                flush()
                continue
            m = CLOCK.match(L["text"])
            isring = m is not None and L["typ"][:1] in ("L", "R")
            key = (L["page"], L["typ"] if conv["typekey"] == "type" else L["marker"] + L["typ"])
            if isring:
                if run and run[-1]["key"] != key:
                    flush()
                L = dict(L, key=key, clock=angle_key(int(m.group(1)), int(m.group(2)), conv))
                run.append(L)
            else:
                flush()
        flush()
    out = []
    for r in rings:
        if conv["tie"] == "num":
            r = sorted(r, key=lambda L: (L["clock"], L["num"]))
        else:
            r = sorted(r, key=lambda L: (L["clock"], str(L["num"])))
        for L in r:
            w = clean(L["text"], conv)
            L["words"] = w
            L["ok"] = readable(w, conv)
            L["final"] = final_glyph(w[-1], conv) if L["ok"] else None
        out.append(r)
    return out


def ring_stats(ring):
    n = len(ring)
    edges = []
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        el = a["ok"] and b["ok"]
        edges.append((i, (i + 1) % n, el, el and a["final"] == b["final"]))
    fin = [L["final"] for L in ring if L["ok"]]
    m = len(fin)
    cnt = {}
    for f in fin:
        cnt[f] = cnt.get(f, 0) + 1
    h = sum(1 for e in edges if e[2])
    ss = sum(c * (c - 1) for c in cnt.values())
    E = Fraction(h * ss, m * (m - 1)) if h else Fraction(0)
    return dict(n=n, m=m, cnt=cnt, h=h, E=E, edges=edges,
                O=sum(1 for e in edges if e[3]))


def summarize(rings):
    st = [ring_stats(r) for r in rings]
    n = sum(s["n"] for s in st)
    unread = sum(s["n"] - s["m"] for s in st)
    h = sum(s["h"] for s in st)
    O = sum(s["O"] for s in st)
    E = sum((s["E"] for s in st), Fraction(0))
    return st, dict(rings=len(rings), labels=n, unreadable=unread, removed=n - h, edges=h,
                    matches=O, E=E)


def bridging_matches(rings):
    """Control: bridge over unreadable labels (what T861 forbids)."""
    tot = 0
    for r in rings:
        rd = [L for L in r if L["ok"]]
        for i in range(len(rd)):
            tot += rd[i]["final"] == rd[(i + 1) % len(rd)]["final"]
    return tot


def no_wrap_matches(rings):
    tot = 0
    for r in rings:
        n = len(r)
        for i in range(n - 1):
            a, b = r[i], r[i + 1]
            tot += a["ok"] and b["ok"] and a["final"] == b["final"]
    return tot


def ring_poly(s, ring):
    """Exact distribution of matches over distinct arrangements of readable finals, as an int list.

    Positions are the readable ring slots in cyclic order; flags say whether a slot is joined by an
    eligible edge to the previous one. Singleton glyphs never match so they are one placeholder
    class, multiplied by s! at the end.
    """
    n = len(ring)
    rd = [i for i in range(n) if ring[i]["ok"]]
    m = len(rd)
    cnt = s["cnt"]
    multi = sorted(c for c in cnt.values() if c > 1)
    ones = sum(1 for c in cnt.values() if c == 1)
    k = len(multi)
    cyc = (m == n)
    if cyc:
        order = list(range(n))
    else:
        j0 = next(i for i in range(n) if not ring[i]["ok"])
        order = [(j0 + 1 + t) % n for t in range(n - 1)]
        order = [i for i in order if ring[i]["ok"]]
    pos = order
    flags = [False] * m
    for t in range(1, m):
        a, b = pos[t - 1], pos[t]
        flags[t] = (b - a) % n == 1 and ring[a]["ok"] and ring[b]["ok"]
    close = cyc and True
    start_rem = tuple(multi) + (ones,)

    def run(first):
        cur = {}
        rem = list(start_rem)
        rem[first] -= 1
        cur[(tuple(rem), first)] = {0: 1}
        for t in range(1, m):
            new = {}
            for (rem, last), poly in cur.items():
                for j in range(k + 1):
                    if rem[j] == 0:
                        continue
                    r2 = rem[:j] + (rem[j] - 1,) + rem[j + 1:]
                    sh = 1 if (flags[t] and last == j and j < k) else 0
                    d = new.setdefault((r2, j), {})
                    for key, v in poly.items():
                        d[key + sh] = d.get(key + sh, 0) + v
            cur = new
        res = {}
        for (rem, last), poly in cur.items():
            sh = 1 if (close and last == first and first < k) else 0
            for key, v in poly.items():
                res[key + sh] = res.get(key + sh, 0) + v
        return res

    total = {}
    firsts = range(k + 1) if cyc else range(k + 1)
    if cyc:
        for f in firsts:
            if start_rem[f] == 0:
                continue
            for key, v in run(f).items():
                total[key] = total.get(key, 0) + v
    else:
        # linear: place first element over all classes
        for f in firsts:
            if start_rem[f] == 0:
                continue
            for key, v in run(f).items():
                total[key] = total.get(key, 0) + v
    mult = factorial(ones)
    top = max(total) if total else 0
    poly = [0] * (top + 1)
    for key, v in total.items():
        poly[key] = v * mult
    return poly


def convolve(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def arrangements(cnt):
    m = sum(cnt.values())
    d = 1
    for c in cnt.values():
        d *= factorial(c)
    return factorial(m) // d


def exact_tail(rings, st, O):
    tot = [1]
    N = 1
    for r, s in zip(rings, st):
        p = ring_poly(s, r)
        assert sum(p) == arrangements(s["cnt"]), (sum(p), arrangements(s["cnt"]))
        tot = convolve(tot, p)
        N *= arrangements(s["cnt"])
    assert sum(tot) == N
    mean = Fraction(sum(i * v for i, v in enumerate(tot)), N)
    ge = sum(tot[O:])
    eq = tot[O] if O < len(tot) else 0
    return Fraction(ge, N), Fraction(eq, N), mean, tot, N


def mc_tail(rings, st, O, draws, seed):
    rng = random.Random(seed)
    prep = []
    for r, s in zip(rings, st):
        n = len(r)
        slots = [i for i in range(n) if r[i]["ok"]]
        fin = [r[i]["final"] for i in slots]
        pairs = [(i, (i + 1) % n) for (i, j, el, mt) in s["edges"] if el]
        prep.append((n, slots, fin, pairs))
    ge = 0
    eq = 0
    total = 0
    for _ in range(draws):
        x = 0
        for n, slots, fin, pairs in prep:
            f = fin[:]
            rng.shuffle(f)
            arr = [None] * n
            for i, g in zip(slots, f):
                arr[i] = g
            for i, j in pairs:
                if arr[i] == arr[j]:
                    x += 1
        total += x
        if x >= O:
            ge += 1
        if x == O:
            eq += 1
    return Fraction(1 + ge, draws + 1), eq, Fraction(total, draws)


def brute_poly(s, ring):
    """Full enumeration of distinct arrangements for small rings (check of ring_poly)."""
    n = len(ring)
    slots = [i for i in range(n) if ring[i]["ok"]]
    fin = [ring[i]["final"] for i in slots]
    pairs = [(i, j) for (i, j, el, mt) in s["edges"] if el]
    dist = {}
    for perm in set(itertools.permutations(fin)):
        arr = {}
        for i, g in zip(slots, perm):
            arr[i] = g
        x = sum(1 for i, j in pairs if arr[i] == arr[j])
        dist[x] = dist.get(x, 0) + 1
    top = max(dist)
    return [dist.get(i, 0) for i in range(top + 1)]


def brute_E(s, ring):
    """Expectation over all ordered pairs of readable labels (T861's stated alternative)."""
    n = len(ring)
    rd = [L["final"] for L in ring if L["ok"]]
    m = len(rd)
    tot = 0
    for a in range(m):
        for b in range(m):
            if a != b and rd[a] == rd[b]:
                tot += 1
    return Fraction(s["h"] * tot, m * (m - 1))


def fmt(fr, nd=6):
    return f"{float(fr):.{nd}f}"


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    dl, out = sys.argv[1], sys.argv[2]
    lower_priority()
    os.makedirs(out, exist_ok=True)
    loci, stray = read_loci(os.path.join(dl, "ZL3b-n.txt"))
    conv = dict(BASE)
    rings = build_rings(loci, conv)
    st, S = summarize(rings)

    rrows = []
    erows = []
    for ri, (r, s) in enumerate(zip(rings, st), 1):
        first = r[0]
        rrows.append([ri, first["page"], first["typ"], s["n"], s["m"], s["n"] - s["m"], s["h"],
                      s["O"], fmt(s["E"]), first["line"], r[-1]["line"],
                      " ".join(str(L["num"]) for L in r),
                      " ".join(L["final"] if L["ok"] else "?" for L in r)])
        for (i, j, el, mt) in s["edges"]:
            a, b = r[i], r[j]
            erows.append([ri, first["page"], i, a["num"], b["num"], a["line"], b["line"],
                          int(el), int(mt), a["final"] or "?", b["final"] or "?"])
    write_csv(os.path.join(out, "rings.csv"),
              ["ring", "page", "type", "labels", "readable", "unreadable", "eligible_edges",
               "matches", "expected", "first_line", "last_line", "locus_order", "finals"], rrows)
    write_csv(os.path.join(out, "edges.csv"),
              ["ring", "page", "pos_a", "locus_a", "locus_b", "line_a", "line_b", "eligible",
               "match", "final_a", "final_b"], erows)

    pe, peq, mean, dist, N = exact_tail(rings, st, S["matches"])
    pmc, ties, mmean = mc_tail(rings, st, S["matches"], 9999, 1027)
    summ = [["rings", S["rings"]], ["labels", S["labels"]], ["unreadable", S["unreadable"]],
            ["edges_removed", S["removed"]], ["eligible_edges", S["edges"]],
            ["matches", S["matches"]], ["expected", fmt(S["E"], 6)],
            ["expected_exact", f"{S['E'].numerator}/{S['E'].denominator}"],
            ["O_over_E", fmt(Fraction(S["matches"]) / S["E"], 4)],
            ["exact_mean_of_null", fmt(mean, 6)],
            ["p_exact_upper_tail_ge", fmt(pe, 6)], ["p_exact_ties", fmt(peq, 6)],
            ["p_mc_9999_seed1027", fmt(pmc, 4)], ["mc_ties", ties], ["mc_mean", fmt(mmean, 3)],
            ["stray_locus_lines_unparsed", stray]]
    write_csv(os.path.join(out, "summary.csv"), ["quantity", "value"], summ)
    write_csv(os.path.join(out, "null_distribution.csv"), ["matches", "arrangements_share"],
              [[i, fmt(Fraction(v, N), 8)] for i, v in enumerate(dist) if v])

    # toggle sweep
    sweep = []
    for key, vals in [("typekey", ["type", "marker+type"]), ("clock12", ["mod", "raw"]),
                      ("bracket", ["first", "second"]), ("unreadable", ["non_az", "qmark_at"]),
                      ("tokenizer", ["left", "right", "letter"]), ("tie", ["num", "str"]),
                      ("pages", ["all", "rv_only"]), ("runrule", ["clock", "reviewed"]),
                      ("space", ["split", "keep"])]:
        for v in vals:
            c = dict(BASE)
            c[key] = v
            rg = build_rings(loci, c)
            _, X = summarize(rg)
            sweep.append([key, v, "base" if v == BASE[key] else "toggle", X["rings"], X["labels"],
                          X["unreadable"], X["removed"], X["edges"], X["matches"], fmt(X["E"], 3)])
    write_csv(os.path.join(out, "sweep.csv"),
              ["convention", "value", "role", "rings", "labels", "unreadable", "removed",
               "edges", "matches", "expected"], sweep)

    # controls and brute-force checks
    ctrl = [["bridge_unreadable_matches", bridging_matches(rings)],
            ["no_closing_edge_matches", no_wrap_matches(rings)]]
    bad = 0
    nsmall = 0
    for r, s in zip(rings, st):
        if s["m"] <= 8:
            nsmall += 1
            if brute_poly(s, r) != ring_poly(s, r):
                bad += 1
        if brute_E(s, r) != s["E"]:
            bad += 1
    ctrl += [["rings_enumerated_m_le_8", nsmall], ["brute_force_disagreements", bad]]
    write_csv(os.path.join(out, "controls.csv"), ["control", "value"], ctrl)


if __name__ == "__main__":
    main()
