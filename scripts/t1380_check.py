"""Compare T318's report and F321 with the recount. Usage: t1380_check.py"""
import csv, json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t1380"
R = json.loads((OUT / "reviewed.json").read_text())
E = json.loads((OUT / "explore.json").read_text())
K, D = R["kept"], R["deleted"]
ROOT2 = 4 * math.sqrt(2)
rows = []


def z_tol(z):
    return ROOT2 * math.sqrt((1 + z * z / 2) / 500) + 0.005


def row(name, target, got, tol, digits, deciding, other="", deleted="", post_hoc="", ok=None):
    fmt = lambda v: v if isinstance(v, str) else f"{v:.{digits}f}"
    if ok is None:
        ok = round(got, digits) == float(target) if tol == 0 else abs(got - float(target)) <= tol
    rows.append([name, target, fmt(got), "exact" if tol == 0 else f"{tol:.{max(digits, 2)}f}", deciding,
                 "pass" if ok else "fail", fmt(other), fmt(deleted), post_hoc])


report = (ROOT / "results/t318.md").read_text()
table = re.findall(r"^\| ([AB] position only, seed (\d)|Voynich ([AB])) \| (\d+) \| ([\d.]+) \| (-?[\d.]+) \| (-?[\d.]+) \|", report, re.M)
assert len(table) == 12
for name, seed, voy, *values in table:
    lang = voy or name[0]
    for key, target, digits in zip(("pairs", "mi", "z1", "zd"), values, (0, 4, 2, 2)):
        pick = lambda d: d[lang]["voynich"] if voy else d[lang]["control"][seed]
        other = K[lang]["voynich_other_seed"] if voy else K[lang]["control_other_seed"][seed]
        got = pick(K)[key]
        if voy:
            tol = 0 if key in ("pairs", "mi") else z_tol(got)
        else:
            tol = ROOT2 * K[lang]["control_sd"][key] + 0.5 * 10 ** -digits
        row(f"{name} {key}", target, got, tol, digits, "yes", other[key], pick(D)[key])
    if not voy:
        got = K[lang]["control"][seed]["z1"]
        row(f"{name} z1 below 3", "<3.0", got, 0, 2, "yes", K[lang]["control_other_seed"][seed]["z1"],
            D[lang]["control"][seed]["z1"], ok=got < 3)

ctrl = lambda d, key="control": [c["z1"] for L in "AB" for c in d[L][key].values()]
widest = max(ROOT2 * K[L]["control_sd"]["z1"] + 0.005 for L in "AB")
row("F321 control max z1", "1.60", max(ctrl(K)), widest, 2, "yes", max(ctrl(K, "control_other_seed")), max(ctrl(D)))
row("F321 control min z1", "-1.9", min(ctrl(K)), widest, 1, "no", min(ctrl(K, "control_other_seed")), min(ctrl(D)))
for L, pairs, z1, zd in (("A", "914", "8.08", "3.60"), ("B", "1180", "9.78", "5.44")):
    for key, target, digits in (("pairs", pairs, 0), ("z1", z1, 2), ("zd", zd, 2)):
        got = K[L]["voynich"][key]
        row(f"F321 {L} {key}", target, got, 0 if key == "pairs" else z_tol(got), digits, "no",
            K[L]["voynich_other_seed"][key], D[L]["voynich"][key])

SCRATCH = {"first_to_first": ("6.10", "8.75"), "last_of_line": ("-1.98", "-0.58"),
           "last_of_first_word": ("-0.76", "-0.85"), "second_word": ("-0.21", "0.97"),
           "to_second_word": ("-1.37", "1.66")}
CELLS = {"A": [("o->q", "73", "35.7"), ("q->ch", "26", "12.0"), ("y->o", "55", "40.0")],
         "B": [("d->q", "79", "45.5"), ("q->sh", "29", "10.9"), ("q->ch", "25", "9.7")]}
for n, L in enumerate("AB"):
    all_, t317 = K[L]["exploratory"]["all"], K[L]["exploratory"]["t317"]
    for key, targets in SCRATCH.items():
        got = all_["z"][key]
        row(f"F321 {L} z {key}", targets[n], got, z_tol(got), 2, "no",
            deleted=D[L]["exploratory"]["all"]["z"][key],
            post_hoc=f"T317 pairs {t317['z'][key]:.2f}; within-paragraph null {E[L]['z'][key]:.2f}")
    for cell, count, expected in CELLS[L]:
        c, x = all_["cells"][cell], E[L]["cells"][cell]
        row(f"F321 {L} {cell} count", count, c["count"], 0, 0, "no", deleted=D[L]["exploratory"]["all"]["cells"][cell]["count"],
            post_hoc=f"T317 pairs {t317['cells'][cell]['count']}")
        row(f"F321 {L} {cell} expected", expected, c["expected"], ROOT2 * c["sd"] / math.sqrt(500) + 0.05, 1, "no",
            deleted=D[L]["exploratory"]["all"]["cells"][cell]["expected"],
            post_hoc=f"T317 pairs {t317['cells'][cell]['expected']:.1f}; within-paragraph null {x['expected_shuffle']:.1f}; "
                     f"independent margins {x['expected_independent']:.1f}")
for cell, low, high in (("o->q", "0.75", "0.91"), ("d->q", "0.55", "0.96")):
    got = [K[L]["inline"]["paragraph_lines"][cell] for L in "AB"]
    for end, target, value in (("low", low, min(got)), ("high", high, max(got))):
        hoc = [E[L]["inline_filtered"][cell] for L in "AB"]
        row(f"F321 in-line {cell} {end}", target, value, 0, 2, "no",
            deleted=(min if end == "low" else max)(D[L]["inline"]["paragraph_lines"][cell] for L in "AB"),
            post_hoc=f"filtered word pairs {(min if end == 'low' else max)(hoc):.2f}")

within = []
for n, L in enumerate("AB"):
    for key, targets in SCRATCH.items():
        got = E[L]["z"][key]
        within.append(abs(got - float(targets[n])) <= z_tol(got))
    for cell, count, expected in CELLS[L]:
        sd = K[L]["exploratory"]["t317"]["cells"][cell]["sd"]
        within.append(E[L]["cells"][cell]["count"] == int(count))
        within.append(abs(E[L]["cells"][cell]["expected_shuffle"] - float(expected)) <= ROOT2 * sd / math.sqrt(500) + 0.05)
print("post hoc, T317 pairs and within-paragraph null:", sum(within), "of", len(within), "match")

with open(OUT / "checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T318", "recount", "tolerance", "deciding", "pass", "recount_other_seed",
                "braces_deleted", "post_hoc_exploratory"])
    w.writerows(rows)
deciding = [r for r in rows if r[4] == "yes"]
print(len(rows), "rows;", len(deciding), "deciding;", sum(r[5] == "fail" for r in deciding), "deciding fail;",
      sum(r[5] == "fail" for r in rows if r[4] == "no"), "other fail")
