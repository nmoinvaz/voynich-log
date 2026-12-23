"""Compare every number in T558's report and F631 with the recount. Usage: python3 t1268_checks.py OUTDIR"""
import csv, json, math, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)
out = sys.argv[1]
R = json.load(open(os.path.join(out, "second", "recount.json")))
md = open(os.path.join(ROOT, "results/t558/t558.md"), encoding="utf-8").read().splitlines()
rows = []


def add(name, theirs, mine, deciding, line, tol=None):
    """tol None means exact at the printed precision, else the standard error of a draw-based value."""
    src = line if isinstance(line, str) else "results/t558/t558.md:%d" % line
    text = str(theirs).rstrip("%").replace(",", "")
    num = re.fullmatch(r"[+-]?\d+(\.\d+)?", text)
    if not num:
        shown, ok, rule = str(mine), str(theirs) == str(mine), "exact"
    else:
        dec = len(num[1]) - 1 if num[1] else 0
        if tol is None:
            shown = "%.*f" % (dec, float(mine))
            ok, rule = float(shown) == float(text), "exact"
        else:
            bound = 3 * tol + 0.5 * 10 ** -dec
            shown = "%.*f" % (dec + 2, float(mine))
            ok, rule = abs(float(text) - float(mine)) <= bound, "%.5f" % bound
    rows.append([name, theirs, shown, rule, "yes" if deciding else "no", "pass" if ok else "FAIL", src])


def p_se(p, draws=10000):
    return math.sqrt(p * (1 - p) / draws)


def find(pattern, start=0):
    for i in range(start, len(md)):
        m = re.search(pattern, md[i])
        if m:
            return i + 1, m
    raise SystemExit("not found: " + pattern)


def cells(line):
    s = line.strip().strip("|").replace("\\|", "\0")
    s = re.sub(r"(\d+)\|(\d+)", lambda m: m[1] + "\0" + m[2], s)
    return [c.strip().replace("\0", "|") for c in s.split("|")]


def table(start):
    """(line number, cells) of the data rows of the first table at or after line index start."""
    i = start
    while not md[i].startswith("|"):
        i += 1
    i += 2
    while i < len(md) and md[i].startswith("|"):
        yield i + 1, cells(md[i])
        i += 1


def key(tag, s):
    return R[tag + "_" + s]


def pct(tag, s, b):
    return key(tag, s)["pct"].get(b, 0)


n, m = find(r"ZL top boundary A (\S+) B (\S+), p_max A ([\d.]+) B ([\d.]+)\.")
for i, s in enumerate("AB"):
    add("control 1 ZL %s top boundary" % s, m[1 + i], key("ZL", s)["top"], s == "B", n)
    p = key("ZL", s)["null"]["p_max"]
    add("control 1 ZL %s p_max" % s, m[3 + i], p, True, n, p_se(p))

t540 = json.load(open(os.path.join(ROOT, "results/t540/t540.json")))
for s in "AB":
    add("T540 json ZL %s split words" % s, t540["n_split"][s], key("ZL", s)["premise"]["split"], False,
        "results/t540/t540.json")
    same = (set(t540["dist"][s]) == set(key("ZL", s)["weighted"])
            and all(abs(v - key("ZL", s)["weighted"][b]) < 1e-6 for b, v in t540["dist"][s].items()))
    add("T540 json ZL %s full distribution" % s, "equal", "equal" if same else "differs", False,
        "results/t540/t540.json")

for n, c in table(find(r"^## Premise")[0]):
    s, text = c[0], c[1]
    if text == "difference":
        for name, k, v in (("regular tokens", "tok_pct", c[4]), ("regular types", "typ_pct", c[5])):
            a, b = key("IT", s)["premise"][k], key("ZL", s)["premise"][k]
            add("premise %s difference %s" % (s, name), v, a - b, True, n)
        continue
    tag = "IT" if text == "IT2a" else "ZL"
    for name, k, v in zip(("tokens", "readable %", "regular tokens %", "regular types %"),
                          ("tokens", "readable_pct", "tok_pct", "typ_pct"), c[2:]):
        add("premise %s %s %s" % (s, text, name), v, key(tag, s)["premise"][k], tag == "IT", n)

n, m = find(r"A: hapax regular (\d+), split ([\d.]+)%, split share of all hapax ([\d.]+), split hapax (\d+); "
            r"B: hapax regular (\d+), split ([\d.]+)%, split share of all hapax ([\d.]+), split hapax (\d+)")
