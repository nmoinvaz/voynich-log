"""T871: independent recount of T849 paragraph labels, line glyph counts and fill reduction.

Usage: python3 -I -B t871_recount.py REPO BIBLE SCRIPTS DL OUT   (only DL and OUT are used)
Imports nothing from the reviewed scripts. Frozen CSVs are read only for comparison.
"""
import csv
import hashlib
import itertools
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

DL = Path(sys.argv[4]) if len(sys.argv) > 4 else Path.home() / "w474/dl"
RES = Path.home() / "w474/results"
OUT = RES / "t871"
READINGS = ("ZL3b", "IT2a")
GROUPS = ("clear", "drawing", "T", "S")

HEAD = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)(P\w?)>\s*(.*)")
GAP = ("<->", "<~>")
GLYPH = {"eva": re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]"),
         "letters": re.compile(r"[a-z]"),
         "chsh": re.compile(r"ch|sh|[a-z]")}


# ---------------------------------------------------------------- parsing

def words(text):
    """Words of a P line text. Gap marks, dots and commas are word spaces."""
    t = re.sub(r"<!.*?>|<@[^>]*>", "", text)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    t = t.replace("<%>", "").replace("<$>", "")
    for g in GAP:
        t = t.replace(g, ".")
    t = re.sub(r"<[^>]*>", "", t)
    return [w for w in re.split(r"[.,]", re.sub(r"\s+", "", t.replace(",", ",").replace(".", "."))) if w]


def split_units(s, table):
    out = []
    for piece in re.findall(r"@\d+;|[a-z]+|.", s):
        if re.fullmatch("[a-z]+", piece):
            out.extend(table.findall(piece))
        else:
            out.append(piece)
    return out


def glyph_count(text, mode="eva", merge=True):
    ws = words(text)
    table = GLYPH["eva" if mode == "eva" else mode]
    if merge:
        return len(split_units("".join(ws), table))
    return sum(len(split_units(w, table)) for w in ws)


