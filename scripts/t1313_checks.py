import csv
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
values = dict(csv.reader((Path(sys.argv[1]) / "values.csv").open()))
with (Path(sys.argv[1]) / "rings.csv").open() as fh:
    mine = {(r["page"], r["type"], r["n"]): r for r in csv.DictReader(fh)}
report = (root / "results/t527/results.md").read_text()
out = []
DRAWS, FILES = 200000, 400


def add(name, theirs, recount, tolerance, deciding, ok):
    out.append([name, theirs, recount, tolerance, "yes" if deciding else "no",
                "yes" if ok else "no"])


def exact(name, theirs, value, deciding=False):
    text = str(theirs)
    digits = len(text.split(".")[1]) if "." in text else 0
    shown = f"{float(value):.{digits}f}"
    add(name, text, shown, "exact", deciding, float(shown) == float(text))


def drawn(name, theirs, key, kind, deciding=False, draws=DRAWS):
    text = str(theirs)
    half = 0.5 * 10 ** -len(text.split(".")[1])
    v = float(values[key])
    if kind == "p":
        se = math.sqrt(v * (1 - v) / draws)
    elif kind == "share":
        se = math.sqrt(v * (1 - v) / FILES)
    else:
        sd = float(values[key.replace("mean", "sd")])
        se = sd / math.sqrt(2 * DRAWS if kind == "sd" else DRAWS)
    tol = 3 * se + half
    add(name, text, values[key], f"{tol:.6f}", deciding, abs(float(text) - v) <= tol + 1e-12)


def v(key):
    return values[key]


exact("rings", 32, v("rings"), True)
exact("rings_zodiac", 28, v("rings_zodiac"), True)
exact("rings_other", 4, v("rings_other"), True)
exact("F609_zodiac_pages", 12, v("zodiac_pages"))
exact("labels", 363, v("labels"), True)
exact("unreadable", 8, v("unreadable"), True)
exact("length_rho", "0.1649", v("length_rho"), True)
exact("F609_length_rho", "0.165", v("length_rho"), True)
drawn("length_null_sd", "0.0560", "length_null_sd", "sd", True)
drawn("F609_length_null_sd", "0.056", "length_null_sd", "sd", True)
drawn("length_null_mean", "0.0001", "length_null_mean", "mean")
drawn("length_p", "0.00303", "length_p", "p", True)
drawn("F609_length_p", "0.003", "length_p", "p", True)
add("length_p_below_bar", "yes", v("length_p"), "< .005", True, float(v("length_p")) < 0.005)
for i, (n, mean) in enumerate(((76, "6.39"), (65, "6.42"), (65, "6.80"), (68, "6.94"),
                               (81, "7.00")), 1):
    exact(f"fifth{i}_n", n, v(f"fifth{i}_n"))
    exact(f"fifth{i}_mean", mean, v(f"fifth{i}_mean"), True)
exact("F609_fifth1_mean", "6.4", v("fifth1_mean"), True)
later = [float(v(f"fifth{i}_mean")) for i in range(2, 6)]
add("F609_later_about_6.9", "about 6.9", " ".join(f"{x:.2f}" for x in later), "last two round to 6.9 or 7.0",
    False, all(round(x, 1) in (6.9, 7.0) for x in later[-2:]))
exact("first_label_rings", 32, v("first_label_rings"))
exact("first_label_mean", "6.62", v("first_label_mean"))
exact("all_label_mean", "6.72", v("all_label_mean"))
exact("opening_obs", 28, v("opening_obs"), True)
exact("opening_rings", 32, v("opening_rings"), True)
exact("opening_expected", "24.62", v("opening_expected"), True)
exact("F609_opening_expected", "24.6", v("opening_expected"), True)
exact("opening_p", "0.16666", v("opening_p"), True)
exact("F609_opening_p", "0.167", v("opening_p"), True)

