"""Apply the frozen comparison tolerances and the control gate."""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1443_blind import require, write
from t1443_review import PERCENT

TARGET_DRAWS = 1000  # scripts/t206_208.py:13,142


def call(control_p, rate, ref, p):
    if control_p >= .01:
        return "control-failed"
    if rate >= 1.2*ref and p < .01:
        return "supported"
    return "refuted" if p >= .05 else "undecided"


def compare(target, actual, row, field):
    if field not in ("rate", "reference", "p"):
        return 0, 0, str(actual) == target
    digits = len(target.split(".")[1])
    half = .5*10**-digits
    if field == "rate":
        return half, 0, f"{actual:.{digits}f}" == target
    n = int(row["draws"])
    if field == "reference":
        se = float(row["se_reference"])
    else:
        q = actual
        own = int(row["hits"])
        other = max(0,round(float(target)*(TARGET_DRAWS+1)-1))
        if own in (0,n) or other in (0,TARGET_DRAWS):
            q = (own+other+1)/(n+TARGET_DRAWS+2)
        se = math.sqrt(q*(1-q)/n)
    tol = half+4*math.hypot(se, se*math.sqrt(n/TARGET_DRAWS))
    return tol, se, abs(actual-float(target)) <= tol


def targets():
    report = "results/t207_208.md:"
    ledger = "findings.csv:360"
    yield "report.setup",report+"17","real","n draws","74 1000"
    yield "report.real",report+"21","real","n rate reference p","74 0.0596 0.0769 0.903"
    yield "report.plant",report+"22","planted","percent n rate reference p","30 74 0.1137 0.0769 0.022"
    yield "report",report+"24","planted","gate","FAIL"
    yield "report",report+"25","real","call","control-failed"
    yield "F359.prose.real",ledger,"real","n rate reference p lower","74 0.060 0.077 0.90 True"
    yield "F359.prose.plant",ledger,"planted","percent p","30 0.022"
    yield "F359.evidence.real",ledger,"real","n rate reference p","74 0.0596 0.0769 0.903"
    yield "F359.evidence.plant",ledger,"planted","rate p","0.1137 0.022"
    yield "F359.control",ledger,"planted","percent gate","30 FAIL"
    yield "F359",ledger,"real","call","control-failed"


def evaluate(arms):
    real, plant = arms["real"], arms["planted"]
    require(real["reference"] == plant["reference"] and real["draws"] == plant["draws"],
            "common reference")
    observed = float(real["rate"])
    ref = float(real["reference"])
    control_p = float(plant["p"])
    derived = dict(percent=PERCENT, lower=observed<ref, gate="PASS" if control_p<.01 else "FAIL",
                   call=call(control_p, observed, ref, float(real["p"])))
    for name, source, arm, keys, expected in targets():
        row = arms[arm]
        for field, target in zip(keys.split(), expected.split(), strict=True):
            value = derived[field] if field in derived else row[field]
            if field in ("rate", "reference", "p"):
                value = float(value)
            tol, se, ok = compare(target, value, row, field)
            yield dict(name=name+"."+field, target=target, recount=value, tolerance=tol,
                       deciding=1, **{"pass":int(ok)}, source=source, se_own=se)


def run(out):
    with (out/"summary.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    keep, discard = [list(evaluate({r["arm"]:r for r in rows if r["braces"] == mode}))
                     for mode in ("keep", "delete")]
    require(len({r["name"] for r in keep}) == len(keep), "duplicate comparison")
    for r, alt in zip(keep, discard, strict=True):
        require(r["name"] == alt["name"], "alignment")
        r["deleted"] = alt["recount"]
    write(out/"checks.csv", keep)
    print(len(keep),"deciding, failing rows", [r["name"] for r in keep if not r["pass"]])


def test(mutate):
    require(call(.01, .6, .1, .001) == ("supported" if mutate else "control-failed"), "gate")
    require(call(.009, .12, .1, .009) == "supported", "ratio")
    require(call(.009, .12, .1, .05) == "refuted", "refutation")
    require(call(.009, .12, .1, .01) == "undecided", "indeterminate")
    require(not compare("0.0596", .05966, {}, "rate")[2], "precision")
    row = dict(draws=1000, hits=0)
    require(compare("0.001", 1/1001, row, "p")[1] > 0, "floor")
    require(compare("0.0769", .077, dict(draws=1000,se_reference=.001),
                    "reference")[2], "mean")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(Path(sys.argv[2]))
