"""Compare printed manuscript fields, summaries and calls under fixed controls."""
import csv
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1384_blind import LAGS, ROOT, cli, require, save


def rows(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def collect(base):
    values, errors = {}, {}
    for r in rows(base/"quires.csv"):
        values[r["layout"]+".Q."+r["quire"]] = int(r["pages"])
    for r in rows(base/"means.csv"):
        key = ".".join((r["layout"], r["group"], r["k"]))
        values[key] = float(r["D"])
        values[key+".n"] = int(r["n"])
    for r in rows(base/"summary.csv"):
        lg = r["layout"]+"."
        for name in ("G", "lower", "upper", "gap1", "gap2", "gap4", "gap8"):
            values[lg+name] = float(r[name])
        values[lg+"call"] = r["call"]
        for key in ("lower", "upper"):
            errors[lg+key] = (float(r[key+"_se"]), int(r["draws"]))
    values["B.step"] = "yes" if min(values["B.gap1"], values["B.gap2"]) >= .1 else "no"
    values["F271"] = ("supported" if values["B.call"] == "smooth" and values["B.step"] == "yes"
                      and values["A.call"] == "no verdict (control failed)" else "unconfirmed")
    return values, errors


def tolerance(se, draws):
    target = se*math.sqrt(draws/300)
    return .005+4*math.hypot(se, target), target


def test(old, new, error=None):
    if error is not None:
        tol, target = tolerance(*error)
        return tol, int(abs(new-float(old)) <= tol), target, error[0]
    if isinstance(new, float):
        return .005, int(f"{new:.2f}" == f"{float(old):.2f}"), 0, 0
    return 0, int(str(old) == str(new)), 0, 0


def reports(lg, file, first, values, add):
    doc = (ROOT/file).read_text().splitlines()
    def field(suffix, key, old, offset):
        add(suffix, lg+"."+key, old, f"{file}:{first+offset}")
    quires = re.findall(r"([A-Z]) \((\d+)\)", doc[first-1])
    require({lg+".Q."+q for q, _ in quires} == {k for k in values if k.startswith(lg+".Q.")},
            "quire set")
    for q, n in quires:
        field("header", "Q."+q, n, 0)
    row = [x.strip() for x in doc[first+3].strip("|").split("|")]
    require(row[0] == "**Voynich "+lg+"**" and len(row) == 10, "table format")
    for i, k in enumerate(LAGS):
        field("table", "same."+str(k), row[1+i], 4)
        d, n = re.fullmatch(r"(\d+\.\d+) \((\d+)\)", row[5+i]).groups()
        field("table", "cross."+str(k), d, 4)
        field("table", "cross."+str(k)+".n", n, 4)
    for label, line, offset in (("table", row[-1], 4), ("summary", doc[first+8], 9)):
        numbers = re.findall(r"[+-]\d+\.\d+", line)
        keys = ["G", "lower", "upper"] + (["gap1", "gap2"] if offset == 9 else [])
        require(len(numbers) == len(keys), "summary precision")
        for name, number in zip(keys, numbers):
            field(label, name, number, offset)
    require(doc[first+7].endswith("PASS" if lg == "B" else "FAIL"), "fixed control changed")
    field("summary", "call", doc[first+8].split(" -> ")[1], 9)


def run(data, out):
    keep, errors = collect(out/"keep")
    discard, _ = collect(out/"discard")
    checks = []
    def record(prefix, key, target, source, decides=True):
        value = keep[key]
        tol, ok, se0, se1 = test(target, value, errors.get(key))
        checks.append((prefix+"."+key, target, value, tol, int(decides), ok, source, se0, se1, discard[key]))
    for lg in "AB":
        for tag, file, line in (("combined", "results/t269.md", 1 if lg == "A" else 12),
                                ("single", "results/t269_"+lg+".md", 1)):
            reports(lg, file, line, keep,
                    lambda section, key, old, src: record(tag+"."+section, key, old, src))

    source = "findings.csv:272"
    with (ROOT/"findings.csv").open(encoding="utf-8", newline="") as stream:
        findings = {r[0]: r for r in csv.reader(stream) if r[0] in ("F270", "F271")}
    _, task, _, verdict, claim, summary, *_ = findings["F271"]
    require(task == "T269" and "smooth inside quires" in claim and "add a step" in claim, "finding claim")
    a, b = summary.split("A: ")[1], summary.split("QUIRE control")[0]
    for lg, series, text in (("A", a.split("same-quire ")[1], a.split("same-quire ")[0]),
                             ("B", claim.split("then level: ")[1].split(")")[0], b)):
        same = re.findall(r"\d+\.\d+", series)
        contrasts = re.findall(r"[+-]\d+\.\d+", text)
        fields = ["G", "lower", "upper", "gap1"] + (["gap2"] if lg == "B" else [])
        require(len(same) == len(LAGS) and len(contrasts) == len(fields), "finding fields")
        for k, d in zip(LAGS, same):
            record("F271", lg+".same."+str(k), d, source)
        for key, value in zip(fields, contrasts):
            record("F271", lg+"."+key, value, source)
    cross, within = re.search(r"quire break (\d+\.\d+) vs (\d+\.\d+)", claim).groups()
    step = re.search(r"larger quire steps \(([+]\d+\.\d+)\)", claim)[1]
    for key, target in (("B.cross.1",cross), ("B.same.1",within), ("A.gap1",step),
                        ("B.call","smooth"), ("B.step","yes"), ("F271",verdict)):
        record("finding", key, target, source)
    parent = (ROOT/"results/t268.md").read_text().splitlines()
    for lg, ln in (("A",11), ("B",23)):
        matches = re.findall(r"quire (\d+\.\d+) \((\d+) pairs\)", parent[ln-1])
        require(len(matches) == 2, "parent adjacency")
        for group, (d, n) in zip(("same","cross"), matches):
            key = lg+"."+group+".1"
            record("T268", key, d, f"results/t268.md:{ln}", False)
            record("T268", key+".n", n, f"results/t268.md:{ln}", False)
        part = findings["F270"][5].split(lg+": same quire ")[1].split(";")[0]
        matches = re.findall(r"(\d+\.\d+)(?: \((\d+)(?: pairs)?\))?", part)
        require(len(matches) == 2, "parent finding")
        for group, (d, n) in zip(("same","cross"), matches):
            key = lg+"."+group+".1"
            record("F270", key, d, "findings.csv:271", False)
            if n:
                record("F270", key+".n", n, "findings.csv:271", False)
    require(len({x[0] for x in checks}) == len(checks), "duplicate name")
    save(out, "checks", "name T269 recount tolerance deciding pass source SE_target SE_own discard", checks)
    print("checks", len(checks), "deciding", sum(x[4] for x in checks))
    print("failures", [x[:7] for x in checks if not x[5]])
    print("printed deviations", [x[0] for x in checks if x[8] and round(x[2], 2) != float(x[1])])
    require(all(x[5] for x in checks if x[4]), "refuted")
    print("supported")


def verify(mutate):
    require(test("1.52", 1.524)[1] and not test("1.52", 1.526)[1], "printed precision")
    require(test("99", 100)[1] == 0, "exact counts")
    require(test("+0.06", .12, (.01, 300))[1] == 1, "combined error")
    require(test("+0.06", .123, (.01, 300))[1] == int(mutate), "interval tolerance")


if __name__ == "__main__":
    cli(run, verify)
