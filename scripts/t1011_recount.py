"""T1011: independent recount of T910's paragraph self-repeat excess (issue #614).

Standard library only. Reads dl/ivtff and results/t910/REPORT.md (reported values). Does not import T910 code.
Usage: python -I scripts/t1011_recount.py [--dl DIR] [--out DIR] [--phase ladder|score]
"""
import argparse
import csv
import json
import os
import random
import re
import sys
from collections import Counter
from fractions import Fraction

CELLS = [("ZL3b", "A"), ("IT2a", "A"), ("ZL3b", "B"), ("IT2a", "B")]
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
MARGINS = {  # issue #513 body, order ZL A, IT A, ZL B, IT B
    ("ZL3b", "A"): dict(pages=82, paras=202, words=8886, excess="2.29"),
    ("IT2a", "A"): dict(pages=83, paras=208, words=8755, excess="2.56"),
    ("ZL3b", "B"): dict(pages=73, paras=466, words=22295, excess="3.76"),
    ("IT2a", "B"): dict(pages=74, paras=467, words=22051, excess="4.60"),
}
DRAWS = 1000
BASE = dict(
    para_start="pct_marker",   # pct_marker | marker | pct_at | pct
    end_dollar=0,
    keep_short=0,
    gap_join=0,
    comma_join=0,
    apos=0,
    at_keep=0,
    lang_inherit=0,
    ws_split=0,
    at_literal=0,
    offset_min=0,
    tilde_gap=0,
    draw_order="draw_page",    # draw_page | page_draw
)

LOCUS = re.compile(r"^<(f\w+)\.(\w+),(.)(\w)(\w)>\s*(.*?)\s*$")
HEAD = re.compile(r"^<(f\w+)>\s+<!(.*)>")
COMMENT = re.compile(r"<![^>]*>")
TAG = re.compile(r"<[^>]*>")
ALT = re.compile(r"\[([^\]:]*)(?::[^\]]*)?\]")


def read_pages(path, opts):
    pages = []
    cur = None
    prev_lang = None
    with open(path, encoding="latin-1", newline="") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.rstrip("\r\n")
            m = HEAD.match(line)
            if m and "." not in m.group(1):
                lm = re.search(r"\$L=(\S)", m.group(2))
                lang = lm.group(1) if lm else None
                if lang is None and opts["lang_inherit"]:
                    lang = prev_lang
                if lang is not None:
                    prev_lang = lang
                cur = dict(name=m.group(1), lang=lang, head=lineno, lines=[])
                pages.append(cur)
                continue
            m = LOCUS.match(line)
            if m and cur is not None and m.group(4) == "P":
                cur["lines"].append((lineno, m.group(3), m.group(6)))
    return pages


def words_of(text, opts):
    t = COMMENT.sub("", text)
    t = t.replace("<%>", "").replace("<$>", "")
    if opts["tilde_gap"]:
        t = t.replace("<~>", "<->")
    t = t.replace("<->", "" if opts["gap_join"] else ".")
    t = TAG.sub("", t)
    t = ALT.sub(r"\1", t)
    t = t.replace("{", "").replace("}", "")
    if opts["apos"]:
        t = t.replace("'", "")
    t = t.replace(",", "" if opts["comma_join"] else ".")
    out = []
    for w in (re.split(r"[.\s]+", t) if opts["ws_split"] else t.split(".")):
        w = w.strip()
        if not w:
            continue
        if "?" in w:
            continue
        if "@" in w:
            if not opts["at_keep"]:
                continue
            if not opts["at_literal"]:
                w = re.sub(r"@\d+;", "#", w)
        out.append(w)
    return out


def paragraphs(page, opts):
    """Return list of (first_lineno, words)."""
    paras = []
    need_start = True
    for lineno, marker, text in page["lines"]:
        pct = COMMENT.sub("", text).startswith("<%>")
        starts = pct or marker in "@*"
        if opts["para_start"] == "marker":
            starts = marker in "@*"
        elif opts["para_start"] == "pct_at":
            starts = pct or marker == "@"
        elif opts["para_start"] == "pct":
            starts = pct
        if need_start:
            starts = True
        if starts:
            paras.append([lineno, []])
        paras[-1][1].extend(words_of(text, opts))
        need_start = bool(opts["end_dollar"]) and text.rstrip().endswith("<$>")
    return [(a, w) for a, w in paras]


