"""T1018 checks: compare the independent recount with T885's published tables.
usage: t1018_checks.py IVTFF_DIR T885_DIR OUT_DIR
Reads T885's README figures (typed below from its table) and its margins.csv; no T885 code.
"""
import csv
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1018_recount as rc  # noqa: E402  (own script)

ivtff, t885, out = sys.argv[1:4]
README = {  # results/t885/README.md table: pages, short, expected, share, expected share, upper p
    ("ZL3b", "last"): (131, 33, "61.78", "25.19", "47.16", "0.9999999891"),
    ("IT2a", "last"): (136, 49, "64.62", "36.03", "47.51", "0.9985173624"),
    ("ZL3b", "first"): (131, 69, "61.78", "52.67", "47.16", "0.1026654"),
    ("IT2a", "first"): (136, 64, "64.62", "47.06", "47.51", "0.5813470"),
}
VARIABLE = {"ZL3b": 119, "IT2a": 127}
FILES = dict(rc.READINGS)
rows = []


def add(reading, boundary, check, mine, ref, ok, where=""):
    rows.append([reading, boundary, check, mine, ref, "pass" if ok else "FAIL", where])


def loc(fname, line):
    return "dl/ivtff/%s:%d" % (fname, line)


for boundary in ("bracket", "marks"):
    score = {(r["reading"], r["edge"]): r for r in csv.DictReader(open("%s/score_%s.csv" % (out, boundary)))}
    pages = list(csv.DictReader(open("%s/pages_%s.csv" % (out, boundary))))
    for (rd, edge), (npg, short, exp, share, eshare, p) in README.items():
        s = score[(rd, edge)]
        add(rd, boundary, "pages " + edge, s["pages"], npg, int(s["pages"]) == npg)
        add(rd, boundary, "short " + edge, s["short"], short, int(s["short"]) == short)
        add(rd, boundary, "expected %s (1 dec)" % edge, "%.1f" % float(s["expected"]), "%.1f" % float(exp),
            round(float(s["expected"]), 1) == round(float(exp), 1))
        add(rd, boundary, "expected %s (2 dec)" % edge, "%.2f" % float(s["expected"]), exp,
            "%.2f" % float(s["expected"]) == exp)
        add(rd, boundary, "share %s (%%)" % edge, "%.2f" % (100 * int(s["short"]) / int(s["pages"])), share,
            "%.2f" % (100 * int(s["short"]) / int(s["pages"])) == share)
        add(rd, boundary, "expected share %s (%%)" % edge, "%.2f" % (100 * float(s["expected_share"])), eshare,
            "%.2f" % (100 * float(s["expected_share"])) == eshare)
        digits = len(p.split(".")[1])
        mine = "%.*f" % (digits, float(s["upper_p"]))
        add(rd, boundary, "upper p %s (%d dec)" % (edge, digits), mine, p, mine == p)
    for rd in FILES:
        v = int(score[(rd, "last")]["variable"])
        add(rd, boundary, "variable pages", v, VARIABLE[rd], v == VARIABLE[rd])
    ref = {(r["reading"], r["page"]): r for r in csv.DictReader(open(t885 + "/margins.csv"))}
    mine = {(r["reading"], r["page"]): r for r in pages}
    for key in sorted(set(ref) | set(mine)):
        a, b = mine.get(key), ref.get(key)
        rd, pg = key
        if a is None or b is None:
            add(rd, boundary, "page set " + pg, "present" if a else "absent", "present" if b else "absent", False)
            continue
        ok = (a["paragraphs"], a["below_mean"]) == (b["paragraphs"], b["below_mean"])
        if not ok:
            # first line of the page's paragraphs: header line of the page
            add(rd, boundary, "margins " + pg, "%s paragraphs, %s below mean (lengths %s)" % (
                a["paragraphs"], a["below_mean"], a["lengths"]),
                "%s paragraphs, %s below mean" % (b["paragraphs"], b["below_mean"]), False,
                loc(FILES[rd], int(a["header_line"])) + " ; " + loc(FILES[rd], int(a["last_para_line"])))
    add("both", boundary, "pages compared with margins.csv", len(mine), len(ref), len(mine) == len(ref))

# fRos and other non-numeric pages: would any join the sample if the numeric filter were dropped?
for rd, fname in rc.READINGS:
    extra = []
    for p in rc.parse("%s/%s" % (ivtff, fname), "bracket"):
        if p["hand"] in ("1", "2", "3", "4", "5") and p["lang"] in ("A", "B") and p["quire"] != "T" \
                and len(p["paras"]) >= 2 and not rc.eligible(p):
            extra.append(p["name"])
    add(rd, "bracket", "pages added if numeric-folio filter dropped", len(extra), 0, not extra,
        ";".join(extra))

HASH = {"ZL3b": "a9d32d35cd289f89386c778aa95eedcc1b3ed1fa59b515933b58ee16e4ed52e3",
        "IT2a": "c6789305a014b3a001be257c3534615a120a5561ea6dba56f4c6112f6b3ec2c2"}
PAIRS = {"ZL3b": 251, "IT2a": 282}
for boundary in ("bracket", "marks"):
    for rd in FILES:
        pg = [r for r in csv.DictReader(open("%s/pages_%s.csv" % (out, boundary))) if r["reading"] == rd]
        tup = sorted((r["page"], 1, int(r["paragraphs"]) - 1, int(r["below_mean"])) for r in pg)
        h = hashlib.sha256(repr(tup).encode()).hexdigest()
        add(rd, boundary, "margin tuple sha256", h[:16], HASH[rd][:16], h == HASH[rd])
        pairs = sum(t[2] for t in tup)
        add(rd, boundary, "adjacent pairs", pairs, PAIRS[rd], pairs == PAIRS[rd])

causes = {}
for r in rows:
    if r[2].startswith("margins ") and r[5] == "FAIL":
        causes[(r[0], r[1])] = r[6]
for r in rows:
    if r[5] == "FAIL" and not r[6] and (r[0], r[1]) in causes:
        r[6] = causes[(r[0], r[1])]

with open(out + "/checks.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow("reading boundary check recount t885 status where".split())
    w.writerows(rows)
fails = [r for r in rows if r[5] == "FAIL"]
for b in ("bracket", "marks"):
    n = [r for r in rows if r[1] == b]
    print(b, len(n), "checks,", sum(r[5] == "FAIL" for r in n), "fail")
for r in fails:
    print(r)
