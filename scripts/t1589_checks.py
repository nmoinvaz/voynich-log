"""T1589: compare T408's report and F432 with the recount, under the tolerances of plan.md.
Writes checks.csv and unstated.csv. Usage: t1589_checks.py T408.md REVIEWED.json OUTDIR"""
import csv
import json
import math
import sys

REPORT, DATA, OUT = sys.argv[1:4]
N = 500
data = json.load(open(DATA))
own, replay, spread = data["own"], data["replay"], data["plant_spread"]
NAMES = {"Latin in the Voynich's lines": "latin",
         "Latin, closing register planted in last lines": "planted",
         "Voynich ZL A": "ZL A", "Voynich ZL B": "ZL B",
         "Voynich IT A": "IT A", "Voynich IT B": "IT B"}
rows, target = [], {}


def add(name, source, logged, recount, again, digits, tol, deciding, ok):
    fmt = lambda v: v if isinstance(v, str) else f"{v:.{digits}f}"
    rows.append({"name": name, "T408": fmt(logged), "recount": fmt(recount), "replay": fmt(again),
                 "tolerance": tol if isinstance(tol, str) else f"{tol:.5f}",
                 "deciding": deciding, "pass": "yes" if ok else "no", "source": source})


def p_se(p_t, p_o):
    edge = (0, 1, 1 / (N + 1))
    if any(abs(p - e) < 0.0006 for p in (p_t, p_o) for e in edge):
        hits = sum(round(p * (N + 1)) - 1 for p in (p_t, p_o))
        bar = (hits + 1) / (2 * N + 2)
        se = math.sqrt(bar * (1 - bar) / N)
        return se, se
    return math.sqrt(p_t * (1 - p_t) / N), math.sqrt(p_o * (1 - p_o) / N)


def compare(key, row, field, logged, source, label=None):
    mine, again = own[key][row], replay[key][row]
    value, other = mine[field], again[field]
    planted = key == "planted"
    name = label or f"{key} {row} {field}"
    if field == "js" and row == "last" and not planted:
        add(name, source, logged, value, other, 4, "exact", "yes", f"{value:.4f}" == f"{logged:.4f}")
        return
    half = 0.0005 if field == "p" else 0.00005
    if field == "js":
        sd = spread[f"{row}_js"][1] if planted else own[key]["first_js_sd"][1]
        se = (sd, sd)
    elif field == "null":
        term = mine["null_sd"] / math.sqrt(N)
        if planted:
            term = math.hypot(term, spread[f"{row}_null"][1])
        se = (term, term)
    else:
        se = p_se(logged, value)
        if planted:
            se = tuple(math.hypot(s, spread[f"{row}_p"][1]) for s in se)
    tol = 4 * math.hypot(*se) + half
    add(name, source, logged, value, other, 3 if field == "p" else 4, tol, "yes",
        abs(logged - value) <= tol)


lines = open(REPORT).read().split("\n")
for number, line in enumerate(lines, 1):
    cells = [c.strip() for c in line.strip("|").split("|")]
    if cells[0] not in NAMES:
        continue
    key, source = NAMES[cells[0]], f"results/t408/t408.md:{number}"
    count = int(cells[1])
    add(f"{key} paragraphs", source, count, own[key]["paragraphs"], replay[key]["paragraphs"], 0,
        "exact", "yes", own[key]["paragraphs"] == count)
    values = [float(c) for c in cells[2:8]]
    target[key] = {"last": dict(zip(("js", "null", "p"), values[:3])),
                   "first": dict(zip(("js", "null", "p"), values[3:]))}
    for row in ("last", "first"):
        for field in ("js", "null", "p"):
            compare(key, row, field, target[key][row][field], source)

# F432 quotes, at its printed three digits
F432 = "findings.csv F432"
for key, row, field, logged in [
        ("ZL A", "last", "js", .378), ("ZL A", "last", "null", .365), ("ZL A", "last", "p", .036),
        ("ZL B", "last", "js", .268), ("ZL B", "last", "null", .255), ("ZL B", "last", "p", .002),
        ("IT A", "last", "js", .371), ("IT A", "last", "null", .371), ("IT A", "last", "p", .485),
        ("IT B", "last", "js", .270), ("IT B", "last", "null", .262), ("IT B", "last", "p", .030),
        ("ZL A", "first", "js", .491), ("ZL A", "first", "null", .365),
        ("ZL A", "first", "p", .002), ("ZL B", "first", "p", .002), ("IT A", "first", "p", .002),
        ("IT B", "first", "p", .002), ("latin", "last", "p", .940), ("planted", "last", "p", .002)]:
    value, other = own[key][row][field], replay[key][row][field]
    main = next(r for r in rows if r["name"] == f"{key} {row} {field}")
    if main["tolerance"] == "exact":
        add(f"F432 {key} {row} {field}", F432, logged, value, other, 3, "exact", "yes",
            f"{value:.3f}" == f"{logged:.3f}")
    else:
        tol = float(main["tolerance"]) + (0.00045 if field != "p" else 0)
        add(f"F432 {key} {row} {field}", F432, logged, value, other, 3, tol, "yes",
            abs(logged - value) <= tol)