def build_cell(reading, lang, dl, opts):
    pages = read_pages(os.path.join(dl, FILES[reading]), opts)
    out = []
    for pg in pages:
        if pg["lang"] != lang:
            continue
        paras = paragraphs(pg, opts)
        big = [p for p in paras if len(p[1]) >= 10]
        if len(big) < 2:
            continue
        use = paras if opts["keep_short"] else big
        use = [p for p in use if p[1]]
        stream = [w for _, ws in use for w in ws]
        sizes = [len(ws) for _, ws in use]
        out.append(dict(name=pg["name"], head=pg["head"], stream=stream, sizes=sizes,
                        starts=[a for a, _ in use]))
    return out


def pairs(seq):
    return sum(c * (c - 1) // 2 for c in Counter(seq).values())


def cut_pairs(stream, sizes):
    total = 0
    a = 0
    for n in sizes:
        total += pairs(stream[a:a + n])
        a += n
    return total


def exact_null(pages, lo):
    """Sum over pages of the mean over all offsets of the in-paragraph pair count."""
    tot = Fraction(0)
    for pg in pages:
        s, sz = pg["stream"], pg["sizes"]
        n = len(s)
        acc = 0
        for o in range(lo, n):
            acc += cut_pairs(s[o:] + s[:o], sz)
        tot += Fraction(acc, n - lo)
    return tot


def sampled_null(pages, label, opts):
    rng = random.Random(f"910:{label}")
    vals = []
    if opts["draw_order"] == "draw_page":
        for _ in range(DRAWS):
            t = 0
            for pg in pages:
                s = pg["stream"]
                o = rng.randrange(opts["offset_min"], len(s))
                t += cut_pairs(s[o:] + s[:o], pg["sizes"])
            vals.append(t)
    else:
        per = []
        for pg in pages:
            s = pg["stream"]
            per.append([cut_pairs(s[o:] + s[:o], pg["sizes"]) for o in (rng.randrange(opts["offset_min"], len(s)) for _ in range(DRAWS))])
        vals = [sum(col) for col in zip(*per)]
    return vals


READINGS = {
    # the plan's reading, with the paragraph-start and @-code steps the ladder settled on
    "R1": dict(BASE, para_start="pct", at_keep=1),
    # conventions read from the reviewed code after the recount
    "R2": dict(BASE, para_start="pct", at_keep=1, at_literal=1, apos=1, ws_split=1, tilde_gap=1, offset_min=1),
}
LADDER = [
    ("base", {}),
    ("1 marker only", dict(para_start="marker")),
    ("2 end at <$>", dict(end_dollar=1)),
    ("3 keep short paragraphs", dict(keep_short=1)),
    ("4 <-> joins", dict(gap_join=1)),
    ("5 comma joins", dict(comma_join=1)),
    ("6 apostrophes removed", dict(apos=1)),
    ("7 @NNN; words kept", dict(at_keep=1)),
    ("8 pages without $L inherit", dict(lang_inherit=1)),
    ("a start at <%> or @", dict(para_start="pct_at")),
    ("b start at <%> only", dict(para_start="pct")),
    ("b+7", dict(para_start="pct", at_keep=1)),
    ("b+7+whitespace splits", dict(para_start="pct", at_keep=1, ws_split=1)),
    ("b+7+apostrophes+literal codes+whitespace", dict(para_start="pct", at_keep=1, at_literal=1, apos=1, ws_split=1)),
    ("b+7+<~> is a gap", dict(para_start="pct", at_keep=1, tilde_gap=1)),
    ("R2 (all of the above)", dict(READINGS["R2"])),
]


def pct2(fr):
    x = fr * 100
    neg = x < 0
    x = abs(x)
    q = (x * 100 + Fraction(1, 2)) // 1
    return ("-" if neg else "") + f"{int(q) // 100}.{int(q) % 100:02d}"


def counts_of(reading, lang, dl, opts):
    pages = build_cell(reading, lang, dl, opts)
    return pages, dict(pages=len(pages), paras=sum(len(p["sizes"]) for p in pages),
                       words=sum(len(p["stream"]) for p in pages))


def score_cell(reading, lang, dl, opts):
    pages, cnt = counts_of(reading, lang, dl, opts)
    mg = MARGINS[(reading, lang)]
    real = sum(cut_pairs(p["stream"], p["sizes"]) for p in pages)
    ex = exact_null(pages, opts["offset_min"])
    vals = sampled_null(pages, f"{reading}:{lang}:real", opts)
    smean = Fraction(sum(vals), DRAWS)
    mean_f = float(smean)
    sd = (sum((v - mean_f) ** 2 for v in vals) / (DRAWS - 1)) ** 0.5
    ex_s = Fraction(real) / smean - 1
    ex_e = Fraction(real) / ex - 1
    se = sd / DRAWS ** 0.5
    ge = sum(1 for v in vals if v >= real)
    return dict(
        counts=cnt, margins={k: mg[k] for k in ("pages", "paras", "words")},
        real_pairs=real, exact_null_mean=float(ex), sampled_null_mean=mean_f, sampled_null_sd=sd,
        excess_sampled_pct=pct2(ex_s), excess_exact_pct=pct2(ex_e),
        excess_sampled_pct_4=f"{float(ex_s) * 100:.4f}", excess_exact_pct_4=f"{float(ex_e) * 100:.4f}",
        exact_minus_sampled_in_se=f"{(float(ex) - mean_f) / se:.2f}",
        D_sampled=f"{(real - mean_f) / sd:.2f}", p_sampled=f"{(1 + ge) / (DRAWS + 1):.3f}",
        reported_excess=mg["excess"],
        pages_detail=[dict(name=p["name"], head=p["head"], sizes=p["sizes"], starts=p["starts"]) for p in pages],
    )


def reported_lines(repo):
    where = {}
    with open(os.path.join(repo, "results", "t910", "REPORT.md"), encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            m = re.match(r"\| (ZL3b|IT2a) (A|B) \|", line)
            if m:
                where[(m.group(1), m.group(2))] = i
    return where


def main():
    ap = argparse.ArgumentParser()
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--dl", default="C:/Users/nathan/Source/voynich-log/dl/ivtff")
    ap.add_argument("--out", default=os.path.join(repo, "results", "t1011"))
    ap.add_argument("--phase", choices=["ladder", "score"], default="score")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    if a.phase == "ladder":
        rows = []
        for name, change in LADDER:
            opts = dict(BASE, **change)
            for reading, lang in CELLS:
                _, c = counts_of(reading, lang, a.dl, opts)
                mg = MARGINS[(reading, lang)]
                rows.append([name, f"{reading}:{lang}", c["pages"], c["paras"], c["words"],
                             "match" if all(c[k] == mg[k] for k in c) else "differs"])
        with open(os.path.join(a.out, "ladder.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["variant", "cell", "pages", "paragraphs", "words", "vs T910 margins"])
            w.writerows(rows)
        return 0

    where = reported_lines(repo)
    res, rows = {}, []
    for rname, opts in READINGS.items():
        res[rname] = dict(options=opts, cells={})
        for reading, lang in CELLS:
            r = score_cell(reading, lang, a.dl, opts)
            res[rname]["cells"][f"{reading}:{lang}"] = r
            ref = f"results/t910/REPORT.md:{where[(reading, lang)]}"
            for k in ("pages", "paras", "words"):
                rows.append([rname, f"{reading}:{lang}", k, r["margins"][k], r["counts"][k],
                             "ok" if r["counts"][k] == r["margins"][k] else "FAIL", ref, ""])
            rows.append([rname, f"{reading}:{lang}", "excess_pct_sampled_null", r["reported_excess"],
                         r["excess_sampled_pct"], "ok" if r["excess_sampled_pct"] == r["reported_excess"] else "FAIL", ref, ""])
            rows.append([rname, f"{reading}:{lang}", "excess_pct_exact_null", r["reported_excess"],
                         r["excess_exact_pct"], "beside", ref, ""])
    for row in rows:
        if row[0] == "R1" and row[5] == "FAIL":
            cell = row[1]
            if row[2] == "excess_pct_sampled_null":
                row[7] = "R1 draw stream differs from T910 (offset 0 allowed); see README"
                continue
            fname = FILES[cell.split(":")[0]]
            a1 = {p["name"]: p for p in res["R1"]["cells"][cell]["pages_detail"]}
            a2 = {p["name"]: p for p in res["R2"]["cells"][cell]["pages_detail"]}
            diffs = [f"dl/ivtff/{fname}:{a2[n]['head']} {n} sizes {a1[n]['sizes']} -> {a2[n]['sizes']}"
                     for n in a2 if n in a1 and a1[n]["sizes"] != a2[n]["sizes"]]
            diffs += [f"dl/ivtff/{fname}:{a2[n]['head']} {n} absent in R1" for n in a2 if n not in a1]
            row[7] = "; ".join(diffs)
    with open(os.path.join(a.out, "cells.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(a.out, "checks.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "cell", "quantity", "reported", "recount", "result", "reported_at", "case"])
        w.writerows(rows)
    for row in rows:
        print(",".join(str(x) for x in row))
    return 0


if __name__ == "__main__":
    sys.exit(main())