for i, s in enumerate("AB"):
    for j, (name, k) in enumerate((("regular one-offs", "hapax_regular"), ("split %", "split_pct"),
                                   ("split % of all one-offs", "split_all_pct"), ("split words", "split"))):
        add("T529 IT2a %s %s" % (s, name), m[1 + 4 * i + j], key("IT", s)["premise"][k], True, n)

n, m = find(r"unmapped A (\d+), B (\d+); split hapax here A (\d+), B (\d+) vs T529 measure (\d+), (\d+)")
for i, s in enumerate("AB"):
    add("control 2 %s unmapped" % s, m[1 + i], key("IT", s)["premise"]["unmapped"], False, n)
    add("control 2 %s split words" % s, m[3 + i], key("IT", s)["premise"]["split"], True, n)
    add("control 2 %s T529 split words" % s, m[5 + i], key("IT", s)["premise"]["split"], True, n)

for s in "AB":
    pl = key("IT", s)["planted"]
    n, m = find(r"^4%s\. Planted boundary (\S+) \((\d+) of (\d+) available joins\): top (\S+) share ([\d.]+)%% "
                r"\(cap ([\d.]+)%%; next (\S+) ([\d.]+)%%\), p ([\d.]+)" % s)
    for j, (name, k) in enumerate((("pair", "pair"), ("planted", "n"), ("available", "avail"), ("top", "top"),
                                   ("top %", "top_pct"), ("cap %", "cap_pct"), ("next", "next"),
                                   ("next %", "next_pct"))):
        add("control 4%s %s" % (s, name), m[1 + j], pl[k], False, n)
    add("control 4%s p" % s, m[9], pl["p"], False, n, p_se(pl["p"], 2000))
    n, m = find(r"^5%s\. Planted random joins \(450\): top boundary (\S+) share ([\d.]+)%%, next (\S+) ([\d.]+)%%" % s)
    for j, (name, k) in enumerate((("top", "r_top"), ("top %", "r_top_pct"), ("next", "r_next"),
                                   ("next %", "r_next_pct"))):
        add("control 5%s %s" % (s, name), m[1 + j], pl[k], False, n)


def section(tag, s, label, header, deciding_tables):
    e = key(tag, s)
    z = e["null"]
    n, m = find(header)
    add(label + " split words", m[1], e["premise"]["split"], tag == "IT", n)
    add(label + " regular one-offs", m[2], e["premise"]["hapax_regular"], tag == "IT", n)
    add(label + " split %", m[3], e["premise"]["split_pct"], tag == "IT", n)
    n2, m = find(r"Max boundary share ([\d.]+)% at (\S+); null max share median ([\d.]+)%, 99th pct "
                 r"([\d.]+)%; p\(max\) ([\d.]+)\.", n)
    add(label + " top share %", m[1], e["top_pct"], deciding_tables, n2)
    add(label + " top boundary", m[2], e["top"], deciding_tables, n2)
    d = tag == "IT" and s == "B"
    add(label + " null median %", m[3], z["median_pct"], d, n2, z["median_se"])
    add(label + " null 99th %", m[4], z["p99_pct"], d, n2, z["p99_se"])
    add(label + " p_max", m[5], z["p_max"], deciding_tables, n2, p_se(z["p_max"]))
    listed = []
    for n3, c in table(n2):
        b = c[0]
        listed.append(b)
        add("%s %s weighted splits" % (label, b), c[1], e["weighted"].get(b, 0), deciding_tables, n3)
        add("%s %s share %%" % (label, b), c[2], e["pct"].get(b, 0), deciding_tables, n3)
        exp = z["expected_pct"][b]
        add("%s %s null expected %%" % (label, b), c[3], exp, False, n3,
            math.sqrt(exp * (100 - exp) / (e["premise"]["split"] * 10000)))
        p = z["p_t"][b]
        add("%s %s p_t" % (label, b), c[4], p, d and b == "3|5", n3, p_se(p))
    low = min(e["weighted"][b] for b in listed)
    complete = all(v <= low + 1e-9 for b, v in e["weighted"].items() if b not in listed)
    add(label + " listed rows are the 12 largest", "yes", "yes" if complete else "no", False, n2)