def gates(source):
    return {"gate latin p>.05": source["latin"]["last"]["p"] > .05,
            "gate planted p<=.01": source["planted"]["last"]["p"] <= .01}


def calls(source):
    ok = all(gates(source).values())
    out = {}
    for lang in "AB":
        ps = [source[f"ZL {lang}"]["last"]["p"], source[f"IT {lang}"]["last"]["p"]]
        out[f"call {lang}"] = ("control-failed" if not ok else "differ" if all(p <= .01 for p in ps)
                               else "ordinary" if all(p > .05 for p in ps) else "undecided")
    return out


for fn in (gates, calls):
    for name, logged in fn(target).items():
        value, again = fn(own)[name], fn(replay)[name]
        add(name, "results/t408/t408.md", str(logged), str(value), str(again), 0, "exact", "yes",
            logged == value)

with open(f"{OUT}/checks.csv", "w", newline="") as handle:
    writer = csv.DictWriter(handle, rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)

STEPS = {
    "glyphs": ("word unit is the glyph, with cth ckh cph cfh ch sh as one", "letters"),
    "cap10": ("length bins capped at 10", "exact lengths"),
    "weights": ("a bin weighs both sides' words over all words; one-sided bins stay in the total",
                "target count, renormalized"),
    "at_start": ("any @ locus also opens a paragraph", "only <%> opens one"),
    "drop_odd": ("a word with anything but a-z is dropped", "non-letters stripped"),
    "splits": ("split at . , and <-> only; <~> joins", "<~> and white space split too"),
    "lang_first": ("pages without $L dropped", "kept in the Latin pour"),
    "latin_fold": ("Latin folded: accents off, j to i, w to uu, k to c", "lowercased only"),
    "sorted_pool": ("planted pool is the first 300 types in sorted order", "300 drawn at random"),
}
with open(f"{OUT}/unstated.csv", "w", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(["step", "reviewed convention", "plan's reading", "text", "paragraphs",
                     "last JS", "last p", "first JS", "first p"])
    for step, (reviewed, planned) in STEPS.items():
        for key in NAMES.values():
            a, b = own[key], data["steps"][step][key]
            pair = lambda row, field, d: f"{a[row][field]:.{d}f} -> {b[row][field]:.{d}f}"
            if (a["paragraphs"], a["last"]["js"], a["first"]["js"]) == (
                    b["paragraphs"], b["last"]["js"], b["first"]["js"]):
                continue
            writer.writerow([step, reviewed, planned, key,
                             f"{a['paragraphs']} -> {b['paragraphs']}", pair("last", "js", 4),
                             pair("last", "p", 3), pair("first", "js", 4), pair("first", "p", 3)])
    for step, reviewed in [
            ("last_inner", "paragraphs whose last line has no inner word are left out"),
            ("first_null", "the first row's null takes random middle lines"),
            ("first_real", "the observed first line is one subsample")]:
        writer.writerow([step, reviewed, "the same: no difference", "all"] + [""] * 5)
    for key in NAMES.values():
        a, b = own[key], replay[key]
        writer.writerow(["seeds", "own seeds -> reviewed seeds (replay)", "not fixed", key,
                         f"{a['paragraphs']} -> {b['paragraphs']}"]
                        + [f"{a[r][f]:.{d}f} -> {b[r][f]:.{d}f}" for r, f, d in
                           (("last", "js", 4), ("last", "p", 3), ("first", "js", 4),
                            ("first", "p", 3))])

failed = [r for r in rows if r["pass"] == "no"]
print(f"{len(rows) - len(failed)} of {len(rows)} pass")
for r in failed:
    print("FAIL", r)
for name in target:
    for row in ("last", "first"):
        bad = [f for f, v in target[name][row].items()
               if f"{replay[name][row][f]:.{3 if f == 'p' else 4}f}" != f"{v:.{3 if f == 'p' else 4}f}"]
        if bad:
            print("replay differs", name, row, bad)