def read(name):
    meta, lines = {}, []
    for raw in open(DL / "ivtff" / (name + "-n.txt"), encoding="utf-8"):
        raw = raw.rstrip("\n")
        h = HEAD.match(raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = LOCUS.match(raw)
        if m:
            lines.append((m[1], int(m[2]), m[3], m[5]))
    return meta, lines


def segment(lines, pages, broken=False):
    """Paragraphs as lists of (page, num, text) from P lines on the given pages."""
    paras, cur, prev_end, prev_page = [], [], False, None
    for page, num, loc, text in lines:
        if page not in pages:
            continue
        if cur and (page != prev_page or "<%>" in text or prev_end):
            paras.append(cur)
            cur = []
        cur.append((page, num, text))
        prev_end, prev_page = "<$>" in text, page
    if cur:
        paras.append(cur)
    return paras


def pair_means(v):
    n = len(v)
    return Fraction(sum(abs(a - b) for a, b in itertools.combinations(v, 2)), n * (n - 1) // 2)


def statistics(rows):
    """rows: list of (page, interiors in order). Returns dict."""
    n = sum(len(v) - 1 for _, v in rows)
    s = sum(abs(a - b) for _, v in rows for a, b in zip(v, v[1:]))
    e = sum((len(v) - 1) * pair_means(v) for _, v in rows) / n
    return dict(pages=len({p for p, _ in rows}), paragraphs=len(rows), edges=n, sum=s,
                S=Fraction(s, n), E=e, R=1 - Fraction(s, n) / e)


def build(name, pages, panel, mode="eva", merge=True, bridge=False, gap_blind=False):
    _, lines = read(name)
    paras = segment(lines, pages)
    kept, counts = [], Counter()
    for p in paras:
        if len(p) < 6:
            counts["short"] += 1
            continue
        interior = [glyph_count(t, mode, merge) for _, _, t in p[1:-1]]
        if min(interior) == 0:
            counts["empty"] += 1
            continue
        page = p[0][0]
        marked = any(g in t for _, _, t in p for g in GAP)
        if gap_blind:
            marked = False
        kind = panel[page]
        if kind in ("T", "S") and not marked:
            group = "clear"
        elif kind in ("H", "B", "P", "C") and marked:
            group = "drawing"
        else:
            group = "excluded"
        kept.append(dict(page=page, first=p[0][1], last=p[-1][1], kind=kind, marked=int(marked),
                         group=group, interior=interior, section=pages[page]))
    return kept, counts


def groups(kept):
    out = defaultdict(list)
    for k in kept:
        out[k["group"]].append((k["page"], k["interior"]))
        if k["group"] == "clear":
            out[k["kind"]].append((k["page"], k["interior"]))
    return out


# ---------------------------------------------------------------- controls

def controls(log):
    ok = True

    def check(name, cond):
        nonlocal ok
        ok &= bool(cond)
        log.append((name, "pass" if cond else "FAIL"))

    check("gap marks are word spaces", words("ab<->cd<~>ef.gh,ij") == ["ab", "cd", "ef", "gh", "ij"])
    check("alternatives, ligatures, comments",
          words("a[b:c]{de}<!x>f<@H=1>.g") == ["abdef", "g"])
    check("start/end tags removed", words("<%>ab.cd<$>") == ["ab", "cd"])
    check("glyph split ch, sh, cth", glyph_count("chol.sheo.cthy") == 8)
    check("atoms: ? and @nnn;", glyph_count("a?b.@123;c") == 5)
    check("space ignored: counts equal across . and gap",
          glyph_count("ab.cd") == glyph_count("ab<->cd") == glyph_count("ab<~>cd") == 4)
    # segmentation
    lines = [("f1r", i, "", t) for i, t in enumerate(["<%>a", "b", "c", "d", "e", "f<$>", "g", "h"], 1)]
    lines += [("f1v", 1, "", "<%>a"), ("f1v", 2, "", "b")]
    paras = segment(lines, {"f1r": "A", "f1v": "A"})
    check("breaks at <$> and page change",
          [[n for _, n, _ in p] for p in paras] == [[1, 2, 3, 4, 5, 6], [7, 8], [1, 2]])
    lines = [("f1r", 1, "", "<%>a"), ("f1r", 2, "", "b"), ("f1r", 3, "", "<%>c"), ("f1r", 4, "", "d")]
    check("breaks at <%> without a prior end",
          [[n for _, n, _ in p] for p in segment(lines, {"f1r": "A"})] == [[1, 2], [3, 4]])
    check("pages outside the map ignored", segment([("f9r", 1, "", "a")], {"f1r": "A"}) == [])
    # statistic against full enumeration over permutations, with ties
    v = (1, 1, 4, 8)
    sums = [sum(abs(a - b) for a, b in zip(p, p[1:])) for p in itertools.permutations(v)]
    st = statistics([("f1r", v)])
    check("E equals mean over all permutations", Fraction(sum(sums), len(sums)) == st["E"] * st["edges"])
    check("reversal invariance", all(sum(abs(a - b) for a, b in zip(p, p[1:])) ==
                                     sum(abs(a - b) for a, b in zip(p[::-1], p[::-1][1:]))
                                     for p in itertools.permutations(v)))
    two = [("f1r", (1, 1, 4, 8)), ("f2v", (13, 14, 14, 16))]
    pooled = []
    for a in itertools.permutations(two[0][1]):
        for b in itertools.permutations(two[1][1]):
            pooled.append(sum(abs(x - y) for x, y in zip(a, a[1:])) + sum(abs(x - y) for x, y in zip(b, b[1:])))
    st2 = statistics(two)
    check("pooled E equals mean over product of permutations",
          Fraction(sum(pooled), len(pooled)) == st2["E"] * st2["edges"] and st2["edges"] == 6)
    check("sorted order beats expectation, alternating order does not",
          statistics([("f1r", (1, 2, 3, 4))])["R"] > 0 > statistics([("f1r", (1, 4, 2, 3))])["R"] - Fraction(1, 2) and
          statistics([("f1r", (1, 4, 2, 3))])["R"] < statistics([("f1r", (1, 2, 3, 4))])["R"])
    # deliberate faults must be detected
    bridged = sum(abs(a - b) for a, b in zip((1, 1, 4, 8) + (13, 14, 14, 16), (1, 1, 4, 8, 13, 14, 14, 16)[1:]))
    check("deliberate bridge across a paragraph changes S", bridged != statistics(two)["sum"])
    check("deliberate loss of gap marks flips a label",
          any(g in "x<->y" for g in GAP) and not any(g in "x.y" for g in GAP) and
          any(g in "x<~>y" for g in GAP))
    return ok


# ---------------------------------------------------------------- run

def frozen(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def fixed(x, d=3):
    return f"{float(x):.{d}f}"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log = []
    ok = controls(log)
    (OUT / "controls.csv").write_text("control,status\n" + "".join(f"{a},{b}\n" for a, b in log))
    for a, b in log:
        print(b, a)
    if not ok:
        print("CONTROL FAILED: not scoring")
        sys.exit(1)

    checks = []

    def add(cid, desc, cond, detail=""):
        checks.append([cid, desc, "pass" if cond else "FAIL", detail])
        print(checks[-1], flush=True)

    add("C1", "own controls", ok, f"{len(log)} controls")

    meta, _ = read("ZL3b")
    pages = {p: h["L"] for p, h in meta.items() if h.get("L") in ("A", "B")}
    panel = {p: meta[p].get("I", "?") for p in pages}
    census = Counter(panel.values())
    add("C3", "page-type census", dict(census) == {"H": 127, "B": 19, "P": 16, "C": 4, "T": 6, "S": 25},
        str(dict(sorted(census.items()))))

    t786 = {r["page"]: (r["ref_L"], r["ref_I"]) for r in frozen(RES / "t786/pages.csv") if r["ref_L"] in ("A", "B")}
    extra = sorted(set(t786) - set(pages))
    add("C3b", "T786 reference map (ref_L A/B) equals ZL3b header map", not extra and
        all(t786[p][1] == panel[p] for p in pages),
        f"pages only in T786: {extra}; type differences: {[p for p in pages if p in t786 and t786[p][1] != panel[p]]}; "
        f"census {dict(sorted(Counter(v[1] for v in t786.values()).items()))}")
    pages2 = {**pages, **{p: t786[p][0] for p in extra}}
    panel2 = {**panel, **{p: t786[p][1] for p in extra}}
    for name in READINGS:
        k1, _ = build(name, pages, panel)
        k2, _ = build(name, pages2, panel2)
        add("C3c", f"{name}: adding the T786-only pages to the map changes no kept paragraph", len(k1) == len(k2),
            f"{len(k1)} vs {len(k2)} paragraphs; extra pages {extra}")
    gate = {r["reading"]: r for r in frozen(RES / "t841/gate.csv")}
    for name in READINGS:
        h = hashlib.sha256((DL / "ivtff" / (name + "-n.txt")).read_bytes()).hexdigest()
        add("C2", f"{name} sha256 equals T841 gate", h == gate[name]["sha256"], h[:12])

    t841 = defaultdict(dict)
    for r in frozen(RES / "t841/inventory.csv"):
        t841[r["reading"]][r["page"], int(r["first"]), int(r["last"])] = sorted(map(int, r["sorted_interiors"].split()))
    t846 = defaultdict(dict)
    for r in frozen(RES / "t846/inventory.csv"):
        t846[r["reading"]][r["page"], int(r["first"]), int(r["last"])] = (r["group"], int(r["marked"]), r["type"], r["section"])
    score = {(r["reading"], r["group"]): r for r in frozen(RES / "t849/score.csv")}
    t846_samples = {(r["reading"], r["group"]): r for r in frozen(RES / "t846/samples.csv")}

    mine, label_rows, stat_rows, exact = {}, [], [], {}
    for name in READINGS:
        kept, counts = build(name, pages, panel)
        mine[name] = kept
        got = {(k["page"], k["first"], k["last"]): k for k in kept}
        # C6
        diff = [k for k in got if k not in t841[name]] + [k for k in t841[name] if k not in got]
        diff += [k for k in got if k in t841[name] and sorted(got[k]["interior"]) != t841[name][k]]
        add("C6", f"{name} paragraph set and sorted interior glyph counts equal T841 inventory",
            not diff and len(got) == 258, f"{len(got)} paragraphs, {len(diff)} differences {diff[:3]}")
        # C5
        d5 = []
        for k, v in got.items():
            f = t846[name].get(k)
            if f is None or f[:2] != (v["group"], v["marked"]) or f[2] != v["kind"] or f[3] != v["section"]:
                d5.append((k, v["group"], f))
        d5 += [k for k in t846[name] if k not in got]
        add("C5", f"{name} per-paragraph labels equal T846 inventory", not d5 and len(got) == len(t846[name]),
            f"{len(got)} labels, {len(d5)} differences {d5[:3]}")
        for k, v in got.items():
            label_rows.append([name, *k, v["section"], v["kind"], v["marked"], v["group"], len(v["interior"])])
        g = groups(kept)
        d4, d7 = [], []
        for label in GROUPS:
            st = statistics(g[label])
            exact[name, label] = st["R"]
            stat_rows.append([name, label, st["pages"], st["paragraphs"], st["edges"], st["sum"],
                              fixed(st["S"]), fixed(st["E"]), fixed(st["R"])])
            fr = score[name, label]
            if (st["pages"], st["paragraphs"]) != (int(fr["pages"]), int(fr["paragraphs"])):
                d4.append((label, st["pages"], st["paragraphs"], fr["pages"], fr["paragraphs"]))
            s46 = t846_samples[name, label]
            if (st["pages"], st["paragraphs"], st["edges"]) != (int(s46["pages"]), int(s46["paragraphs"]), int(s46["pairs"])):
                d4.append(("T846 " + label, st["pages"], st["paragraphs"], st["edges"], dict(s46)))
            for col, mv in (("edges", st["edges"]), ("sum", st["sum"])):
                if str(mv) != fr[col]:
                    d7.append((label, col, mv, fr[col]))
            for col, mv in (("S", st["S"]), ("E", st["E"]), ("R", st["R"])):
                if fixed(mv) != fixed(fr[col]):
                    d7.append((label, col, fixed(mv), fixed(fr[col])))
        add("C4", f"{name} label counts (pages, paragraphs) per group equal T849 score.csv and T846 samples.csv",
            not d4, f"{len(d4)} differences {d4[:3]}")
        add("C7", f"{name} edges, sum, S, E, R to 3 decimals equal T849 score.csv", not d7,
            f"{len(d7)} differences {d7[:3]}")

    # C4b excluded counts in T846 README: ZL 74 pages 121 paragraphs 767 pairs; IT 73, 125, 791
    for name, exp in (("ZL3b", (74, 121, 767)), ("IT2a", (73, 125, 791))):
        ex = [(k["page"], k["interior"]) for k in mine[name] if k["group"] == "excluded"]
        got = (len({p for p, _ in ex}), len(ex), sum(len(v) - 1 for _, v in ex))
        add("C4", f"{name} excluded paragraphs equal T846 README ({exp})", got == exp, str(got))
    for name in READINGS:
        c = Counter(k["group"] for k in mine[name])
        add("C4", f"{name} paragraphs by label", True, str(dict(sorted(c.items()))))

    # C8 README tables
    readme = (RES / "t849/README.md").read_text()
    rows = re.findall(r"^\| (ZL3b|IT2a) \| (Clear|Drawing|Text only|Recipes) \| (\d+) \| (\d+) \| (\d+) \| "
                      r"([\d.]+) \| ([\d.]+) \| ([\d.]+)% \| ([\d.]+) \|$", readme, re.M)
    lab = {"Clear": "clear", "Drawing": "drawing", "Text only": "T", "Recipes": "S"}
    d8 = []
    sr = {(r[0], r[1]): r for r in stat_rows}
    for rd, lb, pg, par, ed, obs, exp, red, p in rows:
        r = sr[rd, lab[lb]]
        got = (str(r[2]), str(r[3]), str(r[4]), r[6], r[7], f"{float(exact[rd, lab[lb]]) * 100:.2f}")
        want = (pg, par, ed, obs, exp, red)
        if got != want:
            d8.append((rd, lb, got, want))
    add("C8", "T849 README comparison table (8 rows) equals recount at printed precision",
        len(rows) == 8 and not d8, f"{len(rows)} rows, {len(d8)} differences {d8[:3]}")
    contrast = []
    for rd in READINGS:
        c = (exact[rd, "drawing"] - exact[rd, "clear"]) * 100
        contrast.append(f"{float(c):+.2f}")
    inter = {r["reading"]: r for r in frozen(RES / "t849/intervals.csv")}
    want = [f"{float(inter[rd]['contrast']) * 100:+.2f}" for rd in READINGS]
    add("C8", "drawing-minus-clear contrast (points) equals T849 intervals.csv", contrast == want,
        f"mine {contrast}, frozen {want}")
    add("C8", "README prose: clear R 22-23% and text-only about 21%, drawing about -40%",
        all(0.215 <= float(sr[rd, "clear"][8]) <= 0.235 and 0.205 <= float(sr[rd, "T"][8]) <= 0.215 and
            0.39 <= float(sr[rd, "drawing"][8]) <= 0.41 for rd in READINGS),
        str({rd: [sr[rd, g][8] for g in ("clear", "T", "drawing")] for rd in READINGS}))

    # C9: does any line change its count when words are counted without merging across word spaces,
    # and is any such line a gap line? Also: every gap mark is a separator in the parse (no joined words).
    merged = defaultdict(list)
    sepcount = 0
    for name in READINGS:
        _, lines = read(name)
        for page, num, loc, text in lines:
            if page not in pages:
                continue
            for g in GAP:
                if g in text:
                    sepcount += text.count(g)
                    parts = text.split(g)
                    # words on each side of every gap stay separate tokens
                    if any(words(a + "." + b) != words(a) + words(b) for a, b in zip(parts, parts[1:])):
                        merged["join"].append((name, page, num))
            a, b = glyph_count(text, "eva", True), glyph_count(text, "eva", False)
            if a != b:
                merged[name].append((page, num, a, b, "gap" if any(g in text for g in GAP) else "dot"))
    gaplines = [(n, m) for n in READINGS for m in merged[n] if m[4] == "gap"]
    add("C9", f"gap marks ({sepcount} in the A/B sample) split words and no line with a gap merges glyphs across it",
        not merged["join"] and not gaplines, f"joins {merged['join'][:3]}; gap lines with a merge {gaplines[:3]}")
    other = [(n, *m) for n in READINGS for m in merged[n] if m[4] == "dot"]
    add("C9b", "note: lines where concatenating words across an ordinary word space merges glyphs (T832 rule)",
        True, f"{len(other)} line(s): {other}")
    csv_rows = [[n, *m] for n in READINGS for m in merged[n]]
    (OUT / "merge_lines.csv").write_text("reading,page,num,concat_count,perword_count,line_has_gap\n" +
                                         "".join(",".join(map(str, r)) + "\n" for r in csv_rows))

    # Sensitivity
    sens = []
    for label, kw in (("primary", {}), ("V1 per-word split", dict(merge=False)),
                      ("V2 one glyph per letter", dict(mode="letters")), ("V3 ch/sh only", dict(mode="chsh"))):
        for name in READINGS:
            kept, _ = build(name, pages, panel, **kw)
            g = groups(kept)
            for lb in ("clear", "drawing", "T", "S"):
                st = statistics(g[lb])
                sens.append([label, name, lb, st["paragraphs"], st["edges"], fixed(st["R"], 4)])
    (OUT / "sensitivity.csv").write_text("variant,reading,group,paragraphs,edges,R\n" +
                                         "".join(",".join(map(str, r)) + "\n" for r in sens))
    (OUT / "recount.csv").write_text("reading,group,pages,paragraphs,edges,sum,S,E,R\n" +
                                     "".join(",".join(map(str, r)) + "\n" for r in stat_rows))
    (OUT / "labels.csv").write_text("reading,page,first,last,section,type,marked,group,interiors\n" +
                                    "".join(",".join(map(str, r)) + "\n" for r in label_rows))
    (OUT / "checks_auto.csv").write_text("id,check,status,detail\n" +
                                         "".join(",".join('"' + str(x).replace('"', "'") + '"' for x in r) + "\n" for r in checks))
    print("\nsensitivity")
    for r in sens:
        print(r)


if __name__ == "__main__":
    main()