for s in "AB":
    section("IT", s, "IT2a " + s, r"^### IT2a section %s: (\d+) split hapax of (\d+) regular \(([\d.]+)%%\)" % s, True)
for s in "AB":
    section("ZLjoin", s, "ZL3b commas joined " + s,
            r"^### ZL3b commas joined section %s: (\d+) split hapax of (\d+) regular \(([\d.]+)%%\)" % s, False)

start = find(r"^## Verdict")[0]
for n, c in table(start):
    name, zl, it = c[0].replace("\\|", "|"), c[1], c[2]
    for tag, v in (("ZL", zl), ("IT", it)):
        e = key(tag, "B")
        label = "verdict table %s B %s" % ("ZL3b" if tag == "ZL" else "IT2a", name)
        if name.startswith("Split"):
            add(label, v, e["premise"]["split"], True, n)
        elif name.startswith("Top boundary"):
            add(label, v, e["top"], True, n)
        elif name.startswith("Top share"):
            add(label, v, e["top_pct"], True, n)
        elif name.startswith("Share at"):
            add(label, v, e["pct"]["3|5"], True, n)
        elif name.startswith("p_max"):
            add(label, v, e["null"]["p_max"], True, n, p_se(e["null"]["p_max"]))
        else:
            p = e["null"]["p_t"]["3|5"]
            add(label, v, p, tag == "IT", n, p_se(p))

n, m = find(r"IT2a A \(reported only\): top (\S+) ([\d.]+)%, p_max ([\d.]+); share at 3\|5 ([\d.]+)%, p_t ([\d.]+)\.")
a = key("IT", "A")
add("summary IT2a A top boundary", m[1], a["top"], True, n)
add("summary IT2a A top share %", m[2], a["top_pct"], True, n)
add("summary IT2a A p_max", m[3], a["null"]["p_max"], True, n, p_se(a["null"]["p_max"]))
add("summary IT2a A share at 3|5 %", m[4], a["pct"]["3|5"], True, n)
add("summary IT2a A p_t", m[5], a["null"]["p_t"]["3|5"], False, n, p_se(a["null"]["p_t"]["3|5"]))

for s in "AB":
    n, m = find(r"^- %s: (\d+) split hapax words are split hapax in both texts \(IT2a (\d+), ZL3b (\d+)\)" % s)
    add("shared %s" % s, m[1], R["shared_" + s], s == "B", n)
    add("shared %s IT2a split words" % s, m[2], key("IT", s)["premise"]["split"], True, n)
    add("shared %s ZL3b split words" % s, m[3], key("ZL", s)["premise"]["split"], s == "B", n)

for n, c in table(find(r"^### Top boundaries side by side")[0]):
    add("side by side ZL3b B %s %%" % c[0], c[1], pct("ZL", "B", c[0]), False, n)
    add("side by side IT2a B %s %%" % c[0], c[2], pct("IT", "B", c[0]), True, n)

for n, c in table(find(r"^### Random-join model")[0]):
    b = c[0]
    for i, s in enumerate("AB"):
        add("IT2a %s observed %s %%" % (s, b), c[1 + 2 * i], pct("IT", s, b), True, n)
        add("IT2a %s random joins %s %%" % (s, b), c[2 + 2 * i], key("IT", s)["random_joins"].get(b, 0),
            s == "B" and b == "3|5", n)

n, m = find(r"Rule applied to this variant \(exploratory\): (\w+); top (\S+) ([\d.]+)%, p_max ([\d.]+), p_t\(3\|5\) ([\d.]+)\.")
j = key("ZLjoin", "B")
add("commas joined rule top", m[2], j["top"], False, n)
add("commas joined rule share %", m[3], j["top_pct"], False, n)
add("commas joined rule p_max", m[4], j["null"]["p_max"], False, n, p_se(j["null"]["p_max"]))
add("commas joined rule p_t", m[5], j["null"]["p_t"]["3|5"], False, n, p_se(j["null"]["p_t"]["3|5"]))

