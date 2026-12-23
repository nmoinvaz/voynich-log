"""Compare each printed field including tied ranks and repeated values."""
import csv
from fractions import Fraction
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1404_blind import BANDS, GROUPS, ROOT, cli, require, write


def read(out, name):
    with (out/(name+".csv")).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def collect(out):
    values = {}
    for i, row in enumerate(read(out, "summary")):
        key = GROUPS[i//3]+"."+BANDS[i%3]
        require(row["group"] == GROUPS[i//3], "label group order")
        for field, value in row.items():
            values[key+"."+field] = value
        hits, n = int(row["hits"]), int(row["types"])
        require(row["share"] == str(round(Fraction(100*hits, n)))+"%", "share rounding")
    for i, row in enumerate(read(out, "ranking"), 1):
        for field, value in row.items():
            values[f"top.{i}."+field] = value
    for row in read(out, "decisions"):
        values[row["band"]+".call"] = row["call"]
    return values


def infer_hits(n, share):
    possible = [x for x in range(n+1) if f"{x/n:.0%}" == share]
    require(len(possible) == 1, "ambiguous band numerator")
    return str(possible[0])


def compare(expected, actual):
    return (.5 if expected.endswith("%") else 0), int(expected == actual)


def run(data, out):
    keep, older = [collect(out/variant) for variant in ("keep", "discard")]
    doc = (ROOT/"results/t193_200.md").read_text().splitlines()
    checks = []
    def add(source, key, expected, origin, deciding=True):
        tolerance, ok = compare(expected, keep[key])
        checks.append((source+"."+key, expected, keep[key], tolerance, int(deciding), ok,
                       origin, older[key]))
    for i in range(54, 58):
        label, pages, band, count, pct = [x.strip() for x in doc[i-1].strip("|").split("|")]
        group = label.removesuffix(" labels")
        tag = group+"."+band+"."
        location = "results/t193_200.md:"+str(i)
        for name, value in (("pages",pages), ("band",band), ("types",count), ("share",pct)):
            add("T198", tag+name, value, location)
        add("inferred", tag+"hits", infer_hits(int(count), pct), location, False)
    location = "results/t193_200.md:59"
    totals, top = doc[58].split("Commonest zodiac labels: ")
    pairs = re.findall(r"(\d+)/(\d+)", totals)
    require(len(pairs) == 2, "two totals")
    for group, (hits, n) in zip(GROUPS, pairs):
        add("T198", group+".all.hits", hits, location)
        add("T198", group+".all.types", n, location)
    entries = top.split(", ")
    require(len(entries) == 8, "rank coverage")
    for rank, entry in enumerate(entries, 1):
        typ, count = entry.split()
        tag = f"top.{rank}."
        add("T198", tag+"rank", str(rank), location)
        add("T198", tag+"type", typ, location)
        add("T198", tag+"tokens", count, location)
    with (ROOT/"findings.csv").open(newline="",encoding="utf-8") as f:
        row = next(r for r in csv.reader(f) if r[0] == "F201")
    require(row[1] == "T198", "ledger mapping")
    src = "findings.csv:202"
    values = re.findall(r"(\d+)/(\d+) \((\d+%)\)", row[5])
    require(len(values) == 2, "finding values")
    for group, fields in zip(GROUPS, values):
        for field, value in zip(("hits","types","share"), fields):
            add("F201", group+".all."+field, value, src)
    add("F201", "Zodiac.all.pages", re.search(r"(\d+) sign pages", row[4])[1], src)
    add("F201.limit", "Zodiac.all.types", re.search(r"only (\d+) zodiac", row[7])[1], src)
    add("F201", "all.call", row[3], src)
    require(len({c[0] for c in checks}) == len(checks), "duplicate name")
    write(out, "checks", "name target recount tolerance deciding pass source discard", checks)
    print("checks", len(checks), "deciding", sum(r[4] for r in checks))
    print("failed", [c[:7] for c in checks if not c[5]])
    require(all(c[5] for c in checks if c[4]), "refuted")
    print("supported")


def verify(mutate):
    require(infer_hits(7, "71%") == "5", "inverse rounding")
    require(compare("100%", "100%") == (.5, 1), "whole percent")
    require(compare("abc", "abd") == (0, int(mutate)), "exact spelling")


if __name__ == "__main__":
    cli(run, verify)