drawn("zodiac_rho_p", "0.0064", "zodiac_p", "p", draws=DRAWS // 2)
exact("zodiac_rho", "0.1688", v("zodiac_rho"))
exact("other_rho", "0.1479", v("other_rho"))
drawn("other_rho_p", "0.2517", "other_p", "p", draws=DRAWS // 2)
exact("words_rho", "0.0452", v("words_rho"))
drawn("words_p", "0.3329", "words_p", "p", draws=DRAWS // 2)
exact("gallows_obs", 0, v("gallows_obs"))
exact("gallows_expected", "0.10", v("gallows_expected"))
exact("gallows_p", "1.0000", v("gallows_p"))
exact("commonest_obs", 28, v("commonest_obs"))
exact("commonest_expected", "24.52", v("commonest_expected"))
exact("commonest_p", "0.1668", v("commonest_p"))

c1 = float(v("control_C1_length_share"))
c2 = float(v("control_C2_length_share"))
c2o = float(v("control_C2_opening_share"))
c3 = float(v("control_C3_opening_share"))
add("control_C1_pass", "pass", f"{c1:.4f}", ">= .90", True, c1 >= 0.90)
add("control_C2_pass", "pass", f"{c2:.4f} {c2o:.4f}", "<= .02", True, c2 <= 0.02 and c2o <= 0.02)
add("control_C3_pass", "pass", f"{c3:.4f}", ">= .90", True, c3 >= 0.90)
drawn("control_C1_share", "0.960", "control_C1_length_share", "share")
drawn("control_C2_length_share", "0.018", "control_C2_length_share", "share")
drawn("control_C2_opening_share", "0.005", "control_C2_opening_share", "share")
drawn("control_C3_share", "1.000", "control_C3_opening_share", "share")

p1, p2 = float(v("length_p")), float(v("opening_p"))
if p1 < 0.005 and float(v("length_rho")) < 0 or p2 < 0.005:
    verdict = "favored"
elif p1 > 0.2 and p2 > 0.2:
    verdict = "refuted"
else:
    verdict = "undecided"
add("T527_verdict", "undecided", verdict, "exact", True, verdict == "undecided")

pages, rows = [], []
for line in report.split("## Exploratory")[0].splitlines():
    cells = [c.strip() for c in line.strip("|").split("|")]
    if line.startswith("| f") and len(cells) == 4:
        pages.append(cells)
    elif line.startswith("| f") and len(cells) == 7:
        rows.append(cells)
assert len(pages) == len(rows) == 32 and len(mine) == 32
for k, ((page, kind, n, unread), row) in enumerate(zip(pages, rows), 1):
    got = mine[(page, kind, n)]
    name = f"ring{k:02d}_{page}_{kind}_{n}"
    add(name + "_unreadable", unread, got["unreadable"], "exact", False, unread == got["unreadable"])
    _, _, _, rho, first, common, flag = row
    exact(name + "_rho", rho.lstrip("+"), got["rho"])
    theirs = " ".join(sorted(common.split(",")))
    for field, a, b in (("first", first, got["first_glyph"]), ("commonest", theirs, got["commonest"]),
                        ("indicator", flag, got["indicator"])):
        add(f"{name}_{field}", a, b, "exact", False, a == b)

def where(name):
    if not name.startswith("ring"):
        return ""
    page, kind, n = name.split("_")[1:4]
    text = report.split("### Per ring")[1]
    start = report[:report.index(text)].count("\n") + 1
    for k, line in enumerate(text.splitlines()):
        if line.startswith(f"| {page} | {kind} | {n} |"):
            return f"results/t527/results.md:{start + k}"
    return ""


with (root / "results/t1313/checks.csv").open("w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["name", "T527", "recount", "tolerance", "deciding", "pass", "where"])
    w.writerows(r + ["" if r[5] == "yes" else where(r[0])] for r in out)
print(f"deciding {sum(r[4] == 'yes' and r[5] == 'yes' for r in out)}/{sum(r[4] == 'yes' for r in out)}")
print(f"other {sum(r[4] == 'no' and r[5] == 'yes' for r in out)}/{sum(r[4] == 'no' for r in out)}")
for r in out:
    if r[5] == "no":
        print("FAIL", r)

# rows of T527's per-ring table whose last three columns follow another ring of the same page and type
order = list(mine.values())
readable = {id(r): int(r["n"]) - int(r["unreadable"]) for r in order}
last = {(r["page"], r["type"], readable[id(r)]): r for r in order}
lines = ["row,page,type,n,own_n_readable,used_n_readable,shown,own"]
for k, r in enumerate(order, 1):
    used = [v for key, v in last.items() if key[:2] == (r["page"], r["type"])]
    used = [v for v in used if readable[id(v)] <= int(r["n"])][0]
    if used is not r:
        show = lambda v: f"{v['first_glyph']} {v['commonest']} {v['indicator']}"
        lines.append(",".join(map(str, (k, r["page"], r["type"], r["n"], readable[id(r)],
                                        readable[id(used)], show(used), show(r)))))
(root / "results/t1313/table_rows.csv").write_text("\n".join(lines) + "\n")
