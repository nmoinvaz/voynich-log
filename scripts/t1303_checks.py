"""Check the reported cells and repeated prose at their published precision."""
import csv
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1303_blind as blind

SOURCE = Path(__file__).resolve().parents[1]/"results/t659"


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def numeric(path):
    return {r["group"]: {k: float(v) for k, v in r.items() if k != "group"}
            for r in read(path)}


def verify(base):
    out = base/"review"
    counts = numeric(out/"summary.csv")
    trials = read(out/"plants.csv")
    models = read(out/"model.csv")
    refs = {p: (SOURCE/(p+".md")).read_text().splitlines() for p in ("tables", "README")}
    ledger = (SOURCE.parents[1]/"findings.csv").read_text().splitlines()
    ref = next(i for i, s in enumerate(ledger, 1) if s.startswith("F738,"))
    checks = []

    def put(source, line, name, report, actual, deciding=True, error=None):
        text = str(report).replace("−", "-").replace(",", "").strip("%+")
        if error is not None:
            tol = error
            ok = abs(actual-float(text)) <= tol
        elif isinstance(actual, str):
            tol, ok = 0, text == actual
        else:
            target = Decimal(text)
            tol = 0 if "." not in text else "round "+str(-target.as_tuple().exponent)+" dp"
            ok = (actual == target if tol == 0 else
                  Decimal(str(actual)).quantize(target) == target)
            if float(actual).is_integer():
                actual = int(actual)
        file = "findings.csv" if source == "F738" else f"results/t659/{source}.md"
        checks.append((source+"."+str(line)+"."+name, report, actual, tol, int(deciding), int(ok), f"{file}:{line}"))

    def cells(source, line):
        return [s.strip() for s in refs[source][line-1].strip("|").split("|")]

    def fields(source, line, group, labels, published):
        r = counts[group]
        for label, value in zip(labels.split(), published, strict=True):
            put(source, line, group+"."+label, value, r[label], error=r.get("tol_"+label))

    for i, group in enumerate(blind.GROUPS):
        r = counts[group]
        for label, num, den in [
                ("last_pct", "last", "lines"), ("first_pct", "first", "lines"),
                ("agreement", "unanimous", "readable"), ("share", "m", "unanimous"),
                ("m_agree", "m", "any_m"), ("strict_pct", "joined", "discrepant"),
                ("flex_pct", "flexible", "discrepant")]:
            r[label] = 100*r[num]/r[den]
        r["gap"] = 100*(r["last"]-r["first"])/r["lines"]
        r["verdict"] = ("less reliable" if r["gap"] <= -5 and r["high"] < 0 else
                        "as reliable" if r["low"] >= -3 and r["high"] <= 3 else "undecided")
        for start, labels in [
                (17, "pages lines single last last_pct first first_pct gap low high verdict"),
                (25, "inventory readable unanimous agreement m share any_m m_agree"),
                (33, "discrepant joinable joined strict_pct flexible flex_pct")]:
            fields("tables", start+i, group, labels, cells("tables", start+i)[1:])
        p = cells("README", 10+i)
        fields("README", 10+i, group, "lines last_pct first_pct gap low high",
               p[1:5]+p[5].split(" to "))
        p = cells("README", 33+i)
        fields("README", 33+i, group, "m unanimous share any_m",
               p[1].split(" / ")+[p[2], p[3].split(" / ")[1]])
        put("README", 33+i, group+".overlap_m", p[3].split(" / ")[0], r["m"])

    for line, labels, reported in [
            (3, "verdict", ["undecided"]), (19, "single", [20]),
            (27, "unanimous readable", [3719, 3793]), (28, "m any_m", [575, 594]),
            (53, "discrepant joinable", [753, 727]), (54, "joined", [0]),
            (56, "flexible discrepant flex_pct", [352, 753, "46.746%"])]:
        fields("README", line, "AB", labels, reported)
    fields("F738", ref, "AB", "last_pct first_pct gap low high",
           ["98.02%", "88.83%", "9.19", "7.86", "10.56"])
    fields("F738", ref, "AB", "m any_m unanimous readable discrepant flexible joined verdict",
           [575, 594, 3719, 3793, 753, 352, 0, "undecided"])
    fields("F738", ref, "A", "gap", ["8.03"])
    fields("F738", ref, "B", "gap", ["9.90"])

    zl, inv = blind.read(Path(sys.argv[2])/"ivtff/ZL3b-n.txt")
    selfcheck = [blind.endpoints([zl[k]]*3) for k in inv if zl[k] and zl[k][0] and zl[k][-1]]
    n = len(selfcheck)
    last = sum(r["last"] for r in selfcheck)
    first = sum(r["first"] for r in selfcheck)
    diff = 100*(last-first)/n
    for label, v, x in zip(("trials", "min", "max", "last", "last_n", "first", "first_n"),
                           [1, diff, diff, last, n, first, n], [1, 0, 0, 3912, 3912, 3912, 3912]):
        put("tables", 7, "self."+label, x, v, False)
    put("F738", ref, "self_pct", "100%", 100*(last+first)/(2*n), False)
    for j, arm in enumerate(("Last", "All")):
        chosen = [r for r in trials if r["stage"] == "3" and r["arm"] == arm]
        gaps = [float(r["gap"]) for r in chosen]
        passed = sum(int(r["passed"]) for r in chosen)
        for name, val, obs in zip(("trials", "min", "max", "passes"), cells("tables", 8+j)[1:],
                                  (len(gaps), min(gaps), max(gaps), passed), strict=True):
            put("tables", 8+j, arm+"."+name, val, obs, False)
        put("README", 71, arm+".passes", 20, passed, False)
    for key, expected in (("lines", 1782+1905), ("initial_first", 1765+1873),
                          ("initial_last", 1749+1476)):
        put("tables", 11, "T654."+key, expected, counts["AB"][key], False)
    for i, row in enumerate(models):
        prefix = row["sample"]+"."+row["edition"]+"."
        row["within"] = "yes" if abs(float(row["change"])) <= 20 else "no"
        def model(source, line, columns, values):
            for key, v in zip(columns.split(), values, strict=True):
                actual = row[key] if key == "within" else float(row[key])
                put(source, line, prefix+key, v, actual, False)
        model("tables", 41+i, "lines scored excess z baseline change within",
              cells("tables", 41+i)[2:])
        if i >= 2:
            model("README", 37+i, "baseline excess change z", cells("README", 37+i)[1:])
            model("F738", ref, "baseline excess", [["0.142", "0.142"], ["0.152", "0.144"]][i-2])
    blind.save(base/"checks.csv", "name T659 recount tolerance deciding pass source", checks)
    assert len(set(r[0] for r in checks)) == len(checks)
    print("rows", len(checks), "deciding", sum(r[4] for r in checks))
    print("failures", [r for r in checks if not r[5]])
    print("refuted" if any(r[4] and not r[5] for r in checks) else "supported")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
