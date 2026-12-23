"""Apply the frozen comparisons to the reviewed summary."""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1414_blind import require, write
from t1414_review import BOTTOM, TOP, MARKS

TARGET_DRAWS = 5000  # scripts/t338_339.py:15,58,107,112–113


def call(effect, p, width):
    if effect >= 1.5 and p < 0.01:
        return "supported"
    if effect < (0.5 if width else 1.1) or p >= 0.2:
        return "refuted"
    return "undecided"


def compare(target, value, draws=None):
    if isinstance(value, str):
        return 0, value == target
    if "." not in target:
        return 0, value == int(target)
    places = len(target.split(".")[1])
    half = 0.5*10**(-places)
    if draws is None:
        return half, f"{value:.{places}f}" == f"{float(target):.{places}f}"
    own = float(value)
    t = float(target)
    n = TARGET_DRAWS
    ht, ho = round(t*(n+1)-1), round(own*(draws+1)-1)
    q = own
    if ht <= 0 or ho <= 0 or ht == n or ho == draws:
        q = (max(0, ht)+max(0, ho)+1)/(n+draws+2)
    se = math.sqrt(q*(1-q)/draws)
    limit = half+4*math.hypot(se, se*math.sqrt(draws/n))
    return limit, abs(t-own) <= limit


def values(summary):
    out = {"top_pct": TOP, "bottom_pct": BOTTOM, "draws": int(summary["width"]["draws"])}
    for name, row in summary.items():
        require(int(row["draws"]) == out["draws"], "draws differ")
        for field in ("high", "low", "effect", "p"):
            out[name+"."+field] = float(row[field])
        if name in ("any", "width"):
            prefix = "tokens" if name == "any" else "lines"
            for side in ("high", "low"):
                out[prefix+"."+side] = int(row["n_"+side])
                if name == "any":
                    out["pct."+side] = 100*out["any."+side]
            out[name+".call"] = call(out[name+".effect"], out[name+".p"], name == "width")
    return out


def targets():
    report = "results/t338_339.md:"
    ledger = "findings.csv:"
    yield "report", report+"3", "top_pct bottom_pct tokens.high tokens.low draws", "20 50 404 1008 5000"
    width = "lines.high lines.low width.high width.low width.effect width.p"
    yield "report", report+"11", width, "151 333 -0.71 +0.42 -1.13 0.9400"
    yield "report", report+"15", "width.call", "refuted"
    mark_values = ("0.072 0.125 0.57 0.9996", "0.059 0.040 1.50 0.1032",
                   "0.050 0.027 1.85 0.1906", "0.168 0.182 0.93 0.9162")
    for i, name in enumerate(MARKS):
        keys = " ".join(name+"."+f for f in ("high", "low", "effect", "p"))
        yield "report", report+str(21+i), keys, mark_values[i]
    yield "report", report+"27", "any.call", "refuted"
    yield "F360", ledger+"361", width+" width.call", "151 333 -0.71 +0.42 -1.13 .94 refuted"
    yield "F361", ledger+"362", "pct.high pct.low any.effect any.p any.call draws", "16.8 18.2 .93 .92 refuted 5000"
    yield "F361", ledger+"362", "comma.high comma.low comma.effect", ".072 .125 .57"
    yield "F361", ledger+"362", "alternate.high alternate.low alternate.p", ".059 .040 .10"
    yield "F361", ledger+"362", "gap.high gap.low gap.p", ".050 .027 .19"
    yield "F361", ledger+"362", "any.high any.low", ".168 .182"


def run(out):
    with (out/"summary.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    kept, deleted = [values({r["metric"]:r for r in rows if r["braces"] == mode})
                     for mode in ("keep", "delete")]
    checks = []
    for prefix, source, keys, expected in targets():
        for key, target in zip(keys.split(), expected.split(), strict=True):
            draws = kept["draws"] if key.endswith(".p") else None
            tolerance, passed = compare(target, kept[key], draws)
            checks.append((prefix+"."+key, target, kept[key], tolerance, 1, int(passed),
                           source, deleted[key]))
    require(len(set(row[0] for row in checks)) == len(checks), "duplicate")
    write(out/"checks.csv", "name target recount tolerance deciding pass source deleted", checks)
    print(len(checks), "deciding,", sum(1-row[5] for row in checks), "failed")


def test(mutate):
    require(compare(".125", 0.1254)[1] and not compare(".125", 0.1256)[1], "precision")
    require(compare("10", 10-int(mutate))[1], "exact counts")
    require(compare("0.0002", 1/5001, 5000)[0] > 0.00005, "pooled floor")
    require(compare(".9400", .941, 5000)[1] and not compare(".9400", .99, 5000)[1], "draws")
    require(call(1.5, .009, True) == "supported" and call(1.5, .01, False) == "undecided"
            and call(1.09, .01, False) == "refuted" and call(.5, .2, True) == "refuted", "bars")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(Path(sys.argv[2]))