ledger = open(os.path.join(ROOT, "findings.csv"), encoding="utf-8").read().splitlines()
line = next(i for i, t in enumerate(ledger) if t.startswith("F631,"))
f631, src = ledger[line], "findings.csv:%d" % (line + 1)
for text, theirs, mine, se in (
        ("17.7% vs", "17.7", pct("IT", "B", "3|5"), None),
        ("vs ZL 15.5%", "15.5", pct("ZL", "B", "3|5"), None),
        ("p .0001", "0.0001", key("IT", "B")["null"]["p_max"], p_se(key("IT", "B")["null"]["p_max"])),
        ("p .0001", "0.0001", key("ZL", "B")["null"]["p_max"], p_se(key("ZL", "B")["null"]["p_max"])),
        ("12.2%", "12.2", pct("IT", "A", "3|5"), None),
        ("p .84", "0.84", key("IT", "A")["null"]["p_max"], p_se(key("IT", "A")["null"]["p_max"])),
        ("22.1% IT2a", "22.1", key("IT", "B")["random_joins"]["3|5"], None),
        ("18.5% ZL", "18.5", key("ZL", "B")["random_joins"]["3|5"], None),
        ("words 388", "388", key("IT", "B")["premise"]["split"], None),
        ("ZL 475", "475", key("ZL", "B")["premise"]["split"], None),
        ("288 shared", "288", R["shared_B"], None),
        ("median 9.3%", "9.3", key("IT", "B")["null"]["median_pct"], key("IT", "B")["null"]["median_se"]),
        ("99th 12.4%", "12.4", key("IT", "B")["null"]["p99_pct"], key("IT", "B")["null"]["p99_se"])):
    assert text in f631, text
    add("F631 " + text, theirs, mine, True, src, se)
assert "within 1 point" in f631
worst = max(abs(key("IT", s)["premise"][k] - key("ZL", s)["premise"][k]) for s in "AB" for k in ("tok_pct", "typ_pct"))
add("F631 classifier within 1 point of ZL", "yes", "yes" if worst <= 1 else "no", True, src)

with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["name", "T558", "recount", "tolerance", "deciding", "pass", "source"])
    w.writerows(rows)

v = R["variants"]
base = v["reviewed"]


def effect(name):
    return "; ".join("%s split %d, top %s %.1f%%, 3|5 %.1f%% (reviewed %d, %s %.1f%%, %.1f%%)" % (
        k.replace("_", " "), x["split"], x["top"], x["top_pct"], x["pct35"], base[k]["split"], base[k]["top"],
        base[k]["top_pct"], base[k]["pct35"]) for k, x in sorted(v[name].items()))


steps = [
    ["common word", "seen at least 5 times in the section (t540 analyze, t529 measure)", "at least 2", effect("common")],
    ["slot numbers", "greedy left-to-right parse, no v4j push-right (t463_slots)", "v4j push-right applied", effect("push")],
    ["cut and boundary units", "glyphs cth|ckh|cph|cfh|ch|sh|letter (vx.glyphs); ee and ii are two glyphs sharing a slot",
     "slot-alphabet glyphs (ee, ii are one)", effect("glyph")],
    ["token filter", "only tokens made of a-z are words; others are dropped before counting (zl_lines)",
     "unreadable tokens counted in the token total", "token totals and readable % only; IT2a B 22,797 (blind 22,823)"],
    ["pages and loci", "P loci of pages named f<number><r|v><digit> with $L=A or B", "P loci of any f page with $L",
     "none seen on regular one-off counts in IT2a (848, 1178)"],
    ["split weighting", "one per word, shared equally among valid cuts", "same", "none"],
    ["p values", "(draws at or above + 1) / 10001", "same", "none"],
    ["null percentiles", "sorted draw at index 5000 and 9900", "linear interpolation", "under 0.3 point"],
    ["null expected share", "mean over the draws", "exact expectation", "within 3 SE"],
    ["random joins", "ordered pairs of common types whose join is not a type of the section; boundary after the first word's glyphs",
     "same, slot glyphs and push-right", "follows from the three first rows"],
    ["planted controls", "5th-ranked pair, up to 450 joins, seed 5400+ord(section), p from 2000 draws (t540 main)",
     "not run", "nondeciding; reproduced in the second pass"],
]
with open(os.path.join(out, "unstated.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["step", "reviewed_convention", "blind_reading", "effect"])
    w.writerows(steps)

dec = [r for r in rows if r[4] == "yes"]
print("rows", len(rows), "deciding", len(dec), "failed deciding", sum(r[5] == "FAIL" for r in dec),
      "failed other", sum(r[5] == "FAIL" for r in rows if r[4] == "no"))
for r in rows:
    if r[5] == "FAIL":
        print(r)
