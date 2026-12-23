"""compare the recount with T594's values and write checks.csv. Usage: t1487_check.py"""
import csv
import json
import math
import re
import statistics

import t1487_lib as L

RES = L.ROOT + "/results/t1487/"


def read(name):
    with open(RES + name) as f:
        return json.load(f)


recount, blind, spread = read("recount.json"), read("recount_shuffle.json"), read("spread.json")
mine, first = recount["braces"]["keep"], blind["braces"]["keep"]
loader = recount["braces"]["delete"]
with open(L.ROOT + "/results/t594/controls.json") as f:
    logged = json.load(f)
rows = []


def add(name, target, got, tol, deciding, ok, first_pass="", other_loader="", exact=""):
    rows.append(dict(name=name, t594=target, recount=got, tolerance=tol, deciding=deciding,
                     passed="yes" if ok else "no", blind_pass=first_pass, braces_deleted=other_loader,
                     equals_controls_json=exact))


# the 44 counts of controls.md
with open(L.ROOT + "/results/t594/controls.md") as f:
    table = [r for r in f if re.match(r"\| (Voynich|T5)", r)]
assert len(table) == 22
cum = read("recount_cumulative.json")["braces"]["keep"]["counts"]
for r in table:
    cell = [c.strip() for c in r.strip().strip("|").split("|")]
    key = cell[0].replace("T5", "t5")
    for col, field, label in ((1, "whole", "whole"), (3, "sum4000", "4,000 summed")):
        want = int(cell[col].replace(",", ""))
        got = mine["counts"][key][field]
        old = loader["counts"].get(key, {}).get(field, "")
        add(f"split one-offs, {cell[0]}, {label}", want, got, "exact", "yes", got == want,
            cum[key][field], old)


def planted(data, group, field, j):
    v = data["planted"][group][field]
    return v if j is None else v[j]


DRAWN = [
    ("planted split one-offs", "all", "n", None, 1516, 0, True),
    ("planted in-order observed", "all", "obs", 0, 311, 0, True),
    ("planted in-order expected", "all", "exp", 0, 258.9, 1, True),
    ("planted in-order O/E", "all", "oe", 0, 1.20, 2, True),
    ("planted reversed observed", "all", "obs", 1, 230, 0, True),
    ("planted reversed expected", "all", "exp", 1, 260.9, 1, True),
    ("planted reversed O/E", "all", "oe", 1, 0.88, 2, True),
    ("planted-joins one-offs", "joins", "n", None, 206, 0, True),
    ("planted-joins in-order observed", "joins", "obs", 0, 73, 0, True),
    ("planted-joins in-order expected", "joins", "exp", 0, 69.1, 1, True),
    ("planted-joins in-order O/E", "joins", "oe", 0, 1.06, 2, True),
    ("planted-joins reversed observed", "joins", "obs", 1, 57, 0, False),
    ("planted-joins reversed expected", "joins", "exp", 1, 68.6, 1, False),
    ("planted-joins reversed O/E", "joins", "oe", 1, 0.83, 2, False),
    ("planted one-offs with several splits", "all", "multi", None, 289, 0, False),
    ("planted-joins one-offs with several splits", "joins", "multi", None, 14, 0, False),
]
for name, group, field, j, want, digits, deciding in DRAWN:
    values = [planted({"planted": run}, group, field, j) for run in spread]
    tol = 4 * math.sqrt(2) * statistics.stdev(values) + 0.5 * 10 ** -digits
    got = planted(mine, group, field, j)
    blind_got = planted(first, group, field, j)
    key = "planted" if group == "all" else "planted_only"
    full = logged[key][field] if j is None else logged[key][field][j]
    add(name, want, round(got, 4), f"{tol:.4f}", "yes" if deciding else "no", abs(got - want) <= tol,
        f"{round(blind_got, 4)} ({'yes' if abs(blind_got - want) <= tol else 'no'})",
        round(planted(loader, group, field, j), 4), "yes" if got == full else "no")

for name, want, field in (("planted common-pair spots", 12503, "spots"), ("planted joins", 250, "joined")):
    add(name, want, mine["planted"][field], "exact", "yes", mine["planted"][field] == want,
        first["planted"][field], loader["planted"][field],
        "yes" if mine["planted"][field] == logged["planted"]["joins" if field == "joined" else field] else "no")

add("dose, joins over spots", "2%", f"{mine['planted']['joined'] / mine['planted']['spots']:.2%}", "exact", "no",
    round(100 * mine["planted"]["joined"] / mine["planted"]["spots"]) == 2)
add("texts compared", 22, len(mine["counts"]), "exact", "yes", len(mine["counts"]) == 22)
equal = all(r["passed"] == "yes" for r in rows if r["name"].startswith("split one-offs, "))
gate = mine["planted"]["all"]["oe"][0] >= 2
add("control 1, counts equal", "pass", "pass" if equal else "fail", "same outcome", "yes", equal)
add("control 2, planted in-order O/E >= 2", "fail", "pass" if gate else "fail", "same outcome", "yes", not gate,
    "fail" if first["planted"]["all"]["oe"][0] < 2 else "pass",
    "fail" if loader["planted"]["all"]["oe"][0] < 2 else "pass")
call = "control-failed, manuscript unscored" if not (equal and gate) else "manuscript scored"
add("call", "control-failed, manuscript unscored", call, "same outcome", "yes",
    call == "control-failed, manuscript unscored")

with open(RES + "checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

for flag in ("yes", "no"):
    sel = [r for r in rows if r["deciding"] == flag]
    print("deciding" if flag == "yes" else "other", sum(r["passed"] == "yes" for r in sel), "of", len(sel))
sd = statistics.stdev(r["all"]["oe"][0] for r in spread)
print(f"gate: O/E {mine['planted']['all']['oe'][0]:.4f}, sd {sd:.4f}, "
      f"{(2 - mine['planted']['all']['oe'][0]) / sd:.1f} sd below 2; "
      f"highest of {len(spread)} seeds {max(r['all']['oe'][0] for r in spread):.4f}")
