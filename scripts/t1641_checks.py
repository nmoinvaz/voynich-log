"""Judge the recount under the code's convention, and compare T1624's rerun with its committed files.

usage: t1641_checks.py <scratch>     (the directory t1641_run.sh filled)
"""
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from t1641_recount import call, outcome

work = Path(sys.argv[1])
final = json.loads(Path("results/t1641/final/values.json").read_text())
theirs = json.loads((work / "theirs" / "control.json").read_text())
committed = work / "copy" / "results" / "t1624"

with tempfile.TemporaryDirectory(dir=work) as tmp:
    out = Path(tmp) / "rows.csv"
    subprocess.run([sys.executable, "-B", "-s", "scripts/t1641_blind.py", "results/t1641/final/values.json",
                    str(out)], check=True, capture_output=True)
    rows = list(csv.DictReader(out.open()))

by_name = {r["value"]: r for r in rows}
keys = {"ch/sh": "ch", "o/qo": "o", "t/k": "t"}
for fam, key in keys.items():
    mine = final["IT2a"]["control"][fam]
    their_ds = [d["D"] for d in theirs[key]["planted"]["draws"]]
    mean = sum(their_ds) / 20
    var = sum((d - mean) ** 2 for d in their_ds) / 19
    tol = 4 * math.sqrt(var / 20 + mine["sd_d"] ** 2 / 20) + 0.00005
    row = by_name[f"IT2a {fam} mean planted D"]
    row["tolerance"] = f"{tol:.5f}"
    row["pass"] = "yes" if abs(mine["mean_d"] - float(row["logged"])) <= tol else "no"
    gate = by_name[f"IT2a {fam} gate"]
    ok = all(by_name[f"IT2a {fam} {arm} passes"]["pass"] == "yes" for arm in ("planted", "unplanted"))
    gate["pass"] = "yes" if ok else "no"


def add(value, logged, yours, ok, decides=False, tol="exact"):
    rows.append({"value": value, "logged": str(logged), "yours": str(yours), "tolerance": tol,
                 "pass": "yes" if ok else "no", "decides": "yes" if decides else "no"})


# A gate inside the count tolerance is taken as T1624 logs it, and the outcomes and call follow it.
judged = {}
for fam, key in keys.items():
    inside = by_name[f"IT2a {fam} gate"]["pass"] == "yes"
    logged_gate = by_name[f"IT2a {fam} gate"]["logged"] == "passes"
    judged[fam] = logged_gate if inside else final["IT2a"]["control"][fam]["gate"]
outcomes = [outcome(judged[f], final["IT2a"]["score"].get(f)) for f in keys]
for fam, got in zip(keys, outcomes):
    name = f"IT2a {fam} outcome"
    row = by_name[name]
    add(name + " on own draws alone", row["logged"], row["yours"], row["logged"] == row["yours"])
    row["yours"], row["pass"] = got, "yes" if row["logged"] == got else "no"
row = by_name["call"]
add("call on own draws alone", row["logged"], row["yours"], row["logged"] == row["yours"])
row["yours"] = call(outcomes, [judged[f] for f in keys])
row["pass"] = "yes" if row["logged"] == row["yours"] else "no"

for fam, n in (("ch/sh", 18), ("o/qo", 23), ("t/k", 24)):
    got = len(final["IT2a"]["pairs"][fam])
    add(f"IT2a {fam} twin pairs (control.md)", n, got, got == n)
for name in ("pairs.json", "pairs.md", "control.json", "control.md", "score.json", "score.md"):
    same = (committed / name).read_bytes() == (work / "theirs" / name).read_bytes()
    add(f"T1624 rerun {name}", "committed", "identical" if same else "differs", same, True, "bytes")
plan = (committed / "plan.md").read_text()
for path, digest in re.findall(r"\| `((?:dl|results|scripts)/[^`]+)` \| `([0-9a-f]{64})` \|", plan):
    real = Path(path) if path.startswith("dl/") else work / "copy" / path
    if not real.exists():
        continue
    got = hashlib.sha256(real.read_bytes()).hexdigest()
    add(f"SHA-256 {path}", digest[:12], got[:12], got == digest)

with open("results/t1641/checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["value", "logged", "yours", "tolerance", "pass", "decides"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
bad = [r for r in rows if r["pass"] == "no"]
for r in bad:
    print("FAIL", r["value"], r["logged"], r["yours"], r["decides"])
print(len(rows), "rows,", sum(r["decides"] == "yes" for r in rows), "deciding,", len(bad), "fail")
sys.exit(1 if any(r["decides"] == "yes" for r in bad) else 0)
