"""T1018: independent recount of T885 short closing paragraphs. Standard library only.

usage: t1018_recount.py IVTFF_DIR OUT_DIR [--boundary=marks|bracket|locus]
Writes pages.csv, score.csv (suffix _locus for the exploratory boundary).
Does not read any T885 output.
"""
import csv
import re
import sys
from fractions import Fraction

READINGS = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
PAGE = re.compile(r"^<(f\d+[rv]\d*)>\s*<!(.*)>\s*$")
LINE = re.compile(r"^<(f\d+[rv]\d*)\.(\d+),([@+*=&~])([A-Za-z])(\w)>\s*(.*)$")
MARK_START = "<%>"
MARK_END = "<$>"


def parse(path, boundary):
    """Return list of pages: dict(name, line, hand, lang, quire, paras=[(first_line, length)])."""
    pages = []
    cur = None
    with open(path, encoding="utf-8") as fh:
        for no, raw in enumerate(fh, 1):
            raw = raw.rstrip("\n")
            if raw.startswith("#") or not raw.strip():
                continue
            m = PAGE.match(raw)
            if m:
                attrs = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
                cur = dict(name=m.group(1), line=no, hand=attrs.get("H"), lang=attrs.get("L"),
                           quire=attrs.get("Q"), paras=[], _open=False)
                pages.append(cur)
                continue
            if raw.startswith("<f") and "," not in raw.split(">")[0]:
                # header of a non-numeric page (fRos etc.)
                m2 = re.match(r"^<(\w+)>\s*<!(.*)>", raw)
                if m2:
                    attrs = dict(re.findall(r"\$(\w)=(\S+)", m2.group(2)))
                    cur = dict(name=m2.group(1), line=no, hand=attrs.get("H"), lang=attrs.get("L"),
                               quire=attrs.get("Q"), paras=[], _open=False)
                    pages.append(cur)
                continue
            m = LINE.match(raw)
            if not m or cur is None or m.group(4) != "P":
                continue
            if m.group(1) != cur["name"]:
                raise SystemExit("line %d: locus page %s under header %s" % (no, m.group(1), cur["name"]))
            mark, text = m.group(3), m.group(6)
            if boundary == "bracket":
                if MARK_START in text:
                    cur["paras"].append([no, 0])
                    cur["_open"] = True
                if cur["_open"]:
                    cur["paras"][-1][1] += 1
                if MARK_END in text:
                    cur["_open"] = False
                continue
            if boundary == "marks":
                starts = (not cur["paras"]) or (not cur["_open"]) or text.startswith(MARK_START)
                ends = MARK_END in text
            else:
                starts = (not cur["paras"]) or (not cur["_open"]) or mark in "@*"
                ends = (mark == "=") or MARK_END in text
            if starts:
                cur["paras"].append([no, 0])
            cur["paras"][-1][1] += 1
            cur["_open"] = not ends
    return pages


def eligible(p):
    return (re.fullmatch(r"f\d+[rv]\d*", p["name"]) is not None
            and p["hand"] in ("1", "2", "3", "4", "5")
            and p["lang"] in ("A", "B")
            and p["quire"] != "T"
            and len(p["paras"]) >= 2)


def upper_tail(ps, x):
    dist = [Fraction(1)]
    for q in ps:
        new = [Fraction(0)] * (len(dist) + 1)
        for i, d in enumerate(dist):
            new[i] += d * (1 - q)
            new[i + 1] += d * q
        dist = new
    return sum(dist[x:])


def dec(fr, places=10):
    scaled = (fr.numerator * 10 ** places * 2 + fr.denominator) // (2 * fr.denominator)
    s = str(scaled).rjust(places + 1, "0")
    return s[:-places] + "." + s[-places:]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    ivtff, out = args[0], args[1]
    boundary = opts.get("boundary", "marks")
    suffix = "_" + boundary
    prow, srow = [], []
    for rname, fname in READINGS:
        pages = [p for p in parse("%s/%s" % (ivtff, fname), boundary) if eligible(p)]
        qs, firsts, lasts = [], 0, 0
        for p in pages:
            lens = [l for _, l in p["paras"]]
            n, tot = len(lens), sum(lens)
            short = [l * n < tot for l in lens]
            k = sum(short)
            qs.append(Fraction(k, n))
            firsts += short[0]
            lasts += short[-1]
            prow.append([rname, p["name"], p["line"], p["hand"], p["lang"], p["quire"], n,
                         " ".join(map(str, lens)), k, int(short[0]), int(short[-1]),
                         p["paras"][-1][0]])
        exp = sum(qs)
        variable = sum(1 for q in qs if 0 < q < 1)
        for edge, x in (("last", lasts), ("first", firsts)):
            srow.append([rname, edge, len(pages), variable, x, "%.4f" % float(exp),
                         "%.6f" % (float(exp) / len(pages)), dec(upper_tail(qs, x))])
    with open("%s/pages%s.csv" % (out, suffix), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("reading page header_line hand lang quire paragraphs lengths below_mean "
                   "first_short last_short last_para_line".split())
        w.writerows(prow)
    with open("%s/score%s.csv" % (out, suffix), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("reading edge pages variable short expected expected_share upper_p".split())
        w.writerows(srow)
    for r in srow:
        print(*r)


if __name__ == "__main__":
    main()
