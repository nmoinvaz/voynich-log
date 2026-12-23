#!/usr/bin/env python3
"""Exploratory, run after the results were seen: which parse variants give the reported tables?"""
import itertools
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1364_checks as c  # noqa: E402
import t1364_recount as blind  # noqa: E402

AXES = {
    "apostrophe": ("reject", "strip"),
    "braces": ("keep contents", "delete contents", "reject"),
    "at": ("reject", "keep"),
    "unreadable": ("reject", "keep"),
    "comma": ("break", "join"),
    "tilde": ("remove", "break"),
    "pages": ("rv", "all"),
}


def parse(v, raw_lines):
    lang, out = {}, []
    page_re = (re.compile(r"^<(f\d+[rv]\d?)>\s.*\$L=([AB])") if v["pages"] == "rv"
               else re.compile(r"^<(f\w+)>\s+<!.*\$L=([AB])"))
    for raw in raw_lines:
        m = page_re.match(raw)
        if m:
            lang[m.group(1)] = m.group(2)
            continue
        m = blind.LOCUS.match(raw)
        if not (m and lang.get(m.group(1)) == "B" and m.group(4).startswith("P")):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m.group(5)).replace("<->", ".")
        if v["tilde"] == "break":
            t = t.replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        if v["braces"] == "keep contents":
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
        elif v["braces"] == "delete contents":
            t = re.sub(r"\{[^}]*\}", "", t)
        if v["apostrophe"] == "strip":
            t = t.replace("'", "")
        if v["at"] == "keep":
            t = re.sub(r"@\d+;", "z", t)
        if v["unreadable"] == "keep":
            t = t.replace("?", "z")
        t = t.replace(",", "." if v["comma"] == "break" else "")
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append((m.group(1), "<$>" in m.group(5), words))
    return out


def tables(lines):
    size = lambda l: sum(len(c.UNIT.findall(w)) for w in l[2])
    pages = {}
    for l in lines:
        pages.setdefault(l[0], []).append(size(l))
    median = {p: statistics.median(s) for p, s in pages.items()}

    def by_words(l):
        n = len(l[2])
        return "<=6" if n <= 6 else "7-9" if n <= 9 else "10+"

    def by_fill(l):
        f = size(l) / median[l[0]]
        return "<0.8" if f < 0.8 else "0.8-1.0" if f < 1.0 else ">1.0"

    res = {}
    for task, band_of, bands in (("T131", by_words, ("<=6", "7-9", "10+")),
                                 ("T136", by_fill, ("<0.8", "0.8-1.0", ">1.0"))):
        for band, nf, hf, sf, no, ho, so, ratio in blind.table(lines, band_of, bands):
            res[task, band] = (str(nf), f"{100 * sf:.1f}", str(no), f"{100 * so:.1f}", f"{ratio:.2f}")
    return res


def main():
    raw_lines = blind.logical_lines(blind.DATA)
    found = []
    for values in itertools.product(*AXES.values()):
        v = dict(zip(AXES, values))
        res = tables(parse(v, raw_lines))
        miss = {t: sum(a != b for k, r in c.REPORT.items() if k[0] == t for a, b in zip(r[:5], res[k]))
                for t in ("T131", "T136")}
        found.append((miss["T131"] + miss["T136"], miss["T131"], miss["T136"], v, res))
    found.sort(key=lambda f: f[:3])
    print(f"variants {len(found)}")
    for total, a, b, v, res in found[:6]:
        print(f"misses {total} (T131 {a}, T136 {b})", "; ".join(f"{k}={x}" for k, x in v.items()))
    print("closest variant")
    for k, r in found[0][4].items():
        print(*k, *r)


if __name__ == "__main__":
    main()
