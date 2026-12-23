"""Check all printed measurements against the matching brace convention."""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1373_blind import cli, require, write

ROOT = Path(__file__).resolve().parents[1]


def values(path):
    with path.open(encoding="utf-8") as f:
        return {r["name"]: r["printed"] for r in csv.DictReader(f)}


def read_report(name):
    lines = (ROOT/name).read_text().splitlines()
    def cells(i):
        return [v.strip().replace(",", "") for v in lines[i-1].strip("|").split("|")]
    def counts(key, i):
        for label, value in zip(("count", "known", "ordinary"), cells(i)[1:]):
            yield key+"."+label, value, i
    yield from counts("Latin.first", 5)
    yield from counts("Latin.middle", 6)
    call, p = re.fullmatch(r"Control (\w+) \(p (.*?)\)\.", lines[7]).groups()
    yield "Latin.p", p, 8
    yield "Latin.call", call, 8
    for lang, start, shares in (("A", 10, 55), ("B", 34, 56)):
        yield lang+".paragraphs", re.search(r"(\d+) paragraphs", lines[start-1])[1], start
        for j, key in enumerate(("pf.drop", "pf.tk", "pf.kt", "tk.drop")):
            tag = lang+"."+key
            first = start+4+3*j
            yield from counts(tag+".first", first)
            yield from counts(tag+".middle", first+1)
            yield tag+".p", cells(first+2)[2], first+2
        for position, value in zip(("first", "rest", "later"), cells(shares)[1:]):
            yield lang+".pf."+position, value, shares
    for key, value in zip(("count", "raw", "drop", "tk"), cells(31)[1:]):
        yield "Herbal."+key, value, 31
    yield "Dioscorides.count", cells(32)[1], 32
    yield "Dioscorides.raw", cells(32)[2], 32


def findings(actual):
    with (ROOT/"findings.csv").open(encoding="utf-8", newline="") as f:
        rows = {r[0]: r for r in csv.reader(f) if r[0] in ("F150", "F151")}
    for key, ln in (("F150", 151), ("F151", 152)):
        row = rows[key]
        require(row[1] == "T154", "wrong finding")
        yield key+".call", row[3], actual[key+".call"], ln
        nums = re.findall(r"\d+(?:\.\d+)?", row[5])
        if key == "F150":
            labels = ["A.pf.drop.first.known", "A.pf.drop.middle.known",
                      "B.pf.drop.first.known", "B.pf.drop.middle.known",
                      "A.pf.drop.first.ordinary", "B.pf.drop.first.ordinary",
                      "swap.min", "swap.max", "Latin.first.known", "Latin.first.ordinary",
                      "Latin.middle.known", "Herbal.raw", "Herbal.drop", "Dioscorides.raw"]
        else:
            labels = [lg+".pf."+p for p in ("first", "rest", "later") for lg in "AB"]
        require(len(nums) == len(labels), "finding measurements changed")
        for name, number in zip(labels, nums):
            yield key+"."+name, number+"%", actual[name], ln


def extend(out, actual, tag):
    with (out/(tag+".csv")).open() as f:
        ratios = [int(r["hits_or_first_hits"])/int(r["n_or_middle_hits"])
                  for r in csv.DictReader(f) if re.fullmatch(r"[AB]\.pf\.(tk|kt)\.first\.known", r["name"])]
    require(len(ratios) == 4, "swap range")
    actual.update({"swap.min": f"{min(ratios):.0%}", "swap.max": f"{max(ratios):.0%}"})


def compare(name, old, new, source, deciding):
    return (name, old, new, 0, int(deciding), int(old == new), source)


def run(data, out):
    keep = values(out/"keep.csv")
    discard = values(out/"discard.csv")
    blind = values(out/"blind.csv")
    checks = []
    beside = []
    for file, current, prefix in (("results/t154.md", keep, ""),
                                  ("results/t154_before_ligature_fix.md", discard, "early.")):
        emitted = set()
        for name, old, line in read_report(file):
            require(name not in emitted, "duplicate value "+name)
            emitted.add(name)
            checks.append(compare(prefix+name, old, current[name], f"{file}:{line}", not prefix))
            if not prefix:
                beside.append((name, line, old, blind[name], keep[name], discard[name]))
        require(emitted == set(blind), "printed coverage")
    extend(out, keep, "keep")
    extend(out, discard, "discard")
    for name, old, new, line in findings(keep):
        checks.append(compare(name, old, new, "findings.csv:"+str(line), True))
    checks.append(compare("recurrence.order", "lower", keep["recurrence.order"], "findings.csv:151", True))
    for name in ("F150.call", "F151.call", "recurrence.order", "swap.min", "swap.max"):
        beside.append((name, "", "", "", keep[name], discard[name]))
    require(len({c[0] for c in checks}) == len(checks), "duplicate checks")
    write(out/"checks.csv", "name T154 recount tolerance deciding pass source", checks)
    write(out/"readings.csv", "name line T154 blind keep discard", beside)
    for c in checks:
        if not c[5]:
            print(c[6], c[:6])
    print("checks", len(checks), "deciding", sum(c[4] for c in checks),
          "failed", sum(not c[5] for c in checks))
    print("blind differences", sum(a != b for _, _, a, b, _, _ in beside))
    print("brace differences", sum(a != b for *_, a, b in beside))
    require(all(c[5] for c in checks if c[4]), "refuted")
    print("supported")


def verify(mutate):
    require(compare("a", "7.7%", "7.7%", "x", True)[5], "equal")
    require(compare("a", "7.7%", "7.8%", "x", True)[5] == int(mutate), "last digit")


if __name__ == "__main__":
    cli(run, verify)
