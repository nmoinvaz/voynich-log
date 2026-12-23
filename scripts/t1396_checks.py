"""Compare report and finding fields at their own display precision."""
import csv
import math
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1396_blind import cli, require, ROOT, write

TARGET_DRAWS = 1000


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def errors(target, estimate, n, hits):
    m = TARGET_DRAWS
    if target in (0, 1, 1/(m+1)) or estimate in (0, 1, 1/(n+1)):
        old_hits = max(0, min(m, round(target*(m+1)-1)))
        pooled = (old_hits+hits+1)/(m+n+2)
        return tuple(math.sqrt(pooled*(1-pooled)/x) for x in (m, n))
    own = math.sqrt(estimate*(1-estimate)/n)
    return own*math.sqrt(n/m), own


def compare(key, target, row):
    actual = row[key]
    if key == "p":
        t, x = float(target), float(actual)
        a, b = errors(t, x, int(row["draws"]), int(row["hits"]))
        half = .5*10**-len(target.split(".")[1])
        tol = half+4*math.hypot(a, b)
        return tol, int(abs(t-x) <= tol), a, b
    if key.endswith("_JS"):
        return .0005, int(f"{float(actual):.3f}" == f"{float(target):.3f}"), 0, 0
    return 0, int(str(target) == actual), 0, 0


def outcome(rows):
    return "undecided" if all(float(r["p"]) >= .01 for r in rows.values()) else "difference"


def run(data, out):
    report = (ROOT/"results/t193_200.md").read_text().splitlines()
    with (ROOT/"findings.csv").open(newline="", encoding="utf-8") as f:
        finding = next(r for r in csv.reader(f) if r[0] == "F199")
    require(finding[1] == "T200", "finding rotated")
    keep, discard = [{r["layout"]: r for r in read(out/name/"summary.csv")}
                     for name in ("keep", "discard")]
    checks = []
    def add(tag, lg, field, target, source, deciding=True):
        row = keep[lg]
        tol, ok, a, b = compare(field, target, row)
        checks.append((f"{tag}.{lg}.{field}",target,row[field],tol,int(deciding),ok,
                       source,a,b,discard[lg][field]))
    for lg, line in (("A",40), ("B",41)):
        fields = [x.strip() for x in report[line-1].strip("|").split("|")]
        require(fields[0] == "Voynich "+lg and len(fields) == 6, "report row")
        for key, target in zip(("leaf","leaf_JS","opening","opening_JS","p"), fields[1:]):
            add("T200", lg, key, target, f"results/t193_200.md:{line}")
        match = re.search(lg+r" (0\.\d+)/(0\.\d+) \(p (0\.\d+)\)", finding[5])
        require(match, "finding measurements")
        for key, target in zip(("leaf_JS","opening_JS","p"), match.groups()):
            add("F199", lg, key, target, "findings.csv:200")
        parent = [x.strip() for x in report[line-8].strip("|").split("|")]
        require(parent[0] == fields[0], "parent row")
        for key, target in zip(("pool","pool_JS"), parent[1:3]):
            add("T196", lg, key, target, f"results/t193_200.md:{line-7}", False)
        add("source", lg, "draws", str(TARGET_DRAWS), "scripts/t193_200.py:103", False)
    call = outcome(keep)
    checks.append(("F199.call",finding[3],call,0,1,int(finding[3]==call),
                   "findings.csv:200",0,0,outcome(discard)))
    require(len({c[0] for c in checks}) == len(checks), "duplicate comparisons")
    write(out, "checks", "name target recount tolerance deciding pass source SE_target SE_own discard", checks)
    print("checks",len(checks),"deciding",sum(r[4] for r in checks))
    print("failed",[r[:7] for r in checks if not r[5]])
    require(all(c[5] for c in checks if c[4]), "refuted")
    print("supported",call)


def verify(mutate):
    require(compare("leaf_JS","0.812",{"leaf_JS":"0.81249"})[1], "precision")
    require(not compare("leaf_JS","0.812",{"leaf_JS":"0.8126"})[1], "last digit")
    a, b = errors(.1, .1, 250, 24)
    require(b == 2*a, "draw scaling")
    a, b = errors(0, 1/1001, 1000, 0)
    require(a == b and a > 0, "pooled floor")
    require(outcome({"A":{"p":"0.01"}}) == ("difference" if mutate else "undecided"), "strict threshold")


if __name__ == "__main__":
    cli(run, verify)
