"""Compare the manuscript values with each printed occurrence."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1426_blind import require, write

PLAIN = {"Latin": .734, "Italian": .793, "German": .814, "Finnish": .774}
TIMM, VIETNAMESE = .802, .945
SYLLABLES = (.867, .935, .872)


def verdict(answers):
    if all(answers):
        return "supported"
    return "undecided" if any(answers) else "refuted"


def inside(x):
    return min(SYLLABLES) <= x <= max(SYLLABLES)


def read(out):
    with (out/"summary.csv").open() as stream:
        entries = list(csv.DictReader(stream))
    scores = {"keep": {}, "delete": {}}
    for r in entries:
        tp, fp, fn, tn = (int(r[k]) for k in ("tp", "fp", "fn", "tn"))
        require(tp+fp+fn+tn == int(r["test"]), "matrix size")
        p, q = tp/(tp+fp), tp/(tp+fn)
        require(p == float(r["precision"]) and q == float(r["recall"]), "precision or recall")
        score = float(r["f1"])
        require(abs(score - 2*p*q/(p+q)) < 1e-14, "F1")
        scores[r["braces"]][r["language"]] = score
    require(len(entries) == 4 and all(set(s) == set("AB") for s in scores.values()), "loaders")
    return scores


def matches(target, actual):
    if isinstance(actual, float):
        places = len(target.split(".")[1])
        return 0.5*10**(-places), f"{actual:.{places}f}" == target
    return 0, str(actual) == target


def targets(scores):
    above = {g: x > max(*PLAIN.values(), VIETNAMESE) for g, x in scores.items()}
    within = {g: inside(x) for g, x in scores.items()}
    for i, g in enumerate("AB"):
        f1 = scores[g]
        printed = ("0.857", "0.898")[i]
        for task, line, result in [("T067", 11, above[g]), ("T073", 8, within[g])]:
            report = "results/"+task.lower()+".md:"
            key = task+"."+g
            yield key+".table", printed, f1, report+str(3+i)
            yield key+".text", printed, f1, report+str(line+i)
            answer = "True" if task == "T073" and g == "B" else "False"
            yield key+".comparison", answer, result, report+str(line+i)
        src = "findings.csv:69"
        key = "F068."+g
        yield key+".f1", ("0.86","0.90")[i], f1, src
        for name, value in PLAIN.items():
            yield key+".above_"+name, "True", f1 > value, src
        yield key+".above_Timm", "True", f1 > TIMM, src
        yield key+".below_Vietnamese", "True", f1 < VIETNAMESE, src
        yield "F069."+g+".f1", printed, f1, "findings.csv:70"
        location = "inside" if within[g] else "below" if f1 < min(SYLLABLES) else "above"
        yield "F069."+g+".position", ("below", "inside")[i], location, "findings.csv:70"
    yield "F068.call", "refuted", verdict(above.values()), "findings.csv:69"
    yield "F069.call", "undecided", verdict(within.values()), "findings.csv:70"


def run(out):
    scores = read(out)
    checks = []
    for old, new in zip(targets(scores["delete"]), targets(scores["keep"]), strict=True):
        name, target, actual, source = old
        require((name, target, source) == (new[0], new[1], new[3]), "alignment")
        tolerance, passed = matches(target, actual)
        checks.append({"name": name, "target": target, "recount": actual,
                       "tolerance": tolerance, "deciding": 1, "pass": int(passed),
                       "source": source, "committed": new[2],
                       "committed_matches": int(matches(target, new[2])[1])})
    require(len({r["name"] for r in checks}) == len(checks), "duplicate row")
    write(out/"checks.csv", checks)
    print(len(checks), "deciding rows")
    for key in ("pass", "committed_matches"):
        print(key, "mismatches", [r["name"] for r in checks if not r[key]])


def test(mutate):
    require(matches("0.857", .85749)[1] and not matches("0.857", .85751)[1], "rounding")
    require(matches("0.90", .898)[1], "ledger precision")
    require(inside(.867) and inside(.935) and not inside(.86699), "endpoints")
    require(verdict([False, not mutate]) == "undecided", "split")
    require(verdict([True, True]) == "supported" and verdict([False, False]) == "refuted", "calls")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(Path(sys.argv[2]))
