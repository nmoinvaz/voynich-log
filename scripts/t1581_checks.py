"""Set every census number in T929's report and F1018 beside the recount.

Run from the worktree root after t1581_run.sh.
"""
import csv

R = "results/t929/README.md:%d"
F = "findings.csv:1019"


def read(name):
    with open("results/t1581/" + name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


W = {r["id"]: r for r in read("witnesses.csv")}
T = {r["item"]: r["count"] for r in read("totals.csv")}
over = [k for k, r in W.items() if r["over_5pct"] == "1"]
herne = [k for k in W if k.startswith("H")]
passing = int(W["H12"]["later_lines"]) // 20

rows = []


def check(name, where, target, got, deciding=1):
    rows.append((name, where, target, got, "exact", deciding, int(str(target) == str(got))))


keys = ("later_lines", "moves", "share_pct", "retained_pooled", "retained_own")
for line, wid, values in (
        (10, "H2", (1335, 124, "9.29", 1327, 1320)),
        (11, "H3", (2776, 227, "8.18", 2759, 2741)),
        (12, "H4", (6438, 340, "5.28", 6427, 6417)),
        (13, "H5", (5598, 300, "5.36", 5583, 5578)),
        (14, "H9", (1580, 106, "6.71", 1577, 1575)),
        (15, "H11", (5216, 333, "6.38", 5195, 5189))):
    for key, value in zip(keys, values):
        check("%s %s" % (wid, key), R % line, value, W[wid][key])

check("admitted witnesses", R % 5, 21, len(W))
check("witnesses above 5%", R % 4, 6, len(over))
check("witnesses above 5% from Herne", R % 5, 6, len(set(over) & set(herne)))
check("witnesses above 5% by name", F, "H2 H3 H4 H5 H9 H11", " ".join(over))
check("highest share", R % 6, "H2", max(W, key=lambda k: float(W[k]["share_pct"])))
check("witnesses crossing 1000", R % 6, 0, sum(r["crosses_1000"] == "1" for r in W.values()))
check("H12 moves", R % 18, 473, W["H12"]["moves"])
check("H12 later lines", R % 18, 9494, W["H12"]["later_lines"])
check("H12 largest passing count", R % 19, 474, passing)
check("panel share", R % 19, "3.66", T["share_pct"])
for line, name, value, key in (
        (26, "first to second", 2918, "slot 1>2"),
        (27, "second to first", 84, "slot 2>1"),
        (28, "one-token losses", 102, "slot 1>0"),
        (29, "recoveries", 1, "slot 0>1"),
        (30, "total moves", 3105, "moves"),
        (31, "same slot, other reason", 215, "same_slot_reason_change"),
        (41, "kept then rare", 2584, "reason kept>rare"),
        (42, "kept then joined", 436, "reason kept>joined"),
        (43, "joined then kept", 85, "reason joined>kept"),
        (47, "explicit split pooled", 11517, "pooled marked"),
        (47, "explicit split own", 11517, "own marked"),
        (48, "inferred join pooled", 3205, "pooled joined"),
        (48, "inferred join own", 3341, "own joined"),
        (49, "rare pooled", 5962, "pooled rare"),
        (49, "rare own", 8761, "own rare"),
        (50, "nonempty later pooled", 84556, "retained_pooled"),
        (50, "nonempty later own", 84455, "retained_own"),
        (52, "physical later lines", 84873, "lines")):
    check(name, R % line, value, T[key])
explicit = [w for w in W if w[0] in "VDP"]
with open("results/t1581/changes.csv", encoding="utf-8", newline="") as f:
    changed = sum(r["id"] in explicit for r in csv.DictReader(f))
check("changed lines in Berlin, Vienna and Paris", R % 63, 0, changed)
gates = read("gate.csv")
check("gate selected later lines", F, 84556,
      [g for g in gates if g["item"] == "selected later"][0]["recount"])
check("gate rows missed", R % 75, 0, sum(g["pass"] == "0" for g in gates))

with open("results/t1581/checks.csv", "w", encoding="utf-8", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(("name", "source", "t929", "recount", "tolerance", "deciding", "pass"))
    out.writerows(rows)
print(len(rows), "rows,", sum(not r[-1] for r in rows), "failing")
