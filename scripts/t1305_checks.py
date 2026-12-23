"""Compare T751's printed results to the convention-adjusted recount."""
import csv
from math import sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1305_blind import write

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT/"results/t751"


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def run(folder):
    r = folder/"review"
    papers = {s: (ORIG/(s+".md")).read_text().splitlines() for s in ("gate", "tables", "README")}
    inv = {x["sample"]: x for x in read(r/"inventory.csv")}
    frame = read(r/"frame.csv")[0]
    tests = {(x["sample"], x["test"]): x for x in read(r/"scores.csv")}
    pairs = {(x["left"], x["right"]): x for x in read(r/"pairs.csv")
             if x["sample"] == "All" and int(x["gaps"]) >= 30}
    plants = read(r/"gate.csv")
    hits = sum(int(x["detected"]) for x in plants)
    tol_hits = 3*sqrt(hits*(1-hits/len(plants)))
    output = []

    def cells(s, n):
        return [v.strip() for v in papers[s][n-1].strip("|").split("|")]

    def add(s, n, label, target, got, deciding=False, err=None):
        file = "findings.csv" if s == "F841" else f"results/t751/{s}.md"
        text = str(target).replace(",", "").lstrip("+").rstrip("%")
        tolerance = 0
        try:
            value = float(text)
        except ValueError:
            passed = str(got) == text
        else:
            decimals = len(text.split(".")[1]) if "." in text else 0
            if err is not None:
                tolerance = float(err)
                passed = abs(round(float(got), decimals)-value) <= tolerance
            elif "." in text or "%" in str(target):
                passed = round(float(got), decimals) == value
                tolerance = f"round {decimals} dp"
            else:
                passed = float(got) == value
        output.append((f"{s}.{n}.{label}", target, got, tolerance, int(deciding), int(passed),
                       f"{file}:{n}"))

    def compare(s, n, prefix, expected, row, names, deciding=False):
        for key, value in zip(names.split(), expected, strict=True):
            add(s, n, prefix+"."+key, value, row[key], deciding, row.get("tol_"+key))

    compare("gate", 5, "frame", cells("gate", 5), dict(frame, **inv["All"]),
            "frame both matched gaps marks joins", True)
    compare("tables", 17, "frame", cells("tables", 17), frame, "frame both matched", True)
    compare("gate", 7, "scale", ["0.052613", "0.021126"], read(r/"prob.csv")[0], "doubtful joins", True)
    for i, x in enumerate(plants, 11):
        row = dict(x, detected="yes" if int(x["detected"]) else "no")
        compare("gate", i, "plant", cells("gate", i), row, "trial marks joins pairs rho mean p detected")

    f = next(i for i, line in enumerate((ROOT/"findings.csv").read_text().splitlines(), 1)
             if line.startswith("F841,"))
    call = "untestable" if hits < 16 else "same pairs" if float(tests["All", "matched"]["p"]) < .05 else "not"
    for s, n in (("gate", 32), ("tables", 3), ("README", 5), ("F841", f)):
        add(s, n, "detections", 15, hits, True, tol_hits)
        add(s, n, "trials", 20, len(plants), True)
        add(s, n, "call", "untestable", call, True)
    for i, sample in enumerate(("All", "A", "B")):
        compare("tables", 9+i, sample, cells("tables", 9+i)[1:], inv[sample],
                "lines pages gaps marks joins inner cuts", i == 0)
        compare("tables", 45+i, sample, cells("tables", 45+i)[1:5], inv[sample],
                "marks comma_joins periods period_joins")
        compare("tables", 45+i, sample+".period", cells("tables", 45+i)[5:],
                tests[sample, "period"], "pairs rho mean p", i == 0)
        for j, test in enumerate(("matched", "GC", "ZL", "inner", "both")):
            n = 23+5*i+j
            fields = "pairs rho" if test == "both" else "pairs rho mean p"
            compare("tables", n, sample+"."+test, [x for x in cells("tables", n)[2:] if x],
                    tests[sample, test], fields, i == 0 and j < 2)

    uncertainty = {(x["left"], x["right"]): x["tol_percent"] for x in read(r/"exchange.csv")}
    assert len(pairs) == 46
    verified = set()
    for n in range(55, 101):
        values = cells("tables", n)
        key = tuple(values[:2])
        tag = "/".join(key)
        add("tables", n, "pair", tag, tag if key in pairs else "missing", True)
        if key not in pairs:
            continue
        assert key not in verified
        verified.add(key)
        row = pairs[key]
        def pct(num, denom):
            return 100*(int(row[num])/max(1, int(row[denom])))
        entries = (row["gaps"], pct("marks", "gaps"), pct("joins", "gaps"),
                   100*float(row["simulated"]), pct("gc_marks", "gc"), row["gc"],
                   row["inner"], pct("cuts", "inner"))
        names = "gaps doubt_pct join_pct exchange_pct GC_pct GC_gaps inner cut_pct".split()
        for label, orig, value in zip(names, values[2:], entries, strict=True):
            add("tables", n, tag+"."+label, orig, value, label in names[:3],
                uncertainty[key] if label == "exchange_pct" else None)

    for n, name in enumerate(("matched", "GC", "ZL", "inner", "period"), 11):
        compare("README", n, name, cells("README", n)[1:], tests["All", name],
                "pairs rho mean p", name in ("matched", "GC", "period"))
    pooled = inv["All"]
    for s, n in (("README", 5), ("F841", f)):
        compare(s, n, "pooled", [467, 14574, 2069], pooled, "joins gaps lines", True)
        add(s, n, "required", 16, 16, True)
    for s, n in (("README", 7), ("F841", f)):
        compare(s, n, "matched", [46, "0.889", "0.520", "0.0001"], tests["All", "matched"],
                "pairs rho mean p", True)
    compare("F841", f, "GC", ["0.878"], tests["All", "GC"], "rho", True)
    compare("F841", f, "period", ["0.686", "0.130"], tests["All", "period"], "rho mean", True)
    compare("README", 7, "commas", [416, 1163], pooled, "comma_joins marks")
    add("README", 7, "comma_pct", "36%", 100*int(pooled["comma_joins"])/int(pooled["marks"]))
    for sample, x in (("A", "0.912"), ("B", "0.850")):
        compare("README", 17, sample, [x, "0.0001"], tests[sample, "matched"], "rho p")
    compare("README", 21, "periods", [13411, 51], pooled, "periods period_joins")
    add("README", 21, "period_pct", "0.4%", 100*int(pooled["period_joins"])/int(pooled["periods"]))
    for sample, rho, value, label in (("All", "0.686", "0.130", "mean"),
                                      ("B", "0.664", "-0.031", "mean"), ("A", "0.346", "0.074", "p")):
        compare("README", 21, sample, [rho, value], tests[sample, "period"], "rho "+label,
                sample == "All")
    rates = [100*int(v["joins"])/int(v["gaps"]) for v in pairs.values()]
    add("README", 22, "min_join_pct", "0%", min(rates))
    add("README", 22, "max_join_pct", "44%", max(rates))
    add("README", 22, "joins", 467, pooled["joins"], True)
    compare("README", 23, "inner", [209, 58796], pooled, "cuts inner")
    compare("README", 23, "cut", [26, "-0.496", "0.998"], tests["All", "inner"], "pairs rho p")
    compare("README", 24, "both", [46, "0.930"], tests["All", "both"], "pairs rho")
    assert len(set(v[0] for v in output)) == len(output)
    write(folder/"checks.csv", "name T751 recount tolerance deciding pass source", output)
    print("rows", len(output), "deciding", sum(row[4] for row in output))
    print("failures", [v for v in output if not v[5]])
    print("refuted" if any(v[4] and not v[5] for v in output) else "supported")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
