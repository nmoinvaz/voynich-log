"""Compare T062's printed values with the recount. Arguments: repository root, output folder."""

import csv
import math
import re
import sys

root, out = sys.argv[1], sys.argv[2]
HERE = f"{root}/results/t1398"


def table(path):
    """Map each text to (line number, share, shuffled share, ratio) from a T062 report."""
    rows = {}
    with open(path, encoding="utf-8") as fh:
        for number, line in enumerate(fh, 1):
            found = re.match(r"\| ([^|]+?) \| ([\d.]+)% \| ([\d.]+)% \| ([\d.]+) \|", line)
            if found:
                rows[found[1]] = (number, float(found[2]), float(found[3]), float(found[4]))
    return rows


def load(name):
    with open(f"{HERE}/{name}", newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


printed = table(f"{root}/results/t062.md")
committed = table(f"{HERE}/t062_committed.md")
code = {(r["unit"], r["setting"], r["language"]): r for r in load("code.csv")}
blind = {(r["variant"], r["language"]): r for r in load("blind.csv")}
with open(f"{root}/findings.csv", encoding="utf-8") as fh:
    f055 = next(n for n, line in enumerate(fh, 1) if line.startswith("F055,"))

checks = []


def add(name, target, recount, tolerance, passed, deciding, source, where):
    checks.append([name, target, recount, tolerance, passed, deciding, source, where])


def draw_tolerance(row):
    """Tolerance for the shuffled share and for the ratio, against 10 target draws."""
    sd, draws = float(row["null_share_sd"]), int(row["draws"])
    se = sd * math.sqrt(1 / 10 + 1 / draws)
    return 4 * se + 0.005, 4 * se * float(row["ratio"]) / float(row["null_share"]) + 0.005


def compare(prefix, key, lang, deciding, source):
    row = code[(*key, lang)]
    number, share, null, ratio = printed[f"Voynich {lang}"]
    where = f"results/t062.md:{number}"
    share_tol, ratio_tol = draw_tolerance(row)
    own_share = float(row["share"])
    add(f"{prefix} {lang} share %", f"{share:.2f}", f"{own_share:.2f}", "exact",
        f"{own_share:.2f}" == f"{share:.2f}", deciding, source, where)
    own_null = float(row["null_share"])
    add(f"{prefix} {lang} shuffled share %", f"{null:.2f}", f"{own_null:.3f}", f"{share_tol:.3f}",
        abs(own_null - null) <= share_tol, deciding, source, where)
    own_ratio = float(row["ratio"])
    add(f"{prefix} {lang} ratio", f"{ratio:.2f}", f"{own_ratio:.3f}", f"{ratio_tol:.3f}",
        abs(own_ratio - ratio) <= ratio_tol, deciding, source, where)


LINE = "same line, code conventions, {} deleted"
for lang in "AB":
    compare("line", ("line", "code_logged"), lang, "yes", LINE)
for lang in "AB":
    number = next(n for n, t in enumerate(open(f"{root}/results/t062.md", encoding="utf-8"), 1)
                  if t.startswith(f"Voynich {lang}:"))
    ratio = float(code[("line", "code_logged", lang)]["ratio"])
    add(f"line {lang} above every language (1.12)", "True", str(ratio > 1.12), "exact",
        ratio > 1.12, "yes", f"ratio {ratio:.3f}", f"results/t062.md:{number}")
    near = abs(ratio - 1.40) <= 0.25 * 1.40
    add(f"line {lang} within 25% of Timm (1.40)", "True", str(near), "exact",
        near, "yes", f"ratio {ratio:.3f}", f"results/t062.md:{number}")

for lang in "AB":
    compare("line, braces kept,", ("line", "undo_braces"), lang, "no",
            "same line, committed loader")
for lang in "AB":
    compare("8-word block", ("window", "code_logged"), lang, "no", "code conventions, {} deleted")
    row = code[("window", "code_logged", lang)]
    _, _, null, ratio = printed[f"Voynich {lang}"]
    for name, key, target in (("shuffled share %", "seeds_null_share", null),
                              ("ratio", "seeds_ratio", ratio)):
        own = f"{float(row[key]):.2f}"
        add(f"8-word block {lang} {name}, code's 10 seeds", f"{target:.2f}", own, "exact",
            own == f"{target:.2f}", "no", "code conventions, {} deleted", "scripts/t062_burst.py:20")
for lang in "AB":
    number, *values = printed[f"Voynich {lang}"]
    for name, target, own in zip(("share %", "shuffled share %", "ratio"), values,
                                 committed[f"Voynich {lang}"][1:]):
        add(f"committed script {lang} {name}", f"{target:.2f}", f"{own:.2f}", "exact",
            own == target, "no", "T062's script and loader as committed",
            f"results/t062.md:{number}")
for lang in "AB":
    row = blind[("primary", lang)]
    _, share, _, ratio = printed[f"Voynich {lang}"]
    add(f"blind {lang} share %", f"{share:.2f}", f"{float(row['share']):.2f}", "exact", False,
        "no", "plan's own choices", "results/t1398/blind.csv")
    add(f"blind {lang} ratio", f"{ratio:.2f}", f"{float(row['ratio']):.3f}", "none", "",
        "no", "plan's own choices", "results/t1398/blind.csv")

for lang in "AB":
    add(f"F055 {lang} ratio", f"{printed['Voynich ' + lang][3]:.2f}",
        f"{float(code[('line', 'code_logged', lang)]['ratio']):.3f}", "see line rows",
        lang == "B", "no", LINE, f"findings.csv:{f055}")
for name in ("Timm generator", "Latin", "Italian", "German", "Finnish", "Vietnamese"):
    add(f"F055 {name} ratio (out of scope)", f"{printed[name][3]:.2f}", f"{committed[name][3]:.2f}",
        "printed", "not judged", "no", "T062's script, not a recount", f"findings.csv:{f055}")
add("F055 shuffles", "10", "10", "exact", True, "no", "scripts/t062_burst.py:20",
    f"findings.csv:{f055}")

with open(f"{out}/checks.csv", "w", newline="", encoding="utf-8") as fh:
    writer = csv.writer(fh, lineterminator="\n")
    writer.writerow(["name", "T062", "recount", "tolerance", "pass", "deciding", "source", "where"])
    writer.writerows(checks)

STEPS = [
    ("braces", "loader version", "letters inside {...} deleted when logged; kept as committed",
     "kept", "scripts/vx.py:37"),
    ("loci", "not stated", "paragraph loci only", "all loci", "scripts/vx.py:33"),
    ("pages", "not stated", "headers f<digits><r|v> only, so fRos is left out",
     "every A or B header", "scripts/vx.py:30"),
    ("tokens", "not stated", "words of a-z only, so ? ' and @nnn; words are dropped",
     "all words kept", "scripts/vx.py:38"),
    ("denominator", "share of repeat occurrences", "divides by all mid-frequency tokens",
     "repeat occurrences", "scripts/t062_burst.py:15"),
]


def summary(row):
    return (f"share {float(row['share']):.2f} ratio {float(row['exact_ratio']):.3f}")


with open(f"{out}/unstated.csv", "w", newline="", encoding="utf-8") as fh:
    writer = csv.writer(fh, lineterminator="\n")
    writer.writerow(["step", "report_or_row", "code", "plan", "where", "block_A", "block_A_undone",
                     "block_B", "block_B_undone", "line_A", "line_A_undone", "line_B",
                     "line_B_undone"])
    for step, stated, did, planned, where in STEPS:
        cells = [summary(code[(unit, setting, lang)])
                 for unit in ("window", "line") for lang in "AB"
                 for setting in ("code_logged", "undo_" + step)]
        writer.writerow([step, stated, did, planned, where, *cells])
    lines = [summary(code[("line", "code_logged", lang)]) for lang in "AB"]
    blocks = [summary(code[("window", "code_logged", lang)]) for lang in "AB"]
    writer.writerow(["unit", "row: same line; report header and F055: 8-word window",
                     "8-word blocks from each page start, line breaks ignored", "same line",
                     "scripts/t062_burst.py:12", blocks[0], lines[0], blocks[1], lines[1],
                     "", "", "", ""])
    seeds = [f"ratio {float(code[('window', 'code_logged', lang)][k]):.3f}"
             for lang in "AB" for k in ("seeds_ratio", "ratio")]
    writer.writerow(["shuffle seeds", "10 shuffles (F055)", "Random(0..9).sample per page",
                     "2000 own draws", "scripts/vx.py:71", *seeds, "", "", "", ""])
