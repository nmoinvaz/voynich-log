"""Compare each printed value and apply the two descriptive criteria."""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1434_blind import require, write

TARGET_DRAWS = 200  # scripts/t142_143.py:27–28
REPORT = """A o 5 44.3 0.11 35
A y 22 34.7 0.63 11
A d 18 33.3 0.54 14
A all 70 177.4 0.39 100
B y 40 60.5 0.66 14
B d 35 59.1 0.59 16
B q 16 59.0 0.27 29
B s 52 56.5 0.92 3
B p 8 35.5 0.23 18
B o 19 35.3 0.54 11
B all 193 343.2 0.56 100"""
F141 = {"A":{"o":"0.11", "d":"0.54", "y":"0.63"},
        "B":{"p":"0.23", "q":"0.27", "o":"0.54", "d":"0.59", "y":"0.66", "s":"0.92"}}


def allowance(half, se, draws):
    return half+4*math.hypot(se, se*math.sqrt(draws/TARGET_DRAWS))


def describe(group):
    eligible = {g for g, r in group.items() if g != "all" and float(r["expected"]) >= 30}
    hits = sum(float(group[g]["ratio"]) <= .8 for g in eligible)
    shares = {g:float(r["share"]) for g, r in group.items() if g != "all"}
    return dict(glyphs=" ".join(sorted(eligible)), total=len(eligible), hits=hits,
                general=bool(eligible) and 4*hits >= 3*len(eligible),
                concentrated=max(shares.values()) > 50, largest=max(shares, key=shares.get))


def comparisons(rows):
    def number(source, prefix, lang, glyph, field, target):
        row = rows[lang][glyph]
        half = dict(expected=.05, ratio=.005, share=.5, observed=0)[field]
        fixed = field == "observed" or (glyph == "all" and field == "share")
        se = 0 if fixed else float(row["se_"+field])
        tol = 0 if fixed else allowance(half, se, int(row["draws"]))
        actual = float(row[field])
        return (f"{prefix}.{lang}.{glyph}.{field}", target, row[field], tol,
                abs(actual-float(target)) <= tol, source, se)

    for line, entry in enumerate(REPORT.splitlines(), 20):
        lang, glyph, *targets = entry.split()
        for field, target in zip(("observed","expected","ratio","share"), targets, strict=True):
            yield number(f"results/t142_143.md:{line}", "T143", lang, glyph, field, target)

    ledger = "findings.csv:142"
    decisions = {}
    for lang, ratios in F141.items():
        for g, target in ratios.items():
            yield number(ledger, "F141", lang, g, "ratio", target)
        info = decisions[lang] = describe(rows[lang])
        cases = dict(glyphs=" ".join(sorted(ratios)), total=len(ratios),
                     hits=3 if lang == "A" else 5, general=True, concentrated=False)
        if lang == "A":
            cases["largest"] = "o"
        for field, target in cases.items():
            source = "tasks.csv:144" if field in ("general", "concentrated") else ledger
            yield (f"rule.{lang}.{field}", target, info[field], 0, info[field] == target, source, 0)
    shares = {lang+"."+g:float(r["share"]) for lang, group in rows.items()
              for g, r in group.items() if g != "all"}
    largest = max(shares, key=shares.get)
    yield ("F141.largest", "A.o", largest, 0, largest == "A.o", ledger, 0)
    call = "general" if all(d["general"] for d in decisions.values()) else "other"
    yield ("F141.call", "general", call, 0, call == "general", ledger, 0)


def run(out):
    with (out/"summary.csv").open() as stream:
        source = list(csv.DictReader(stream))

    def evaluate(mode):
        return comparisons({lang:{r["glyph"]:r for r in source
                                  if r["braces"] == mode and r["language"] == lang}
                            for lang in "AB"})

    result = []
    for old, new in zip(evaluate("delete"), evaluate("keep"), strict=True):
        name, target, value, tol, ok, source_name, se = old
        require(old[:2] == new[:2], "alignment")
        result.append({"name":name, "target":target, "recount":value, "tolerance":tol,
                       "deciding":1, "pass":int(ok), "source":source_name, "se_own":se,
                       "committed":new[2], "committed_tolerance":new[3],
                       "committed_matches":int(new[4])})
    require(len({row["name"] for row in result}) == len(result), "duplicate row")
    write(out/"checks.csv", result)
    print(len(result), "deciding")
    for key in ("pass", "committed_matches"):
        print(key, "failed", [row["name"] for row in result if not row[key]])


def test(mutate):
    toy = {g:dict(expected=30, ratio=.8, share=12) for g in "abc"}
    toy["d"] = dict(expected=31, ratio=.9, share=14)
    toy["e"] = dict(expected=29.999, ratio=.3, share=50)
    stats = describe(toy)
    require(stats["total"] == 4 and stats["hits"] == 3, "cutoffs")
    require(stats["general"] and stats["concentrated"] == mutate, "criteria")
    require(math.isclose(allowance(.05, .25, 200), .05+math.sqrt(2)), "tolerance")
    toy["e"]["share"] = 50.01
    require(describe(toy)["concentrated"], "unprinted glyph")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(Path(sys.argv[2]))
